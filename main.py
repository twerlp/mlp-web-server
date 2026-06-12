from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.config import settings
from app.database import close_connections, get_database
from app.routers.admin import router as admin_router
from app.routers.embeddings import router as embeddings_router
from app.routers.health import router as health_router
from app.services.embedding_service import ensure_indexes


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        ensure_indexes(get_database())
    except RuntimeError:
        pass
    yield
    close_connections()


app = FastAPI(lifespan=lifespan)
app.include_router(health_router)
app.include_router(embeddings_router)
app.include_router(admin_router)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
    )
