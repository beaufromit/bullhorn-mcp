"""Bullhorn API call usage log (CR51, FR-25).

Counts every HTTP request the server sends to Bullhorn, so the owner can see how
many calls the MCP makes, who triggers them and which tools are expensive, in
case Bullhorn starts charging for API access.

- One SQLite counter table, one row per (UTC hour, user, tool, kind, method,
  endpoint family, status), incremented by an UPSERT per request. Kept indefinitely.
- `record` never raises and never waits for a locked database or for another
  thread: it sits on every Bullhorn request, so a logging fault must not become
  a tool fault. It does at most _MAX_ROUNDS short writes. A count that is not
  written then is held in memory and written with a later one.
- Recording is off until the MCP server switches it on with `enable()` (owner,
  2026-12-08). A script or snippet that only builds a `BullhornClient` counts
  nothing and creates no file.
- The database is opened lazily on the first record or report, never at import
  and not by `enable()`.
- Separate from every other log. It shares only `call_context` (who and what).
"""

import atexit
import logging
import os
import re
import sqlite3
import threading
import time as _time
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
# A Bullhorn path word (entity, association, action): a letter, then letters,
# digits or underscores. The longest real one is 31 characters. Anything else
# in a path is caller text (an email, a phrase) and is stored as `{other}`.
_NAME_SEGMENT = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,39}")
_OTHER_SEGMENT = "{other}"
# How Bullhorn says the entity in the path is not one it knows (seen live
# 2026-12-08, read-only GETs). The JSON body's `errorMessageKey` is one of:
# - `errors.unknownEntity` (404 on /query, /meta, /entity) or
#   `errors.searchUnknownEntity` (400 on /search), for a made-up name in
#   Bullhorn's own form, e.g. `SecretCo`;
# - `errors.badCommand` (400, "Unknown or badly structured command"), for a
#   name in any other form, e.g. `jane_doe` or `candidate`. A real entity gets
#   this too when the rest of the path is wrong (an unknown association), and
#   is then stored as `{other}` as well.
# /entityFiles and /file send no key, only the message in _UNKNOWN_FILE_ENTITY.
# The key is compared whole and the message from its start, because Bullhorn
# repeats caller text inside other messages ("Invalid field 'unknownEntity'").
# Other errors on a real entity carry other keys (`errors.badSearchQuery`,
# `errors.missingParameter`, `errors.invalidField`, `errors.entityNotFound`).
_UNKNOWN_ENTITY_KEYS = frozenset({"errors.unknownEntity", "errors.searchUnknownEntity", "errors.badCommand"})
_UNKNOWN_FILE_ENTITY = re.compile(r"Invalid value '.*' for 'entityName' must be one of ", re.DOTALL)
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
    "VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
    "ON CONFLICT (hour_utc, user, tool, kind, method, endpoint, status) "
    "DO UPDATE SET count = count + excluded.count"
)

# How long a write may wait for another process's lock on the file. Kept tiny:
# the write runs on the request path. A count that misses is not lost (below).
_BUSY_MS = 50
# Most writes one `record` call makes: its own, then one more for counts that
# arrived while it wrote. It bounds how long other requests' counts can keep a
# request thread busy.
_MAX_ROUNDS = 2
# After a failed write, requests skip the database for this long.
_RETRY_AFTER_S = 1.0
# Most distinct counter rows held in memory while the database is unavailable.
_MAX_PENDING_ROWS = 10_000

# One process serves every tool call from worker threads; the lock serialises
# use of the single cached connection.
_lock = threading.Lock()
_conn: sqlite3.Connection | None = None

# Counts not yet written, {row: count}. `record` only ever adds here and then
# tries a write without waiting, so one slow or locked write never holds up
# another thread's Bullhorn request.
_pending_lock = threading.Lock()
_pending: dict[tuple, int] = {}
_lost = 0  # counts dropped because _pending was full (process lifetime)
_retry_at = 0.0  # time.monotonic() before which requests skip the database
_fault_logged = False  # one WARNING per fault, not one per request

