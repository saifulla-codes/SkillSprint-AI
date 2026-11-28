from datetime import datetime, date, timezone
from typing import Optional
import zoneinfo

DEFAULT_TIMEZONE_NAME = "Asia/Kolkata"

def get_timezone(tz_name: str = DEFAULT_TIMEZONE_NAME) -> zoneinfo.ZoneInfo:
    """Return a ZoneInfo instance, falling back to Asia/Kolkata if unknown."""
    try:
        return zoneinfo.ZoneInfo(tz_name)
    except Exception:
        return zoneinfo.ZoneInfo(DEFAULT_TIMEZONE_NAME)


def to_local_datetime(dt: Optional[datetime] = None, tz_name: str = DEFAULT_TIMEZONE_NAME) -> datetime:
    """
    Safely convert a UTC or timezone-naive datetime to local datetime (default: Asia/Kolkata).
    - If dt is None, returns current time in local timezone.
    - If dt is timezone-naive, treats it as UTC.
    - If dt is timezone-aware, converts to local timezone.
    """
    tz = get_timezone(tz_name)
    if dt is None:
        return datetime.now(timezone.utc).astimezone(tz)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(tz)


def to_local_date(dt: Optional[datetime] = None, tz_name: str = DEFAULT_TIMEZONE_NAME) -> date:
    """
    Return the local calendar date (YYYY-MM-DD) for a given UTC timestamp.
    """
    return to_local_datetime(dt, tz_name).date()


def get_current_local_date(tz_name: str = DEFAULT_TIMEZONE_NAME) -> date:
    """
    Return the current calendar date in the local timezone (default: Asia/Kolkata).
    """
    return to_local_date(None, tz_name)
