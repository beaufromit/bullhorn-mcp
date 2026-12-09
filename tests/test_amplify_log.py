"""Sprint 48 (CR52) T48.1: the Amplify activity log's storage and events."""

import ast
import logging
import os
import sqlite3
import stat
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from bullhorn_mcp import amplify_log, usage_log

from tests.conftest import USAGE_TOKEN as TOKEN, amplify_rows as _rows

# Captured at import, before any autouse fixture redirects it.
_REAL_DEFAULT_DB_PATH = amplify_log._default_db_path
SRC = Path(__file__).resolve().parents[1] / "src" / "bullhorn_mcp"
ALL = datetime(2000, 1, 1, tzinfo=timezone.utc), datetime(2100, 1, 1, tzinfo=timezone.utc)


def _imported_names(path):
    """Every module and name a source file imports."""
    names = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names.update(part for a in node.names for part in a.name.split("."))
        elif isinstance(node, ast.ImportFrom):
            names.update((node.module or "").split("."))
            names.update(a.name for a in node.names)
    return names


def _facts(rows=None):
    keys = ("user", "tool", "kind", "ok", "fields", "job_id")
    return [tuple(r[k] for k in keys) for r in (_rows() if rows is None else rows)]


def _token(email):
    return patch(TOKEN, return_value=SimpleNamespace(claims={"email": email}))


def _hold_write_lock():
    """A second connection holding the write lock, as another process would."""
    other = sqlite3.connect(str(amplify_log.db_path()), isolation_level=None)
    other.execute("BEGIN IMMEDIATE")
    return other


def test_record_call_ok_and_failed():
    with _token("Consultant@Example.com"):
        amplify_log.record_call("get_job", True)
        amplify_log.record_call("get_job", False)
    assert _facts() == [
        ("consultant@example.com", "get_job", "call", 1, 0, None),
        ("consultant@example.com", "get_job", "call", 0, 0, None),
    ]


def test_record_call_without_token_is_none_user():
    with patch(TOKEN, return_value=None):
        amplify_log.record_call("list_jobs", True)
    assert _facts() == [("(none)", "list_jobs", "call", 1, 0, None)]


def test_record_fields_count():
    amplify_log.record_fields("update_record", 3)
    assert _facts() == [("(none)", "update_record", "fields", 1, 3, None)]


@pytest.mark.parametrize("bad", [0, -2, True, "3", 2.5, None])
def test_record_fields_ignores_non_positive_int(bad):
    amplify_log.record_fields("update_job", bad)
    assert _rows() == []


def test_record_match_job():
    amplify_log.record_match("shortlist_candidates", 51437)
    assert _facts() == [("(none)", "shortlist_candidates", "match", 1, 0, 51437)]


@pytest.mark.parametrize("bad", ["51437", "1 OR 1=1", 0, -1, False, None, 3.0])
def test_record_match_stores_only_a_positive_int_job(bad):
    """No caller text can reach the job_id column."""
    amplify_log.record_match("shortlist_candidate", bad)
    assert _rows() == []


def test_timestamp_is_utc_seconds():
    fixed = datetime(2026, 12, 9, 23, 30, 5, 123456, tzinfo=timezone.utc)
    with patch.object(amplify_log, "_now_utc", return_value=fixed):
        amplify_log.record_call("get_job", True)
    assert _rows()[0]["ts_utc"] == "2026-12-09T23:30:05Z"


def test_disabled_records_nothing_and_creates_no_file():
    amplify_log._reset()  # off, as at import
    amplify_log.record_call("get_job", True)
    amplify_log.record_fields("update_job", 2)
    amplify_log.record_match("shortlist_candidate", 5)
    assert not amplify_log.db_path().exists()
    assert amplify_log._pending == []


def test_never_raises_on_sqlite_error(monkeypatch, caplog):
    def broken():
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(amplify_log, "_connection", broken)
    with caplog.at_level(logging.WARNING, logger="bullhorn_mcp.amplify_log"):
        assert amplify_log.record_call("get_job", True) is None
        assert amplify_log.record_fields("update_job", 2) is None
        assert amplify_log.record_match("shortlist_candidate", 5) is None
    warnings = [r for r in caplog.records if r.name == "bullhorn_mcp.amplify_log"]
    assert len(warnings) == 1  # one per fault, not one per event
    assert "disk I/O error" in warnings[0].getMessage()
    assert len(amplify_log._pending) == 3  # held, not lost


def test_persistent_fault_warns_once_then_recovers_and_keeps_events(monkeypatch, caplog):
    real = amplify_log._connection

    def broken():
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(amplify_log, "_RETRY_AFTER_S", 0)
    monkeypatch.setattr(amplify_log, "_connection", broken)
    with caplog.at_level(logging.WARNING, logger="bullhorn_mcp.amplify_log"):
        for _ in range(5):
            amplify_log.record_call("get_job", True)
        monkeypatch.setattr(amplify_log, "_connection", real)
        amplify_log.record_call("get_job", True)
    messages = [r.getMessage() for r in caplog.records if r.name == "bullhorn_mcp.amplify_log"]
    assert len(messages) == 2 and "writable again" in messages[1]
    assert len(_rows()) == 6
    assert amplify_log._pending == []


