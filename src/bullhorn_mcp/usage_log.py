"""Bullhorn API call usage log (CR51, FR-25).

Counts every HTTP request the server sends to Bullhorn, so the owner can see how
many calls the MCP makes, who triggers them and which tools are expensive, in
case Bullhorn starts charging for API access.

- One SQLite counter table, one row per (UTC hour, user, tool, kind, method,
  endpoint family, status), incremented by an UPSERT per request. Kept indefinitely.
- `record` never raises and never blocks a tool for long: it sits on every
  Bullhorn request, so a logging fault must not become a tool fault.
- The database is opened lazily on the first record or report, never at import.
- Separate from every other log. It shares only `call_context` (who and what).
"""

import logging
import os
import re
import sqlite3
import threading
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from . import call_context

_logger = logging.getLogger(__name__)

# Group keys accepted by report(), time keys first.
TIME_KEYS = ("hour", "day", "week", "month")
DIMENSION_KEYS = ("user", "tool", "kind", "endpoint", "status")
GROUP_KEYS = TIME_KEYS + DIMENSION_KEYS

MAX_ROWS = 1000
_MAX_SEGMENTS = 4
_ID_SEGMENT = re.compile(r"\d+(,\d+)*")
# Sorts lexically in time order, so range filters and MIN() work on the text.
_HOUR_FMT = "%Y-%m-%dT%H:00Z"

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS api_calls ("
    "hour_utc TEXT NOT NULL, user TEXT NOT NULL, tool TEXT NOT NULL, kind TEXT NOT NULL, "
    "method TEXT NOT NULL, endpoint TEXT NOT NULL, status TEXT NOT NULL, "
    "count INTEGER NOT NULL, "
    "PRIMARY KEY (hour_utc, user, tool, kind, method, endpoint, status))"
)
_UPSERT = (
    "INSERT INTO api_calls (hour_utc, user, tool, kind, method, endpoint, status, count) "
    "VALUES (?, ?, ?, ?, ?, ?, ?, 1) "
    "ON CONFLICT (hour_utc, user, tool, kind, method, endpoint, status) "
    "DO UPDATE SET count = count + 1"
)

# One process serves every tool call from worker threads; the lock serialises
# use of the single cached connection.
_lock = threading.Lock()
_conn: sqlite3.Connection | None = None


def _default_db_path() -> Path:
    return Path.home() / ".local" / "state" / "bullhorn-mcp" / "api-usage.sqlite3"


def db_path() -> Path:
    """Database file: BULLHORN_USAGE_DB, else beside the match log. Read per open."""
    configured = os.environ.get("BULLHORN_USAGE_DB", "").strip()
    return Path(configured).expanduser() if configured else _default_db_path()


def _connection() -> sqlite3.Connection:
    """Return the cached connection, opening it on first use. Call under _lock."""
    global _conn
    if _conn is None:
        path = db_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        # check_same_thread=False: each tool call runs in a different worker
        # thread. Without it sqlite3 raises on cross-thread use, record() would
        # swallow that, and the log would silently undercount.
        conn = sqlite3.connect(str(path), timeout=5.0, check_same_thread=False)
        try:
            # WAL and busy_timeout keep a second process on the same file safe
            # (e.g. a local stdio server sharing the home directory).
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA busy_timeout=5000")
            with conn:
                conn.execute(_SCHEMA)
        except Exception:
            conn.close()
            raise
        _conn = conn
    return _conn


def close() -> None:
    """Close the cached connection; the next record or report reopens it."""
    global _conn
    with _lock:
        if _conn is not None:
            try:
                _conn.close()
            except Exception:
                pass
            _conn = None


