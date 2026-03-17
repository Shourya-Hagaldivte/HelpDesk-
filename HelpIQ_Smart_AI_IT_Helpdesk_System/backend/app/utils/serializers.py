
from copy import deepcopy
from datetime import datetime


def _normalize_datetime(value):
    if isinstance(value, datetime):
        return value
    return value


def serialize_ticket(document: dict) -> dict:
    item = deepcopy(document)
    mongo_id = item.pop("_id", None)
    item["id"] = str(mongo_id) if mongo_id is not None else None
    item["created_at"] = _normalize_datetime(item.get("created_at"))
    item["updated_at"] = _normalize_datetime(item.get("updated_at"))
    item["assigned_at"] = _normalize_datetime(item.get("assigned_at"))
    item["resolved_at"] = _normalize_datetime(item.get("resolved_at"))
    return item