def test_record_does_not_wait_on_a_locked_database_and_keeps_events(monkeypatch):
    amplify_log.record_call("get_job", True)
    other = _hold_write_lock()
    try:
        started = time.monotonic()
        for _ in range(10):
            amplify_log.record_call("get_job", True)
        assert time.monotonic() - started < 1.0
        assert len(amplify_log._pending) == 10
        assert amplify_log._conn is not None  # a locked file is not a broken connection
    finally:
        other.execute("ROLLBACK")
        other.close()
    monkeypatch.setattr(amplify_log, "_retry_at", 0.0)
    amplify_log.record_call("get_job", True)
    assert len(_rows()) == 12


def test_read_events_includes_events_still_held(monkeypatch):
    """A report's totals are right even while the file cannot be written."""
    amplify_log.record_call("get_job", True)
    monkeypatch.setattr(amplify_log, "_write_held", lambda: False)
    amplify_log.record_match("shortlist_candidate", 7)  # held in memory
    events, earliest, lost = amplify_log.read_events(*ALL)
    assert sorted(e["kind"] for e in events) == ["call", "match"]
    assert earliest is not None and lost == 0


def test_read_events_filters_by_utc_window():
    times = [datetime(2026, 12, d, 12, tzinfo=timezone.utc) for d in (1, 2, 3)]
    for t in times:
        with patch.object(amplify_log, "_now_utc", return_value=t):
            amplify_log.record_call("get_job", True)
    events, earliest, _ = amplify_log.read_events(times[1], times[2])
    assert [e["ts_utc"] for e in events] == ["2026-12-02T12:00:00Z"]
    assert earliest == "2026-12-01T12:00:00Z"


def test_pending_cap_counts_lost(monkeypatch):
    monkeypatch.setattr(amplify_log, "_MAX_PENDING", 2)
    monkeypatch.setattr(amplify_log, "_write_held", lambda: False)
    for _ in range(5):
        amplify_log.record_call("get_job", True)
    assert len(amplify_log._pending) == 2
    assert amplify_log._lost == 3


def test_db_path_from_env(monkeypatch, tmp_path):
    target = tmp_path / "elsewhere" / "amplify.sqlite3"
    monkeypatch.setenv("BULLHORN_AMPLIFY_DB", str(target))
    assert amplify_log.db_path() == target
    amplify_log.record_call("get_job", True)
    assert target.is_file()


def test_default_path(monkeypatch):
    monkeypatch.delenv("BULLHORN_AMPLIFY_DB", raising=False)
    monkeypatch.setattr(amplify_log, "_default_db_path", lambda: Path("/x/amplify-activity.sqlite3"))
    assert amplify_log.db_path() == Path("/x/amplify-activity.sqlite3")
    # The real default, captured at import (the autouse fixture redirects the module's).
    expected = Path.home() / ".local" / "state" / "bullhorn-mcp" / "amplify-activity.sqlite3"
    assert _REAL_DEFAULT_DB_PATH() == expected


def test_file_created_owner_only():
    amplify_log.record_call("get_job", True)
    for suffix in ("", "-wal", "-shm"):
        path = Path(str(amplify_log.db_path()) + suffix)
        if path.exists():
            assert stat.S_IMODE(path.stat().st_mode) == 0o600, path


def test_not_opened_at_import(tmp_path):
    """Importing the server (as scripts/measure_descriptions.py does) creates no database."""
    db = tmp_path / "state" / "amplify-activity.sqlite3"
    env = {**os.environ, "BULLHORN_AMPLIFY_DB": str(db), "MCP_TRANSPORT": "stdio"}
    code = (
        "import bullhorn_mcp.amplify_log, bullhorn_mcp.amplify_estimate, bullhorn_mcp.server;"
        "print(bullhorn_mcp.amplify_log._conn, bullhorn_mcp.amplify_log._enabled)"
    )
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "None False"
    assert not db.exists()


def test_separate_file_from_usage_log():
    """Owner rule: the two logs share no file, table or import."""
    amplify_log.record_call("get_job", True)
    assert amplify_log.db_path() != usage_log.db_path()
    with sqlite3.connect(str(amplify_log.db_path())) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert tables == {"events"}
    for mine, other in (("amplify_log", "usage_log"), ("usage_log", "amplify_log"), ("amplify_estimate", "usage_log")):
        assert other not in _imported_names(SRC / f"{mine}.py"), f"{mine}.py imports {other}"


def test_concurrent_writes():
    """Opened in this thread, written from 8 others; every event lands."""
    amplify_log.record_call("get_job", True)
    errors = []

    def worker():
        try:
            for _ in range(50):
                amplify_log.record_call("get_job", True)
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)
    amplify_log.flush(wait=True)
    assert errors == []
    assert len(_rows()) == 1 + 8 * 50


def test_held_events_written_at_exit_flush(monkeypatch):
    amplify_log.record_call("get_job", True, write=False)
    assert _rows() == []
    amplify_log._flush_at_exit()
    assert len(_rows()) == 1


def test_read_events_does_not_create_a_missing_file():
    amplify_log._reset()  # recording off, nothing held
    assert not amplify_log.db_path().exists()

    assert amplify_log.read_events(*ALL) == ([], None, 0)
    assert not amplify_log.db_path().exists()