def endpoint_family(endpoint: str) -> str:
    """Reduce a request path to its family, e.g. `/entity/Candidate/123` to `entity/Candidate/{id}`.

    The query string is dropped, ID segments (digits or comma-separated digits)
    become `{id}`, and at most 4 segments are kept, so the table stays small and
    no record IDs or query values are stored.
    """
    path = str(endpoint).split("?", 1)[0]
    segments = [s for s in path.split("/") if s]
    family = ["{id}" if _ID_SEGMENT.fullmatch(s) else s for s in segments[:_MAX_SEGMENTS]]
    return "/".join(family)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def record(kind: str, method: str, endpoint: str, status: Any) -> None:
    """Count one HTTP request sent to Bullhorn. Never raises.

    Args:
        kind: `rest`, `rest_retry` (the resend after a 401) or `auth`.
        method: HTTP method.
        endpoint: REST path (reduced to its family here), or one of the fixed
            auth names `oauth/authorize`, `oauth/token`, `login`. Never pass an
            auth URL: it carries credentials.
        status: HTTP status code, or `error` when no response arrived.
    """
    try:
        row = (
            _now_utc().strftime(_HOUR_FMT),
            call_context.current_user(),
            call_context.current_tool.get(),
            str(kind),
            str(method).upper(),
            endpoint_family(endpoint),
            str(status),
        )
        with _lock:
            conn = _connection()
            with conn:
                conn.execute(_UPSERT, row)
    except Exception as exc:
        # The message is SQLite's or the OS's own; it holds no request data.
        _logger.warning("API usage log: could not record a request: %s", exc)
        close()


def _time_labels(local: datetime) -> dict[str, str]:
    return {
        "hour": local.strftime("%Y-%m-%d %H:%M"),
        "day": local.strftime("%Y-%m-%d"),
        # ISO year with ISO week: 29 Dec 2025 is 2026-W01, not 2025-W01.
        "week": local.strftime("%G-W%V"),
        "month": local.strftime("%Y-%m"),
    }


def report(start_date: date, end_date: date, group_by: list[str], tz: str) -> dict[str, Any]:
    """Total the recorded requests between two local dates (inclusive), grouped.

    Hours are stored in UTC and converted to `tz` here, so day, week and month
    boundaries are exact in that zone, daylight saving included. Raises
    ValueError for an unknown group key and sqlite3.Error if the database
    cannot be read; the caller turns both into error responses.
    """
    keys = list(dict.fromkeys(group_by))
    unknown = [k for k in keys if k not in GROUP_KEYS]
    if unknown:
        raise ValueError(f"unknown group_by key(s): {', '.join(unknown)}")
    zone = ZoneInfo(tz)
    dims = [k for k in keys if k in DIMENSION_KEYS]

    # Select a UTC window padded by a day each side, then keep the hours whose
    # local date falls in range. Simpler and safer than exact offset arithmetic.
    lower = datetime.combine(start_date - timedelta(days=1), time.min, tzinfo=timezone.utc)
    upper = datetime.combine(end_date + timedelta(days=2), time.min, tzinfo=timezone.utc)
    columns = ", ".join(["hour_utc", *dims])
    sql = (
        f"SELECT {columns}, SUM(count) FROM api_calls "
        f"WHERE hour_utc >= ? AND hour_utc < ? GROUP BY {columns}"
    )
    with _lock:
        conn = _connection()
        fetched = conn.execute(sql, (lower.strftime(_HOUR_FMT), upper.strftime(_HOUR_FMT))).fetchall()
        earliest = conn.execute("SELECT MIN(hour_utc) FROM api_calls").fetchone()[0]

    totals: dict[tuple, int] = {}
    total = 0
    for row in fetched:
        hour_utc, dim_values, count = row[0], row[1:-1], row[-1]
        local = datetime.strptime(hour_utc, _HOUR_FMT).replace(tzinfo=timezone.utc).astimezone(zone)
        if not (start_date <= local.date() <= end_date):
            continue
        values = {**_time_labels(local), **dict(zip(dims, dim_values))}
        group = tuple(values[k] for k in keys)
        totals[group] = totals.get(group, 0) + count
        total += count

    rows = [{**dict(zip(keys, group)), "count": totals[group]} for group in sorted(totals)]
    result: dict[str, Any] = {
        "total": total,
        "rows": rows[:MAX_ROWS],
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "timezone": tz,
        "tracking_started": earliest,
    }
    if len(rows) > MAX_ROWS:
        result["truncated"] = True
    return result