# Off by default: only the served MCP server counts its requests.
_enabled = False


def enable() -> None:
    """Switch recording on for this process. Called by the server's `main()` before
    its first Bullhorn request. Opens nothing: the database is still opened lazily."""
    global _enabled
    _enabled = True


def _reset() -> None:
    """Back to the state at import: recording off, nothing held, connection closed. For tests."""
    global _enabled, _lost, _retry_at, _fault_logged
    close()
    with _pending_lock:
        _pending.clear()
        _lost = 0
    _enabled = False
    _retry_at = 0.0
    _fault_logged = False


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
        # Owner-only: the table holds staff email addresses. Set before WAL is
        # turned on, because SQLite gives the -wal and -shm files the same mode.
        os.close(os.open(str(path), os.O_CREAT | os.O_RDWR, 0o600))
        try:
            os.chmod(str(path), 0o600)
        except OSError:
            pass  # not our file to change; opening it decides whether it is usable
        # check_same_thread=False: each tool call runs in a different worker
        # thread. Without it sqlite3 raises on cross-thread use, record() would
        # swallow that, and the log would silently undercount.
        conn = sqlite3.connect(str(path), timeout=_BUSY_MS / 1000, check_same_thread=False)
        try:
            # WAL keeps a second process on the same file safe (e.g. a local
            # stdio server sharing the home directory): readers never block,
            # and a writer that finds the file locked gives up after _BUSY_MS.
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute(f"PRAGMA busy_timeout={_BUSY_MS}")
            with conn:
                conn.execute(_SCHEMA)
        except Exception:
            conn.close()
            raise
        _conn = conn
    return _conn


def _close_connection() -> None:
    """Drop the cached connection. Call under _lock."""
    global _conn
    if _conn is not None:
        try:
            _conn.close()
        except Exception:
            pass
        _conn = None


def close() -> None:
    """Close the cached connection; the next record or report reopens it.

    Counts still held in memory are kept and written by the next record or report.
    """
    with _lock:
        _close_connection()


def _is_busy(exc: Exception) -> bool:
    """True when another connection holds the file: the cached connection is still good."""
    text = str(exc).lower()
    return isinstance(exc, sqlite3.OperationalError) and ("locked" in text or "busy" in text)


def _flush(wait: bool) -> None:
    """Write the held counts to the database. Never raises.

    `wait=False` is the request path: it returns at once if another thread is
    writing or if a write failed within the last _RETRY_AFTER_S. `wait=True`
    (report, exit) queues for the connection and always tries. A failed write
    puts the counts back.

    A count added while another thread is writing is written by that thread:
    after it lets go of the connection it looks again and goes round once more
    if anything is held. On the request path it stops after _MAX_ROUNDS writes,
    so steady traffic from other threads cannot keep one request thread writing.
    Counts that arrive during its last write, and all counts after a failed
    write, wait for the next request, report or exit.
    """
    rounds = 0
    while True:
        if not wait and rounds >= _MAX_ROUNDS:
            return
        rounds += 1
        if not wait and _time.monotonic() < _retry_at:
            return
        if not _lock.acquire(blocking=wait):
            return
        try:
            written = _write_held()
        except Exception:
            return
        finally:
            _lock.release()
        if not written:
            return
        with _pending_lock:
            if not _pending:
                return


