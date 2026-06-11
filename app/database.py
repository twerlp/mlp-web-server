from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import PyMongoError

from app.config import settings

_client: MongoClient | None = None
_db: Database | None = None
_connection_error: str | None = None


def _connect() -> None:
    global _client, _db, _connection_error
    try:
        _client = MongoClient(settings.mongodb_uri)
        _client.admin.command("ping")
        _db = _client[settings.mongodb_database]
    except PyMongoError as e:
        _connection_error = str(e)


def get_client() -> MongoClient:
    if _client is None and _connection_error is None:
        _connect()
    if _client is None:
        raise RuntimeError(_connection_error or "Failed to connect to MongoDB")
    return _client


def get_database() -> Database:
    if _db is None and _connection_error is None:
        _connect()
    if _db is None:
        raise RuntimeError(_connection_error or "Failed to connect to MongoDB")
    return _db


def close_connections() -> None:
    global _client, _db
    if _client is not None:
        _client.close()
        _client = None
        _db = None
