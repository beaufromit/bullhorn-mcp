"""Amplify-equivalent activity log (CR52, FR-26).

Records the MCP-observed events behind the Amplify estimate: one `call` event
per tool call (Chat), one `fields` event per successful update (Enrich
Standard) and one `match` event per shortlist call that created a JobSubmission
(Match). `amplify_estimate` turns them into activities.

- One append-only SQLite table, one row per event, kept indefinitely. Raw events,
  not counters, because Chat and Match count distinct (user, day) and (job, day).
- Separate from the API usage log (CR51): its own file, table and storage code.
  It shares only `call_context` (who), never data. The two never import each other.
- Recording is off until the MCP server switches it on with `enable()`. Scripts
  that import the server or build a client create no file.
- `record` never raises and never waits: the event is added to an in-memory list
  and written by whichever thread gets the connection without waiting. A write
  that fails puts the events back; they go out with a later event, before a
  report, or at exit. `read_events` includes events still held, so a report's
  totals are right while writes fail, as long as the file can still be opened.
- The database is opened lazily, never at import and not by `enable()`.
"""

import atexit
import logging
import os
import sqlite3
import threading
import time as _time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import call_context

_logger = logging.getLogger(__name__)

# The only values stored in the `kind` column.
KIND_CALL = "call"
KIND_FIELDS = "fields"
KIND_MATCH = "match"

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS events ("
    "ts_utc TEXT NOT NULL, user TEXT NOT NULL, tool TEXT NOT NULL, kind TEXT NOT NULL, "
    "ok INTEGER NOT NULL, fields INTEGER NOT NULL, job_id INTEGER)"
)
_INDEX = "CREATE INDEX IF NOT EXISTS events_ts ON events (ts_utc)"
_INSERT = "INSERT INTO events (ts_utc, user, tool, kind, ok, fields, job_id) VALUES (?, ?, ?, ?, ?, ?, ?)"
_COLUMNS = ("ts_utc", "user", "tool", "kind", "ok", "fields", "job_id")
# Fixed width, so the text sorts in time order and range filters work on it.
TS_FMT = "%Y-%m-%dT%H:%M:%SZ"

# How long a write may wait for another process's lock on the file.
_BUSY_MS = 50
# Writes one `flush(wait=False)` makes: its own, then one more for events that
# arrived while it wrote.
_MAX_ROUNDS = 2
# After a failed write, requests skip the database for this long.
_RETRY_AFTER_S = 1.0
# Most events held in memory while the database is unavailable.
_MAX_PENDING = 10_000

_lock = threading.Lock()  # guards the connection
_conn: sqlite3.Connection | None = None
_pending_lock = threading.Lock()  # guards _pending and _lost
_pending: list[tuple] = []
_lost = 0  # events dropped because _pending was full (process lifetime)
_retry_at = 0.0
_fault_logged = False
_enabled = False


def enable() -> None:
    """Switch recording on for this process (the server's `main()`). Opens nothing."""
    global _enabled
    _enabled = True


def _reset() -> None:
    """Back to the state at import: off, nothing held, connection closed. For tests."""
    global _enabled, _lost, _retry_at, _fault_logged
    close()
    with _pending_lock:
        _pending.clear()
        _lost = 0
    _enabled = False
    _retry_at = 0.0
    _fault_logged = False


def _default_db_path() -> Path:
    return Path.home() / ".local" / "state" / "bullhorn-mcp" / "amplify-activity.sqlite3"


def db_path() -> Path:
    """Database file: BULLHORN_AMPLIFY_DB, else the default. Read per open."""
    configured = os.environ.get("BULLHORN_AMPLIFY_DB", "").strip()
    return Path(configured).expanduser() if configured else _default_db_path()


def _connection() -> sqlite3.Connection:
    """Return the cached connection, opening it on first use. Call under _lock."""
    global _conn
    if _conn is None:
        path = db_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        # Owner-only (the table holds staff email addresses). Created before WAL
        # is switched on, so SQLite gives the -wal and -shm files the same mode.
        os.close(os.open(str(path), os.O_CREAT | os.O_RDWR, 0o600))
        try:
            os.chmod(str(path), 0o600)
        except OSError:
            pass
        # check_same_thread=False: events come from many worker threads; _lock
        # serialises use of the one connection.
        conn = sqlite3.connect(str(path), timeout=_BUSY_MS / 1000, check_same_thread=False)
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute(f"PRAGMA busy_timeout={_BUSY_MS}")
            with conn:
                conn.execute(_SCHEMA)
                conn.execute(_INDEX)
        except Exception:
            conn.close()
            raise
        _conn = conn
    return _conn


def _close_connection() -> None:
    global _conn
    if _conn is not None:
        try:
            _conn.close()
        except Exception:
            pass
        _conn = None


def close() -> None:
    """Close the cached connection. Held events are kept for the next write."""
    with _lock:
        _close_connection()