def _write_held() -> bool:
    """Write everything held now in one transaction. Call under _lock.

    Returns False if the write failed (the counts are put back), else True.
    """
    global _retry_at, _fault_logged
    with _pending_lock:
        batch = dict(_pending)
        _pending.clear()
    if not batch:
        return True
    try:
        conn = _connection()
        with conn:
            conn.executemany(_UPSERT, [(*row, count) for row, count in batch.items()])
    except Exception as exc:
        with _pending_lock:
            for row, count in batch.items():
                _pending[row] = _pending.get(row, 0) + count
        _retry_at = _time.monotonic() + _RETRY_AFTER_S
        if not _is_busy(exc):
            _close_connection()
        if not _fault_logged:
            _fault_logged = True
            # The message is SQLite's or the OS's own; it holds no request data.
            _logger.warning(
                "API usage log: could not write to the database, holding counts in memory "
                "and retrying (logged once until it recovers): %s", exc,
            )
        return False
    if _fault_logged:
        _fault_logged = False
        _logger.warning("API usage log: database is writable again, held counts written.")
    return True


@atexit.register
def _flush_at_exit() -> None:
    """Write counts still held in memory when the process ends."""
    _flush(wait=True)


def _unknown_entity(response: Any) -> bool:
    """True when Bullhorn's response says the entity in the path does not exist. Never raises."""
    try:
        if response is None or response.status_code not in (400, 404):
            return False
        body = response.json()
        if not isinstance(body, dict):
            return False
        if body.get("errorMessageKey") in _UNKNOWN_ENTITY_KEYS:
            return True
        return bool(_UNKNOWN_FILE_ENTITY.match(str(body.get("errorMessage") or "")))
    except Exception:
        return False


def endpoint_family(endpoint: str, unknown_entity: bool = False) -> str:
    """Reduce a request path to its family, e.g. `/entity/Candidate/123` to `entity/Candidate/{id}`.

    The query string is dropped and at most 4 segments are kept. ID segments
    (digits or comma-separated digits) become `{id}`. A segment is kept as
    written only if it has the shape of a Bullhorn name (a letter, then up to
    39 letters, digits or underscores); any other segment becomes `{other}`.
    So no record IDs, query values, addresses or phrases are stored.

    The entity (the second segment) comes from a tool argument and is the only
    caller text in a path. With `unknown_entity` (Bullhorn answered that it
    does not know the entity or the command, see _UNKNOWN_ENTITY_KEYS) it is
    stored as `{other}` too, so a made-up name of the right shape
    (`NotAnEntity`, `jane_doe`) makes no row of its own. What is left: a
    made-up name whose request fails with none of those answers (no response
    at all, a 5xx, a 401, or any other error Bullhorn gives before it looks at
    the entity) is stored as written.
    """
    path = str(endpoint).split("?", 1)[0]
    segments = [s for s in path.split("/") if s]
    family = []
    for segment in segments[:_MAX_SEGMENTS]:
        if _ID_SEGMENT.fullmatch(segment):
            family.append("{id}")
        elif _NAME_SEGMENT.fullmatch(segment):
            family.append(segment)
        else:
            family.append(_OTHER_SEGMENT)
    if unknown_entity and len(family) > 1:
        family[1] = _OTHER_SEGMENT
    return "/".join(family)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def record(kind: str, method: str, endpoint: str, status: Any, response: Any = None) -> None:
    """Count one HTTP request sent to Bullhorn. Never raises, never waits for a lock.

    Does nothing unless `enable()` has been called (the MCP server does that).

    The count is added in memory and written straight away: by this thread, or
    by the thread that is writing at that moment. This thread makes at most
    _MAX_ROUNDS short writes. A count stays in memory, and is written with a
    later request, before a report, or when the process exits, if the database
    is locked or failing, or if it arrived during another thread's last write.

    Args:
        kind: `rest`, `rest_retry` (the resend after a 401) or `auth`.
        method: HTTP method.
        endpoint: REST path (reduced to its family here), or one of the fixed
            auth names `oauth/authorize`, `oauth/token`, `login`. Never pass an
            auth URL: it carries credentials.
        status: HTTP status code, or `error` when no response arrived.
        response: The REST response, when there is one. It is only read to see
            whether Bullhorn said the entity does not exist (see `endpoint_family`).
    """
    if not _enabled:
        return
    try:
        row = (
            _now_utc().strftime(_HOUR_FMT),
            call_context.current_user(),
            call_context.current_tool.get(),
            str(kind),
            str(method).upper(),
            endpoint_family(endpoint, _unknown_entity(response)),
            str(status),
        )
        global _lost
        with _pending_lock:
            if row in _pending or len(_pending) < _MAX_PENDING_ROWS:
                _pending[row] = _pending.get(row, 0) + 1
            else:
                _lost += 1
    except Exception:
        return
    _flush(wait=False)


