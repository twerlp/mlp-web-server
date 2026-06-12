import logging
import math
from datetime import datetime

from pymongo.database import Database

from app.services.embedding_service import COLLECTION_NAME

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = {"fingerprint", "hpcp", "bpm", "genre_embedding"}


def scan_documents(db: Database) -> dict:
    collection = db[COLLECTION_NAME]
    total = collection.count_documents({})
    issues = {
        "total_documents": total,
        "missing_required_fields": [],
        "invalid_hpcp": [],
        "invalid_bpm": [],
        "invalid_genre_embedding": [],
        "duplicate_fingerprints": [],
        "invalid_created_at": [],
    }
    seen_fingerprints: dict[str, list[str]] = {}

    cursor = collection.find()
    for doc in cursor:
        doc_id = str(doc["_id"])
        fp = doc.get("fingerprint", None)

        missing = REQUIRED_FIELDS - set(doc.keys())
        if missing:
            issues["missing_required_fields"].append(
                {"_id": doc_id, "fingerprint": fp, "missing": sorted(missing)}
            )

        hpcp = doc.get("hpcp")
        if hpcp is not None:
            hpcp_err = _validate_hpcp(hpcp)
            if hpcp_err:
                issues["invalid_hpcp"].append({"_id": doc_id, "fingerprint": fp, "reason": hpcp_err})

        bpm = doc.get("bpm")
        if bpm is not None:
            bpm_err = _validate_bpm(bpm)
            if bpm_err:
                issues["invalid_bpm"].append({"_id": doc_id, "fingerprint": fp, "reason": bpm_err})

        genre = doc.get("genre_embedding")
        if genre is not None:
            genre_err = _validate_genre(genre)
            if genre_err:
                issues["invalid_genre_embedding"].append(
                    {"_id": doc_id, "fingerprint": fp, "reason": genre_err}
                )

        created = doc.get("created_at")
        if created is not None and not isinstance(created, datetime):
            issues["invalid_created_at"].append(
                {"_id": doc_id, "fingerprint": fp, "value": str(created)[:100]}
            )

        if isinstance(fp, str) and fp:
            seen_fingerprints.setdefault(fp, []).append(doc_id)

    for fp, ids in seen_fingerprints.items():
        if len(ids) > 1:
            issues["duplicate_fingerprints"].append(
                {"fingerprint": fp, "_ids": ids, "count": len(ids)}
            )

    issue_count = sum(len(v) for v in issues.values() if isinstance(v, list))
    issues["issue_count"] = issue_count
    return issues


def delete_invalid_documents(db: Database) -> dict:
    collection = db[COLLECTION_NAME]
    scan_result = scan_documents(db)
    deleted = 0
    delete_ids = set()

    for item in scan_result["missing_required_fields"]:
        delete_ids.add(item["_id"])
    for item in scan_result["invalid_hpcp"]:
        delete_ids.add(item["_id"])
    for item in scan_result["invalid_bpm"]:
        delete_ids.add(item["_id"])
    for item in scan_result["invalid_genre_embedding"]:
        delete_ids.add(item["_id"])

    # For duplicates, keep the first document, delete the rest
    for dup in scan_result["duplicate_fingerprints"]:
        keep = dup["_ids"][0]
        for extra_id in dup["_ids"][1:]:
            delete_ids.add(extra_id)

    if delete_ids:
        from bson import ObjectId

        oids = [ObjectId(oid) for oid in delete_ids]
        result = collection.delete_many({"_id": {"$in": oids}})
        deleted = result.deleted_count

    return {
        "deleted_count": deleted,
        "remaining_issues": sum(
            1
            for k, v in scan_result.items()
            if isinstance(v, list)
            and k not in ("missing_required_fields", "invalid_hpcp", "invalid_bpm", "invalid_genre_embedding", "duplicate_fingerprints")
            and len(v) > 0
            # reset scan after delete
        ),
        "note": "Re-run /admin/validate to confirm cleanup",
    }


def _validate_hpcp(hpcp) -> str | None:
    if not isinstance(hpcp, list):
        return f"not a list, got {type(hpcp).__name__}"
    if len(hpcp) != 12:
        return f"expected 12 elements, got {len(hpcp)}"
    for i, v in enumerate(hpcp):
        if not isinstance(v, (int, float)):
            return f"element {i} is not numeric ({type(v).__name__})"
        if math.isnan(v) or math.isinf(v):
            return f"element {i} is NaN or Inf"
    total = sum(hpcp)
    if total <= 0:
        return f"sum is {total:.6f}, expected > 0"
    if abs(total - 1.0) > 0.05:
        return f"sum is {total:.6f}, expected ~1.0"
    if any(v < 0 for v in hpcp):
        return "contains negative values"
    return None


def _validate_bpm(bpm) -> str | None:
    if not isinstance(bpm, (int, float)):
        return f"not numeric, got {type(bpm).__name__}"
    if math.isnan(bpm) or math.isinf(bpm):
        return "is NaN or Inf"
    if bpm < 0 or bpm > 400:
        return f"value {bpm} outside [0, 400]"
    return None


def _validate_genre(genre) -> str | None:
    if not isinstance(genre, list):
        return f"not a list, got {type(genre).__name__}"
    if len(genre) != 1280:
        return f"expected 1280 elements, got {len(genre)}"
    for i, v in enumerate(genre):
        if not isinstance(v, (int, float)):
            return f"element {i} is not numeric ({type(v).__name__})"
        if math.isnan(v) or math.isinf(v):
            return f"element {i} is NaN or Inf"
    if all(v == 0 for v in genre):
        return "all zeros"
    return None
