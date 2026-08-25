from datetime import UTC, datetime


def utc_now() -> datetime:
    """Naive datetime, always UTC — SQLite doesn't round-trip tzinfo, so we
    keep timestamps naive-but-UTC-by-convention throughout the app."""
    return datetime.now(UTC).replace(tzinfo=None)