_HOUR_LABEL_FMT = "%Y-%m-%d %H:%M"


def _local(hour_utc: str, zone: ZoneInfo) -> datetime:
    return datetime.strptime(hour_utc, _HOUR_FMT).replace(tzinfo=timezone.utc).astimezone(zone)


def _time_labels(local: datetime) -> dict[str, str]:
    return {
        "hour": local.strftime(_HOUR_LABEL_FMT),
        "day": local.strftime("%Y-%m-%d"),
        # ISO year with ISO week: 29 Dec 2025 is 2026-W01, not 2025-W01.
        "week": local.strftime("%G-W%V"),
        "month": local.strftime("%Y-%m"),
    }


def report(start_date: date, end_date: date, group_by: list[str], tz: str) -> dict[str, Any]:
    """Total the recorded requests between two local dates (inclusive), grouped.

    Hours are stored in UTC and converted to `tz` here, so day, week and month
    boundaries are exact in that zone, daylight saving included.
    `tracking_started` is the earliest recorded hour, in `tz` and in the same
    form as an `hour` label. Counts held in memory are written first; if the
    database would not take them, `not_yet_saved` gives how many requests in
    the date range the totals are missing. `not_counted` gives how many were dropped since the
    process started because too many were held. Both keys appear only when
    non-zero. Raises ValueError for an unknown group key and sqlite3.Error if
    the database cannot be read; the caller turns both into error responses.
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
    _flush(wait=True)
    with _lock:
        conn = _connection()
        fetched = conn.execute(sql, (lower.strftime(_HOUR_FMT), upper.strftime(_HOUR_FMT))).fetchall()
        earliest = conn.execute("SELECT MIN(hour_utc) FROM api_calls").fetchone()[0]

    with _pending_lock:
        held = dict(_pending)
        not_counted = _lost

    # The time work is done once per distinct hour, not once per row: a year
    # has 8,760 hours but can have hundreds of thousands of rows.
    hour_labels: dict[str, dict[str, str] | None] = {}
    totals: dict[tuple, int] = {}
    total = 0
    for row in fetched:
        hour_utc, dim_values, count = row[0], row[1:-1], row[-1]
        if hour_utc not in hour_labels:
            local = _local(hour_utc, zone)
            in_range = start_date <= local.date() <= end_date
            hour_labels[hour_utc] = _time_labels(local) if in_range else None
        labels = hour_labels[hour_utc]
        if labels is None:
            continue
        values = {**labels, **dict(zip(dims, dim_values))}
        group = tuple(values[k] for k in keys)
        totals[group] = totals.get(group, 0) + count
        total += count

    # Held counts outside the date range are not missing from these totals.
    not_yet_saved = sum(
        count for row, count in held.items() if start_date <= _local(row[0], zone).date() <= end_date
    )

    rows = [{**dict(zip(keys, group)), "count": totals[group]} for group in sorted(totals)]
    result: dict[str, Any] = {
        "total": total,
        "rows": rows[:MAX_ROWS],
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "timezone": tz,
        "tracking_started": _local(earliest, zone).strftime(_HOUR_LABEL_FMT) if earliest else None,
    }
    if len(rows) > MAX_ROWS:
        result["truncated"] = True
    if not_yet_saved:
        result["not_yet_saved"] = not_yet_saved
    if not_counted:
        result["not_counted"] = not_counted
    return result
