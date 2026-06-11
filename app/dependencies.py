from fastapi import HTTPException
from pymongo.database import Database

from app.database import get_database


def get_db() -> Database:
    try:
        return get_database()
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
