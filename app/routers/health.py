from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.dependencies import get_db
from app.models.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(db: Database = Depends(get_db)):
    try:
        db.command("ping")
        return HealthResponse(status="ok", mongodb="connected")
    except Exception:
        return HealthResponse(status="error", mongodb="disconnected")
