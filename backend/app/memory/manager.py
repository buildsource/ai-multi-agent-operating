from typing import Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.core.deps import async_session_factory
from app.database.models import MemoryEntry
from app.core.logging import get_logger

logger = get_logger("memory_manager")


class MemoryManager:
    async def store(
        self,
        agent_id: Optional[str],
        memory_type: str,
        content: str,
        metadata: Optional[dict[str, Any]] = None,
        importance: float = 0.5,
        ttl_hours: Optional[int] = None,
    ) -> str:
        async with async_session_factory() as session:
            entry = MemoryEntry(
                agent_id=agent_id,
                memory_type=memory_type,
                content=content,
                metadata_=metadata or {},
                importance=importance,
                expires_at=datetime.now() + timedelta(hours=ttl_hours) if ttl_hours else None,
            )
            session.add(entry)
            await session.flush()
            await session.refresh(entry)
            await session.commit()
            return entry.id

    async def get_relevant(
        self,
        agent_id: Optional[str],
        query: str,
        limit: int = 10,
        memory_type: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        async with async_session_factory() as session:
            stmt = select(MemoryEntry).where(
                MemoryEntry.agent_id == agent_id,
                (MemoryEntry.expires_at.is_(None)) | (MemoryEntry.expires_at > datetime.now()),
            )
            if memory_type:
                stmt = stmt.where(MemoryEntry.memory_type == memory_type)
            stmt = stmt.order_by(MemoryEntry.importance.desc()).limit(limit)
            result = await session.execute(stmt)
            entries = result.scalars().all()
            return [
                {
                    "id": e.id,
                    "content": e.content,
                    "memory_type": e.memory_type,
                    "importance": e.importance,
                    "created_at": e.created_at.isoformat(),
                    "metadata": e.metadata_,
                }
                for e in entries
            ]

    async def search_similar(
        self,
        query_embedding: list[float],
        limit: int = 10,
        threshold: float = 0.7,
    ) -> list[dict[str, Any]]:
        async with async_session_factory() as session:
            embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"
            stmt = text("""
                SELECT id, agent_id, content, memory_type, importance,
                       1 - (embedding <=> :embedding) as similarity
                FROM memory_entries
                WHERE 1 - (embedding <=> :embedding) > :threshold
                ORDER BY similarity DESC
                LIMIT :limit
            """)
            result = await session.execute(
                stmt,
                {"embedding": embedding_str, "threshold": threshold, "limit": limit},
            )
            rows = result.all()
            return [
                {
                    "id": row.id,
                    "agent_id": row.agent_id,
                    "content": row.content,
                    "memory_type": row.memory_type,
                    "importance": row.importance,
                    "similarity": float(row.similarity),
                }
                for row in rows
            ]

    async def get_by_type(
        self,
        agent_id: str,
        memory_type: str,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        return await self.get_relevant(
            agent_id=agent_id,
            query="",
            limit=limit,
            memory_type=memory_type,
        )

    async def delete_expired(self) -> int:
        async with async_session_factory() as session:
            result = await session.execute(
                select(MemoryEntry).where(
                    MemoryEntry.expires_at.isnot(None),
                    MemoryEntry.expires_at <= datetime.now(),
                )
            )
            entries = result.scalars().all()
            for entry in entries:
                await session.delete(entry)
            await session.commit()
            return len(entries)

    async def clear_agent_memory(self, agent_id: str) -> int:
        async with async_session_factory() as session:
            result = await session.execute(
                select(MemoryEntry).where(MemoryEntry.agent_id == agent_id)
            )
            entries = result.scalars().all()
            for entry in entries:
                await session.delete(entry)
            await session.commit()
            return len(entries)
