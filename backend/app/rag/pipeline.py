import hashlib
from typing import Any, Optional
from sqlalchemy import select, text

from app.core.deps import async_session_factory
from app.database.models import Document, DocumentChunk
from app.memory.embeddings import EmbeddingService
from app.core.logging import get_logger
from app.core.config import settings

logger = get_logger("rag_pipeline")


class RAGPipeline:
    def __init__(self):
        self.embedder = EmbeddingService()

    async def process_document(self, document_id: str) -> int:
        async with async_session_factory() as session:
            result = await session.execute(
                select(Document).where(Document.id == document_id)
            )
            doc = result.scalar_one_or_none()
            if not doc:
                return 0

            content = doc.content or ""
            chunks = self._chunk_text(content)

            for i, chunk_text in enumerate(chunks):
                embedding = await self.embedder.embed_text(chunk_text)
                chunk = DocumentChunk(
                    document_id=document_id,
                    content=chunk_text,
                    chunk_index=i,
                    embedding=embedding,
                )
                session.add(chunk)

            doc.status = "processed"
            doc.chunk_count = len(chunks)
            await session.flush()
            await session.commit()
            return len(chunks)

    async def search(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.6,
    ) -> list[dict[str, Any]]:
        query_embedding = await self.embedder.embed_text(query)
        async with async_session_factory() as session:
            embedding_str = "[" + ",".join(f"{v:.8f}" for v in query_embedding) + "]"
            stmt = text("""
                SELECT dc.id, dc.document_id, dc.content, dc.chunk_index,
                       1 - (dc.embedding <=> :embedding) as similarity
                FROM document_chunks dc
                WHERE 1 - (dc.embedding <=> :embedding) > :threshold
                ORDER BY similarity DESC
                LIMIT :top_k
            """)
            result = await session.execute(
                stmt,
                {"embedding": embedding_str, "threshold": threshold, "top_k": top_k},
            )
            rows = result.all()
            return [
                {
                    "chunk_id": row.id,
                    "document_id": row.document_id,
                    "content": row.content,
                    "chunk_index": row.chunk_index,
                    "score": float(row.similarity),
                }
                for row in rows
            ]

    async def hybrid_search(
        self,
        query: str,
        top_k: int = 5,
        alpha: float = 0.5,
    ) -> list[dict[str, Any]]:
        keyword_results = await self._keyword_search(query, top_k)
        semantic_results = await self.search(query, top_k, threshold=0.0)

        combined: dict[str, Any] = {}
        for i, r in enumerate(keyword_results):
            r["score"] = alpha * (1.0 - i / top_k)
            combined[r["chunk_id"]] = r
        for i, r in enumerate(semantic_results):
            if r["chunk_id"] in combined:
                combined[r["chunk_id"]]["score"] += (1 - alpha) * r["score"]
            else:
                r["score"] = (1 - alpha) * r["score"]
                combined[r["chunk_id"]] = r

        return sorted(combined.values(), key=lambda x: x["score"], reverse=True)[:top_k]

    async def _keyword_search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        async with async_session_factory() as session:
            stmt = text("""
                SELECT dc.id, dc.document_id, dc.content, dc.chunk_index,
                       ts_rank(to_tsvector('english', dc.content),
                               plainto_tsquery('english', :query)) as score
                FROM document_chunks dc
                WHERE to_tsvector('english', dc.content) @@ plainto_tsquery('english', :query)
                ORDER BY score DESC
                LIMIT :top_k
            """)
            result = await session.execute(stmt, {"query": query, "top_k": top_k})
            rows = result.all()
            return [
                {
                    "chunk_id": row.id,
                    "document_id": row.document_id,
                    "content": row.content,
                    "chunk_index": row.chunk_index,
                    "score": float(row.score or 0),
                }
                for row in rows
            ]

    def _chunk_text(self, text: str) -> list[str]:
        chunk_size = settings.CHUNK_SIZE
        overlap = settings.CHUNK_OVERLAP
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i : i + chunk_size])
            if chunk:
                chunks.append(chunk)
        return chunks or [text]

    async def get_semantic_cache_key(self, query: str) -> str:
        return hashlib.sha256(query.encode()).hexdigest()
