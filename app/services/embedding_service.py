from datetime import datetime, timezone

from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.results import InsertOneResult

COLLECTION_NAME = "embeddings"


def _collection(db: Database) -> Collection:
    return db[COLLECTION_NAME]


def find_by_fingerprint(db: Database, fingerprint: str) -> dict | None:
    doc = _collection(db).find_one({"fingerprint": fingerprint})
    return doc


def upsert_embedding(db: Database, data: dict) -> InsertOneResult:
    return _collection(db).update_one(
        {"fingerprint": data["fingerprint"]},
        {"$set": data},
        upsert=True,
    )


def batch_upsert(db: Database, embeddings: list[dict]) -> int:
    from pymongo.operations import UpdateOne

    operations = [
        UpdateOne(
            {"fingerprint": e["fingerprint"]},
            {"$set": e},
            upsert=True,
        )
        for e in embeddings
    ]
    result = _collection(db).bulk_write(operations)
    return result.upserted_count + result.modified_count


def ensure_indexes(db: Database) -> None:
    _collection(db).create_index("fingerprint", unique=True)


def _serialize_for_create(data: dict) -> dict:
    data["created_at"] = datetime.now(timezone.utc)
    return data
