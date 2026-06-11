from datetime import datetime

from pydantic import BaseModel, Field


class EmbeddingLookupRequest(BaseModel):
    fingerprint: str = Field(..., min_length=1)


class EmbeddingCreate(BaseModel):
    fingerprint: str = Field(..., min_length=1)
    duration: float | None = None
    title: str | None = None
    artist: str | None = None
    album: str | None = None
    hpcp: list[float] = Field(..., min_length=12, max_length=12)
    bpm: float
    genre_embedding: list[float] = Field(..., min_length=1280, max_length=1280)


class EmbeddingResponse(BaseModel):
    fingerprint: str
    duration: float | None = None
    title: str | None = None
    artist: str | None = None
    album: str | None = None
    hpcp: list[float]
    bpm: float
    genre_embedding: list[float]
    created_at: datetime


class BatchCreateRequest(BaseModel):
    embeddings: list[EmbeddingCreate] = Field(..., min_length=1)


class BatchCreateResponse(BaseModel):
    upserted_count: int