def _is_busy(exc: Exception) -> bool:
    text = str(exc).lower()
    return isinstance(exc, sqlite3.OperationalError) and ("locked" in text or "busy" in text)


def _write_held() -> bool:
    """Write every held event in one transaction. Call under _lock. False if it failed."""
    global _retry_at, _fault_logged
    with _pending_lock:
        batch = list(_pending)
        _pending.clear()
    if not batch:
        return True
    try:
        conn = _connection()
        with conn:
            conn.executemany(_INSERT, batch)
    except Exception as exc:
        global _lost
        with _pending_lock:
            # Put the batch back in front of anything added meanwhile, within the cap.
            merged = batch + _pending
            _lost += max(0, len(merged) - _MAX_PENDING)
            _pending[:] = merged[:_MAX_PENDING]
        _retry_at = _time.monotonic() + _RETRY_AFTER_S
        if not _is_busy(exc):
            _close_connection()
        if not _fault_logged:
            _fault_logged = True
            # SQLite's or the OS's own message; it holds no event data.
            _logger.warning(
                "Amplify activity log: could not write to the database, holding events in memory "
                "and retrying (logged once until it recovers): %s", exc,
            )
        return False
    if _fault_logged:
        _fault_logged = False
        _logger.warning("Amplify activity log: database is writable again, held events written.")
    return True


def flush(wait: bool = False) -> None:
    """Write held events. Never raises.

    `wait=False` (the event path) returns at once if another thread holds the
    connection or a write failed within the last _RETRY_AFTER_S, and makes at
    most _MAX_ROUNDS writes. `wait=True` (report, exit) queues and always tries.
    """
    rounds = 0
    while True:
        if not wait and (rounds >= _MAX_ROUNDS or _time.monotonic() < _retry_at):
            return
        rounds += 1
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


@atexit.register
def _flush_at_exit() -> None:
    flush(wait=True)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _positive_int(value: Any) -> int | None:
    """`value` as a positive int, else None. A bool is not a number here."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None
    return int(value)


def _record(tool: str, kind: str, ok: bool, fields: int, job_id: int | None, write: bool) -> None:
    if not _enabled:
        return
    try:
        row = (
            _now_utc().strftime(TS_FMT),
            call_context.current_user(),
            str(tool),
            kind,
            1 if ok else 0,
            int(fields),
            job_id,
        )
        global _lost
        with _pending_lock:
            if len(_pending) < _MAX_PENDING:
                _pending.append(row)
            else:
                _lost += 1
    except Exception:
        return
    if write:
        flush(wait=False)


def record_call(tool: str, ok: bool, write: bool = True) -> None:
    """One tool call (Chat). `tool` must be a registered tool name; the caller checks.

    `write=False` only holds the event; the caller then runs `flush()` off the
    event loop (the middleware does this, so it never blocks on SQLite).
    """
    _record(tool, KIND_CALL, ok, 0, None, write)


def record_fields(tool: str, count: Any) -> None:
    """Fields one successful update wrote (Enrich Standard). Ignored unless a positive int."""
    n = _positive_int(count)
    if n is not None:
        _record(tool, KIND_FIELDS, True, n, None, True)


def record_match(tool: str, job_id: Any) -> None:
    """A shortlist call that created at least one JobSubmission on `job_id` (Match).

    Ignored unless `job_id` is a positive int, so no caller text is ever stored.
    """
    n = _positive_int(job_id)
    if n is not None:
        _record(tool, KIND_MATCH, True, 0, n, True)


def read_events(start_utc: datetime, end_utc: datetime) -> tuple[list[dict[str, Any]], str | None, int]:
    """Events with start_utc <= ts < end_utc, the earliest event's ts_utc, and the lost count.

    Held events are written first; any that still could not be written are
    included from memory, so nothing recorded is missing from a report. A missing
    file is not created. Raises sqlite3.Error if the database cannot be read.
    """
    lo, hi = start_utc.strftime(TS_FMT), end_utc.strftime(TS_FMT)
    flush(wait=True)
    with _lock:
        if _conn is None and not db_path().exists():
            # Nothing was ever written here; reading must not create the file.
            fetched, earliest = [], None
        else:
            conn = _connection()
            fetched = conn.execute(
                f"SELECT {', '.join(_COLUMNS)} FROM events WHERE ts_utc >= ? AND ts_utc < ?", (lo, hi)
            ).fetchall()
            earliest = conn.execute("SELECT MIN(ts_utc) FROM events").fetchone()[0]
        # Taken under _lock too: no write can move an event from _pending to the
        # file between the read above and this snapshot, so none is missed.
        with _pending_lock:
            held = list(_pending)
            lost = _lost
    rows = list(fetched) + [r for r in held if lo <= r[0] < hi]
    if held:
        first_held = min(r[0] for r in held)
        earliest = first_held if earliest is None else min(earliest, first_held)
    return [dict(zip(_COLUMNS, r)) for r in rows], earliest, lost
