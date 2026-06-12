from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.dependencies import get_db
from app.services import validation_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/validate")
def validate(db: Database = Depends(get_db)):
    result = validation_service.scan_documents(db)
    return result


@router.delete("/cleanup")
def cleanup(db: Database = Depends(get_db)):
    result = validation_service.delete_invalid_documents(db)
    return result
