from typing import Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.database.models import Document, DocumentChunk

router = APIRouter()


class DocumentResponse(BaseModel):
    id: str
    filename: str
    content_type: str | None
    file_size: int
    status: str
    chunk_count: int
    created_at: str


class DocumentChunkResponse(BaseModel):
    id: str
    document_id: str
    content: str
    chunk_index: int
    metadata: dict[str, Any] | None


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    threshold: float = 0.7


class SearchResult(BaseModel):
    chunk_id: str
    document_id: str
    content: str
    score: float
    metadata: dict[str, Any] | None


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    content = await file.read()
    doc = Document(
        filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        file_size=len(content),
        content=content.decode("utf-8", errors="replace"),
        user_id=current_user["sub"],
    )
    db.add(doc)
    await db.flush()
    await db.refresh(doc)
    return DocumentResponse(
        id=doc.id, filename=doc.filename,
        content_type=doc.content_type,
        file_size=doc.file_size, status=doc.status,
        chunk_count=doc.chunk_count,
        created_at=doc.created_at.isoformat(),
    )


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    query = (
        select(Document)
        .where(Document.user_id == current_user["sub"])
        .offset(skip).limit(limit)
        .order_by(Document.created_at.desc())
    )
    result = await db.execute(query)
    docs = result.scalars().all()
    return [
        DocumentResponse(
            id=d.id, filename=d.filename,
            content_type=d.content_type, file_size=d.file_size,
            status=d.status, chunk_count=d.chunk_count,
            created_at=d.created_at.isoformat(),
        )
        for d in docs
    ]


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentResponse(
        id=doc.id, filename=doc.filename,
        content_type=doc.content_type, file_size=doc.file_size,
        status=doc.status, chunk_count=doc.chunk_count,
        created_at=doc.created_at.isoformat(),
    )


@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    await db.delete(doc)


@router.post("/search", response_model=list[SearchResult])
async def search_documents(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db),
):
    from app.rag.pipeline import RAGPipeline
    pipeline = RAGPipeline()
    results = await pipeline.search(request.query, request.top_k)
    return results
