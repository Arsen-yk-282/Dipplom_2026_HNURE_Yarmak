from datetime import datetime, timezone

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def to_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()
