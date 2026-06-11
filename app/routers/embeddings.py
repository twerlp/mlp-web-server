from fastapi import APIRouter, Depends, HTTPException
from pymongo.database import Database

from app.dependencies import get_db
from app.models.embedding import (
    BatchCreateRequest,
    BatchCreateResponse,
    EmbeddingCreate,
    EmbeddingLookupRequest,
    EmbeddingResponse,
)
from app.services import embedding_service

router = APIRouter(prefix="/embeddings", tags=["embeddings"])


@router.post("/lookup", response_model=EmbeddingResponse)
def lookup(data: EmbeddingLookupRequest, db: Database = Depends(get_db)):
    doc = embedding_service.find_by_fingerprint(db, data.fingerprint)
    if doc is None:
        raise HTTPException(status_code=404, detail="Embedding not found")
    return doc


@router.post("", response_model=EmbeddingResponse, status_code=201)
def create_embedding(data: EmbeddingCreate, db: Database = Depends(get_db)):
    doc = embedding_service.find_by_fingerprint(db, data.fingerprint)
    if doc is not None:
        return doc
    serialized = embedding_service._serialize_for_create(data.model_dump())
    embedding_service.upsert_embedding(db, serialized)
    return serialized


@router.post("/batch", response_model=BatchCreateResponse, status_code=201)
def batch_create(data: BatchCreateRequest, db: Database = Depends(get_db)):
    serialized = [
        embedding_service._serialize_for_create(e.model_dump())
        for e in data.embeddings
    ]
    count = embedding_service.batch_upsert(db, serialized)
    return BatchCreateResponse(upserted_count=count)
