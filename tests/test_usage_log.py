"""Tests for the Bullhorn API usage log (CR51): storage (T47.2) and request hooks (T47.3).

The autouse `isolated_usage_db` fixture in conftest.py points BULLHORN_USAGE_DB at
a per-test file, so these tests read back exactly what they recorded.
"""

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
from unittest.mock import Mock, PropertyMock, patch

import httpx
import pytest
import respx

from bullhorn_mcp import call_context, usage_log
from bullhorn_mcp import duplicate_retrieval as dr
from bullhorn_mcp.auth import AuthenticationError, BullhornAuth
from bullhorn_mcp.client import BullhornAPIError, BullhornClient
from bullhorn_mcp.duplicates import CandidateProfile, default_match_config

from tests.conftest import USAGE_TOKEN as TOKEN, usage_rows as _rows

# Captured at import, before the autouse fixture redirects it for each test.
_REAL_DEFAULT_DB_PATH = usage_log._default_db_path

def _hold_write_lock():
    """A second connection holding the database's write lock, as another process would."""
    other = sqlite3.connect(str(usage_log.db_path()), isolation_level=None)
    other.execute("BEGIN IMMEDIATE")
    return other


# ---------------------------------------------------------------------------
# T47.2 record and storage
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "endpoint, family",
    [
        ("/entity/Candidate/123", "entity/Candidate/{id}"),
        ("/entity/Candidate/123/primarySkills", "entity/Candidate/{id}/primarySkills"),
        ("/search/Candidate", "search/Candidate"),
        ("/query/CorporateUser", "query/CorporateUser"),
        ("/entityFiles/Candidate/173063", "entityFiles/Candidate/{id}"),
        ("/meta/JobOrder", "meta/JobOrder"),
        ("/entity/JobOrder", "entity/JobOrder"),
        # The query string is dropped: it can hold names, emails and tokens.
        ("/search/Candidate?query=email:jane@example.com&BhRestToken=abc", "search/Candidate"),
        # Comma-separated id lists are ids too.
        ("/entity/Candidate/1,2,3", "entity/Candidate/{id}"),
        # At most 4 segments are kept.
        ("/entity/Tearsheet/55/candidates/101,102", "entity/Tearsheet/{id}/candidates"),
        ("/file/Candidate/173063/328152", "file/Candidate/{id}/{id}"),
        # A segment that only contains digits among letters is a name, not an id.
        ("/entity/Candidate/123/customText1", "entity/Candidate/{id}/customText1"),
        # Text that cannot be a name is never stored, accepted or not.
        ("/search/Candidate/jane.doe@example.com/Secret Co", "search/Candidate/{other}/{other}"),
        ("/query/Zzz Not An Entity 12345", "query/{other}"),
        ("/meta/O'Brien", "meta/{other}"),
        ("/search/1abc", "search/{other}"),
        ("/search/" + "A" * 41, "search/{other}"),
        ("/search/" + "A" * 40, "search/" + "A" * 40),
        # The longest real Bullhorn name used here still passes.
        ("/query/ClientCorporationFileAttachment", "query/ClientCorporationFileAttachment"),
        ("/resume/parseToCandidateViaJson", "resume/parseToCandidateViaJson"),
        # Auth names pass through unchanged.
        ("oauth/authorize", "oauth/authorize"),
        ("oauth/token", "oauth/token"),
        ("login", "login"),
    ],
)
def test_endpoint_family_parametrised(endpoint, family):
    """The family of a request Bullhorn accepted (2xx): names are kept as written."""
    assert usage_log.endpoint_family(endpoint, accepted=True) == family


@pytest.mark.parametrize(
    "endpoint, family",
    [
        ("/search/SecretCo", "search/{other}"),
        ("/query/jane_doe", "query/{other}"),
        ("/meta/Zzz1", "meta/{other}"),
        ("/entity/Zzz1/1", "entity/{other}/{id}"),
        ("/entity/Candidate/jane_doe/notes", "entity/{other}/{other}/{other}"),
        ("/entityFiles/Zzz1/1", "entityFiles/{other}/{id}"),
        ("/file/Zzz1/1/raw", "file/{other}/{id}/{other}"),
        ("/search", "search"),
        # Paths that are fixed text in auth.py and client.py hold no tool argument.
        ("oauth/authorize", "oauth/authorize"),
        ("oauth/token", "oauth/token"),
        ("login", "login"),
        ("/resume/parseToCandidate", "resume/parseToCandidate"),
        ("/resume/parseToCandidateViaJson", "resume/parseToCandidateViaJson"),
        ("/settings/fileTypeList,clientCorporationFileTypeList", "settings/fileTypeList,clientCorporationFileTypeList"),
        ("", ""),
    ],
)
def test_endpoint_family_keeps_no_name_bullhorn_has_not_accepted(endpoint, family):
    """Not a 2xx and nothing accepted before: every name after the verb is `{other}`."""
    assert usage_log._accepted_names == set()
    assert usage_log.endpoint_family(endpoint) == family


def test_names_are_accepted_by_a_2xx_and_then_kept_on_failures():
    usage_log.record("rest", "GET", "/entity/Candidate/173063/notes", 404)
    usage_log.record("rest", "GET", "/entity/Candidate/173063/notes", 200)
    usage_log.record("rest", "GET", "/entity/Candidate/173063/notes", 404)
    usage_log.record("rest", "GET", "/search/Candidate", "error")
    usage_log.record("rest", "GET", "/search/JobOrder", 500)

    assert usage_log._accepted_names == {"Candidate", "notes"}
    assert sorted((r["endpoint"], r["status"], r["count"]) for r in _rows()) == [
        ("entity/Candidate/{id}/notes", "200", 1),
        ("entity/Candidate/{id}/notes", "404", 1),
        ("entity/{other}/{id}/{other}", "404", 1),
        ("search/Candidate", "error", 1),
        ("search/{other}", "500", 1),
    ]


@pytest.mark.parametrize("status", [400, 401, 404, 500, 302, "error", None, "2xx"])
@pytest.mark.parametrize(
    "path, family",
    [
        ("/search/SecretCo", "search/{other}"),
        ("/query/jane_doe", "query/{other}"),
        ("/search/candidate", "search/{other}"),
        ("/meta/JaneDoe", "meta/{other}"),
        # A made-up word in the ID position (search_notes takes the ID from an untyped dict).
        ("/entity/Candidate/jane_doe/notes", "entity/Candidate/{other}/notes"),
        ("/entity/Candidate/JaneDoe", "entity/Candidate/{other}"),
        ("/entity/Candidate/173063/SecretThing", "entity/Candidate/{id}/{other}"),
        ("/entityFiles/jane_doe/1", "entityFiles/{other}/{id}"),
    ],
)
def test_made_up_names_never_make_a_row_whatever_bullhorn_answers(path, family, status):
    """The rule does not read Bullhorn's error, so it holds for every failure, on a server
    where the real names in the path have been accepted before."""
    usage_log.record("rest", "GET", "/entity/Candidate/173063/notes", 200)

    usage_log.record("rest", "GET", path, status)

    endpoints = {r["endpoint"] for r in _rows()}
    assert endpoints == {"entity/Candidate/{id}/notes", family}
    assert usage_log._accepted_names == {"Candidate", "notes"}


def test_reset_forgets_accepted_names():
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    assert usage_log._accepted_names == {"Candidate"}

    usage_log._reset()

    assert usage_log._accepted_names == set()


def test_record_upserts_count():
    for _ in range(3):
        usage_log.record("rest", "GET", "/entity/Candidate/1", 200)
    usage_log.record("rest", "GET", "/entity/Candidate/2", 404)

    rows = _rows()
    assert [(r["endpoint"], r["status"], r["count"]) for r in rows] == [
        ("entity/Candidate/{id}", "200", 3),
        ("entity/Candidate/{id}", "404", 1),
    ]
    assert {r["method"] for r in rows} == {"GET"}
    assert {r["kind"] for r in rows} == {"rest"}


def test_record_buckets_by_utc_hour(monkeypatch):
    times = iter(
        [
            datetime(2026, 12, 8, 14, 5, tzinfo=timezone.utc),
            datetime(2026, 12, 8, 14, 59, 59, tzinfo=timezone.utc),
            datetime(2026, 12, 8, 15, 0, tzinfo=timezone.utc),
        ]
    )
    monkeypatch.setattr(usage_log, "_now_utc", lambda: next(times))
    for _ in range(3):
        usage_log.record("rest", "GET", "/search/JobOrder", 200)

    assert [(r["hour_utc"], r["count"]) for r in _rows()] == [
        ("2026-12-08T14:00Z", 2),
        ("2026-12-08T15:00Z", 1),
    ]


def test_record_carries_user_and_tool_from_context():
    usage_log.record("rest", "GET", "/search/JobOrder", 200)

    reset = call_context.current_tool.set("list_jobs")
    try:
        with patch(TOKEN, return_value=SimpleNamespace(claims={"sub": "s1", "email": "Admin@Example.com"})):
            usage_log.record("rest", "GET", "/search/JobOrder", 200)
    finally:
        call_context.current_tool.reset(reset)

    assert sorted((r["user"], r["tool"], r["count"]) for r in _rows()) == [
        ("(none)", "(none)", 1),
        ("admin@example.com", "list_jobs", 1),
    ]


def test_record_never_raises_on_sqlite_error(monkeypatch, caplog):
    def broken():
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(usage_log, "_connection", broken)
    with caplog.at_level(logging.WARNING, logger="bullhorn_mcp.usage_log"):
        assert usage_log.record("rest", "GET", "/search/JobOrder", 200) is None

    warnings = [r for r in caplog.records if r.name == "bullhorn_mcp.usage_log"]
    assert len(warnings) == 1
    assert warnings[0].levelno == logging.WARNING
    assert "disk I/O error" in warnings[0].getMessage()


def test_persistent_fault_warns_once_and_keeps_the_counts(monkeypatch, caplog):
    """A fault that lasts logs one WARNING, not one per request, and no count is lost."""
    real_connection = usage_log._connection

    def broken():
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(usage_log, "_RETRY_AFTER_S", 0)
    monkeypatch.setattr(usage_log, "_connection", broken)
    with caplog.at_level(logging.WARNING, logger="bullhorn_mcp.usage_log"):
        for _ in range(5):
            usage_log.record("rest", "GET", "/search/JobOrder", 200)
        assert len([r for r in caplog.records if r.name == "bullhorn_mcp.usage_log"]) == 1

        monkeypatch.setattr(usage_log, "_connection", real_connection)
        usage_log.record("rest", "GET", "/search/JobOrder", 200)

    assert [r["count"] for r in _rows()] == [6]
    messages = [r.getMessage() for r in caplog.records if r.name == "bullhorn_mcp.usage_log"]
    assert len(messages) == 2 and "writable again" in messages[1]


def test_failed_write_is_not_retried_on_every_request(monkeypatch):
    """After a failure, requests skip the database until the retry time."""
    attempts = []

    def broken():
        attempts.append(1)
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(usage_log, "_connection", broken)
    for _ in range(20):
        usage_log.record("rest", "GET", "/search/JobOrder", 200)

    assert len(attempts) == 1
    assert sum(usage_log._pending.values()) == 20


def test_record_does_not_wait_on_a_locked_database_and_keeps_the_count(monkeypatch):
    """Another connection holds the write lock: record returns at once, the count lands later."""
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    other = _hold_write_lock()
    try:
        started = time.monotonic()
        for _ in range(10):
            usage_log.record("rest", "GET", "/search/Candidate", 200)
        elapsed = time.monotonic() - started
        assert elapsed < 1.0, f"record waited {elapsed:.2f}s on a locked database"
        assert sum(usage_log._pending.values()) == 10
        # The connection is kept: a locked file is not a broken connection.
        assert usage_log._conn is not None
    finally:
        other.execute("ROLLBACK")
        other.close()

    monkeypatch.setattr(usage_log, "_retry_at", 0.0)
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    assert [r["count"] for r in _rows()] == [12]
    assert usage_log._pending == {}


def test_locked_database_does_not_hold_up_other_threads():
    """Threads recording while the file is locked all return quickly; none queues behind another."""
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    other = _hold_write_lock()
    try:
        started = time.monotonic()
        threads = [
            threading.Thread(target=usage_log.record, args=("rest", "GET", "/search/Candidate", 200))
            for _ in range(8)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        elapsed = time.monotonic() - started
    finally:
        other.execute("ROLLBACK")
        other.close()

    assert elapsed < 1.0, f"8 records took {elapsed:.2f}s on a locked database"
    assert sum(usage_log._pending.values()) == 8


def test_count_added_while_another_thread_writes_is_written_by_that_thread(monkeypatch):
    """A record that arrives while the connection is in use is skipped by its own thread
    (the lock is held) and picked up by the writing thread's second look. Nothing stays held."""
    real_connection = usage_log._connection
    nested = []

    def connection_with_a_late_arrival():
        if not nested:
            nested.append(1)
            # Runs while the writer holds _lock, as a second thread's record would.
            usage_log.record("rest", "GET", "/search/JobOrder", 200)
            assert sum(usage_log._pending.values()) == 1
        return real_connection()

    monkeypatch.setattr(usage_log, "_connection", connection_with_a_late_arrival)
    usage_log.record("rest", "GET", "/search/Candidate", 200)

    assert usage_log._pending == {}
    assert sorted((r["endpoint"], r["count"]) for r in _rows()) == [("search/Candidate", 1), ("search/JobOrder", 1)]


def test_request_thread_stops_writing_other_threads_counts_after_two_rounds(monkeypatch):
    """Counts keep arriving during every write: the request thread writes twice and returns,
    and what arrived during its last write waits for the next request."""
    real_connection = usage_log._connection
    writes = []

    def connection_with_steady_arrivals():
        writes.append(1)
        usage_log._pending[("2026-12-08T10:00Z", "(none)", "(none)", "rest", "GET", f"search/E{len(writes)}", "200")] = 1
        return real_connection()

    monkeypatch.setattr(usage_log, "_connection", connection_with_steady_arrivals)
    usage_log.record("rest", "GET", "/search/Candidate", 200)

    assert len(writes) == usage_log._MAX_ROUNDS == 2
    assert [k[5] for k in usage_log._pending] == ["search/E2"]
    assert sorted(r["endpoint"] for r in _rows()) == ["search/Candidate", "search/E1"]

    # A report (and the exit hook) is not limited: it writes until nothing is held.
    monkeypatch.setattr(usage_log, "_connection", real_connection)
    usage_log._flush(wait=True)
    assert usage_log._pending == {}


def test_flush_gives_up_after_a_failed_write_instead_of_going_round(monkeypatch):
    attempts = []

    def broken():
        attempts.append(1)
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(usage_log, "_connection", broken)
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    usage_log._flush(wait=True)

    assert len(attempts) == 2  # one per call, no loop
    assert sum(usage_log._pending.values()) == 1


def test_not_yet_saved_counts_only_held_requests_in_the_date_range(monkeypatch):
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    today = usage_log._now_utc().date()
    other = _hold_write_lock()
    try:
        usage_log.record("rest", "GET", "/search/Candidate", 200)
        last_year = today.replace(year=today.year - 1, day=1)
        past = usage_log.report(last_year, last_year, ["day"], "UTC")
        monkeypatch.setattr(usage_log, "_retry_at", 0.0)
        current = usage_log.report(today, today, ["day"], "UTC")
    finally:
        other.execute("ROLLBACK")
        other.close()

    assert past["total"] == 0
    assert "not_yet_saved" not in past
    assert current["not_yet_saved"] == 1


def test_report_writes_held_counts_first_and_says_when_it_cannot(monkeypatch):
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    today = usage_log._now_utc().date()
    other = _hold_write_lock()
    try:
        usage_log.record("rest", "GET", "/search/Candidate", 200)
        usage_log.record("rest", "GET", "/search/Candidate", 200)
        locked = usage_log.report(today, today, ["kind"], "UTC")
    finally:
        other.execute("ROLLBACK")
        other.close()

    # Reading still works while the file is write-locked; the report owns up to the gap.
    assert locked["total"] == 1
    assert locked["not_yet_saved"] == 2

    free = usage_log.report(today, today, ["kind"], "UTC")
    assert free["total"] == 3
    assert "not_yet_saved" not in free
    assert "not_counted" not in free


def test_held_counts_are_capped_and_the_report_says_how_many_were_dropped(monkeypatch):
    def broken():
        raise sqlite3.OperationalError("disk I/O error")

    real_connection = usage_log._connection
    monkeypatch.setattr(usage_log, "_MAX_PENDING_ROWS", 2)
    monkeypatch.setattr(usage_log, "_connection", broken)
    for entity in ("A", "B", "C", "D", "A"):
        usage_log.record("rest", "GET", f"/search/{entity}", 200)  # 2xx: the names are kept

    assert sorted(k[5] for k in usage_log._pending) == ["search/A", "search/B"]
    assert sum(usage_log._pending.values()) == 3

    monkeypatch.setattr(usage_log, "_connection", real_connection)
    today = usage_log._now_utc().date()
    out = usage_log.report(today, today, ["endpoint"], "UTC")
    assert out["total"] == 3
    assert out["not_counted"] == 2
    assert "not_yet_saved" not in out


def test_held_counts_written_at_exit(monkeypatch):
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    other = _hold_write_lock()
    try:
        usage_log.record("rest", "GET", "/search/Candidate", 200)
    finally:
        other.execute("ROLLBACK")
        other.close()
    assert [r["count"] for r in _rows()] == [1]

    usage_log._flush_at_exit()

    assert [r["count"] for r in _rows()] == [2]


def test_database_files_are_owner_only():
    """The table holds staff emails: the file and its -wal and -shm are mode 0600."""
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    db = usage_log.db_path()

    for path in (db, Path(f"{db}-wal"), Path(f"{db}-shm")):
        assert path.exists(), path
        assert stat.S_IMODE(path.stat().st_mode) == 0o600, path


def test_existing_database_file_is_tightened(monkeypatch, tmp_path):
    target = tmp_path / "old.sqlite3"
    target.touch(mode=0o644)
    target.chmod(0o644)
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(target))

    usage_log.record("rest", "GET", "/search/Candidate", 200)

    assert stat.S_IMODE(target.stat().st_mode) == 0o600
    assert [r["count"] for r in _rows()] == [1]


# ---------------------------------------------------------------------------
# Recording is off unless the server switches it on (owner, 2026-12-08)
# ---------------------------------------------------------------------------


def test_recording_is_off_by_default_and_creates_nothing(monkeypatch, tmp_path):
    target = tmp_path / "state" / "api-usage.sqlite3"
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(target))
    usage_log._reset()
    assert usage_log._enabled is False

    usage_log.record("rest", "GET", "/search/Candidate", 200)
    usage_log._flush_at_exit()

    assert usage_log._pending == {}
    assert usage_log._conn is None
    assert not target.exists()
    assert not target.parent.exists()


def test_enable_opens_nothing(monkeypatch, tmp_path):
    target = tmp_path / "state" / "api-usage.sqlite3"
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(target))
    usage_log._reset()

    usage_log.enable()

    assert usage_log._enabled is True
    assert usage_log._conn is None
    assert not target.parent.exists()
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    assert [r["count"] for r in _rows()] == [1]


def test_fresh_process_using_only_the_client_records_nothing(tmp_path):
    """What a live script does: import auth and client, record a request. No file, no FastMCP."""
    db = tmp_path / "state" / "api-usage.sqlite3"
    env = {**os.environ, "BULLHORN_USAGE_DB": str(db), "MCP_TRANSPORT": "stdio"}
    code = (
        "import sys;"
        "import bullhorn_mcp.auth, bullhorn_mcp.client, bullhorn_mcp.usage_log as u;"
        "u.record('rest', 'GET', '/search/Candidate', 200);"
        "print(u._enabled, 'fastmcp' in sys.modules)"
    )
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "False False"
    assert not db.parent.exists()


def test_importing_the_server_does_not_switch_recording_on(tmp_path):
    """scripts/measure_descriptions.py imports the server module; that alone must not record."""
    db = tmp_path / "state" / "api-usage.sqlite3"
    env = {**os.environ, "BULLHORN_USAGE_DB": str(db), "MCP_TRANSPORT": "stdio"}
    code = (
        "import bullhorn_mcp.server, bullhorn_mcp.usage_log as u;"
        "u.record('rest', 'GET', '/search/Candidate', 200);"
        "print(u._enabled)"
    )
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "False"
    assert not db.parent.exists()


def test_record_never_raises_when_db_path_unusable(monkeypatch, tmp_path, caplog):
    """A path that cannot be a database (a directory in the way) is swallowed, then recovers."""
    blocker = tmp_path / "not-a-dir"
    blocker.write_text("x")
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(blocker / "api-usage.sqlite3"))
    with caplog.at_level(logging.WARNING, logger="bullhorn_mcp.usage_log"):
        usage_log.record("rest", "GET", "/search/JobOrder", 200)
    assert any(r.name == "bullhorn_mcp.usage_log" for r in caplog.records)

    # Once the path is good again the next record lands, with the one that was held:
    # a failure is not sticky and loses nothing.
    good = tmp_path / "good.sqlite3"
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(good))
    monkeypatch.setattr(usage_log, "_retry_at", 0.0)
    usage_log.record("rest", "GET", "/search/JobOrder", 200)
    assert [r["count"] for r in _rows()] == [2]


def test_db_path_from_env(monkeypatch, tmp_path):
    target = tmp_path / "elsewhere" / "usage.sqlite3"
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(target))
    assert usage_log.db_path() == target

    usage_log.record("auth", "GET", "login", 200)
    assert target.exists()
    assert [(r["kind"], r["endpoint"]) for r in _rows()] == [("auth", "login")]


def test_db_path_default_beside_match_log(monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    monkeypatch.setattr(usage_log, "_default_db_path", _REAL_DEFAULT_DB_PATH)
    expected = tmp_path / ".local" / "state" / "bullhorn-mcp" / "api-usage.sqlite3"

    monkeypatch.delenv("BULLHORN_USAGE_DB")
    assert usage_log.db_path() == expected
    # An empty value means unset, not "a database called ''".
    monkeypatch.setenv("BULLHORN_USAGE_DB", "  ")
    assert usage_log.db_path() == expected


def test_db_not_opened_at_import(tmp_path):
    """Import-time safety: importing the modules that record must not create the database."""
    db = tmp_path / "state" / "api-usage.sqlite3"
    env = {**os.environ, "BULLHORN_USAGE_DB": str(db), "MCP_TRANSPORT": "stdio"}
    code = (
        "import bullhorn_mcp.usage_log, bullhorn_mcp.client, bullhorn_mcp.auth, bullhorn_mcp.server;"
        "print(bullhorn_mcp.usage_log._conn)"
    )
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "None"
    assert not db.exists()
    assert not db.parent.exists()


def test_parent_dir_created(monkeypatch, tmp_path):
    target = tmp_path / "a" / "b" / "c" / "api-usage.sqlite3"
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(target))
    assert not target.parent.exists()

    usage_log.record("rest", "GET", "/meta/JobOrder", 200)
    assert target.is_file()


def test_concurrent_records_all_counted():
    """The connection is opened in this thread and written from 8 others; every count lands."""
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    errors = []

    def worker():
        try:
            for _ in range(50):
                usage_log.record("rest", "GET", "/search/Candidate", 200)
        except Exception as exc:  # record must never raise
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)

    assert errors == []
    rows = _rows()
    assert len(rows) == 1
    assert rows[0]["count"] == 1 + 8 * 50


def test_wal_mode_and_second_connection_can_write():
    """WAL: another process that writes to the same file and commits is safe."""
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    other = sqlite3.connect(os.environ["BULLHORN_USAGE_DB"])
    try:
        assert other.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        other.execute(usage_log._UPSERT, ("2026-12-08T14:00Z", "(none)", "(none)", "rest", "GET", "search/Candidate", "200", 1))
        other.commit()
    finally:
        other.close()
    usage_log.record("rest", "GET", "/search/Candidate", 200)
    assert sum(r["count"] for r in _rows()) == 3


# ---------------------------------------------------------------------------
# T47.3 hooks in client.py, auth.py and duplicate_retrieval.py
# ---------------------------------------------------------------------------


def _counts():
    """Stored rows folded to {(kind, method, endpoint, status): count}, ignoring hour, user and tool."""
    out = {}
    for r in _rows():
        key = (r["kind"], r["method"], r["endpoint"], r["status"])
        out[key] = out.get(key, 0) + r["count"]
    return out


@pytest.fixture
def rest_client(mock_session):
    """A real BullhornClient over a mocked auth that always serves mock_session.

    The names in these tests' paths are marked as accepted, as on a running server where
    the endpoints have answered 2xx before; then a failed request keeps its endpoint.
    `test_first_failure_before_any_success_hides_the_names` covers the other case.
    """
    usage_log._accepted_names.update({"JobOrder", "Candidate", "raw"})
    auth = Mock(spec=BullhornAuth)
    type(auth).session = PropertyMock(return_value=mock_session)
    return BullhornClient(auth)


ENTITY_URL = "/entity/JobOrder/51437"
ENTITY_FAMILY = "entity/JobOrder/{id}"


@respx.mock
def test_request_records_rest(rest_client, mock_session):
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(return_value=httpx.Response(200, json={"data": {"id": 51437}}))

    assert rest_client._request("GET", ENTITY_URL) == {"data": {"id": 51437}}

    assert _counts() == {("rest", "GET", ENTITY_FAMILY, "200"): 1}


@respx.mock
def test_client_request_with_recording_off_succeeds_and_writes_nothing(rest_client, mock_session, tmp_path, monkeypatch):
    target = tmp_path / "off" / "api-usage.sqlite3"
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(target))
    usage_log._reset()
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(return_value=httpx.Response(200, json={"data": {"id": 51437}}))

    assert rest_client._request("GET", ENTITY_URL) == {"data": {"id": 51437}}

    assert usage_log._pending == {}
    assert not target.parent.exists()


@respx.mock
def test_first_failure_before_any_success_hides_the_names(mock_session):
    """Nothing accepted yet (a fresh process): the 401 has no names, the 200 retry has them,
    and a failure after that keeps them."""
    auth = Mock(spec=BullhornAuth)
    type(auth).session = PropertyMock(return_value=mock_session)
    client = BullhornClient(auth)
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(
        side_effect=[httpx.Response(401), httpx.Response(200, json={"data": {"id": 51437}}), httpx.Response(500)]
    )
    with patch.object(client, "_refresh_after_401", return_value=mock_session):
        client._request("GET", ENTITY_URL)
    with pytest.raises(BullhornAPIError):
        client._request("GET", ENTITY_URL)

    assert _counts() == {
        ("rest", "GET", "entity/{other}/{id}", "401"): 1,
        ("rest_retry", "GET", ENTITY_FAMILY, "200"): 1,
        ("rest", "GET", ENTITY_FAMILY, "500"): 1,
    }


# Bullhorn's own answers to made-up names (live, read-only GETs, 2026-12-08). The rule does
# not read them; they are here so the requests fail the way they really do.
UNKNOWN_QUERY = (404, {"errorMessage": "Unknown entity 'Zzz1'.", "errorMessageKey": "errors.unknownEntity", "errorCode": 404})
BAD_COMMAND = (400, {"errorMessage": "Unknown or badly structured command: /query/jane_doe.", "errorMessageKey": "errors.badCommand"})


@respx.mock
@pytest.mark.parametrize(
    "path, answer, family, status",
    [
        ("/query/Zzz1", UNKNOWN_QUERY, "query/{other}", "404"),
        ("/query/jane_doe", BAD_COMMAND, "query/{other}", "400"),
        ("/entity/Candidate/jane_doe/notes", BAD_COMMAND, "entity/Candidate/{other}/{other}", "400"),
        ("/search/SecretCo", (500, {"errorMessage": "Server error"}), "search/{other}", "500"),
    ],
)
def test_made_up_name_in_a_failed_request_is_not_stored(rest_client, mock_session, path, answer, family, status):
    respx.get(f"{mock_session.rest_url}{path}").mock(return_value=httpx.Response(answer[0], json=answer[1]))

    with pytest.raises(BullhornAPIError):
        rest_client._request("GET", path)

    assert _counts() == {("rest", "GET", family, status): 1}


@respx.mock
def test_non_2xx_recorded_with_its_status(rest_client, mock_session):
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(return_value=httpx.Response(500, text="boom"))

    with pytest.raises(BullhornAPIError):
        rest_client._request("GET", ENTITY_URL)

    assert _counts() == {("rest", "GET", ENTITY_FAMILY, "500"): 1}


@respx.mock
def test_401_then_200_records_rest_401_and_retry_200(rest_client, mock_session):
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(
        side_effect=[httpx.Response(401, json={}), httpx.Response(200, json={"data": {"id": 51437}})]
    )

    assert rest_client._request("GET", ENTITY_URL) == {"data": {"id": 51437}}

    rest_client.auth._refresh_session.assert_called_once()
    assert _counts() == {
        ("rest", "GET", ENTITY_FAMILY, "401"): 1,
        ("rest_retry", "GET", ENTITY_FAMILY, "200"): 1,
    }


@respx.mock
def test_401_recorded_even_when_refresh_fails(rest_client, mock_session):
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(return_value=httpx.Response(401, json={}))
    rest_client.auth._refresh_session.side_effect = AuthenticationError("refresh down")

    with pytest.raises(AuthenticationError):
        rest_client._request("GET", ENTITY_URL)

    assert _counts() == {("rest", "GET", ENTITY_FAMILY, "401"): 1}


@respx.mock
def test_network_error_records_error_and_reraises(rest_client, mock_session):
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(side_effect=httpx.ConnectError("no route"))

    with pytest.raises(httpx.ConnectError):
        rest_client._request("GET", ENTITY_URL)

    assert _counts() == {("rest", "GET", ENTITY_FAMILY, "error"): 1}


@respx.mock
def test_retry_network_error_records_rest_retry_error(rest_client, mock_session):
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(
        side_effect=[httpx.Response(401, json={}), httpx.ReadTimeout("slow")]
    )

    with pytest.raises(httpx.ReadTimeout):
        rest_client._request("GET", ENTITY_URL)

    assert _counts() == {
        ("rest", "GET", ENTITY_FAMILY, "401"): 1,
        ("rest_retry", "GET", ENTITY_FAMILY, "error"): 1,
    }


MULTIPART_URL = "/file/Candidate/173063/raw"
MULTIPART_FAMILY = "file/Candidate/{id}/raw"
MULTIPART_FILES = {"file": ("cv.txt", b"hello", "text/plain")}


@respx.mock
def test_multipart_records_rest(rest_client, mock_session):
    respx.put(f"{mock_session.rest_url}{MULTIPART_URL}").mock(return_value=httpx.Response(200, json={"fileId": 1}))

    assert rest_client._request_multipart("PUT", MULTIPART_URL, MULTIPART_FILES) == {"fileId": 1}

    assert _counts() == {("rest", "PUT", MULTIPART_FAMILY, "200"): 1}


@respx.mock
def test_multipart_401_then_200_records_rest_and_retry(rest_client, mock_session):
    respx.put(f"{mock_session.rest_url}{MULTIPART_URL}").mock(
        side_effect=[httpx.Response(401, json={}), httpx.Response(200, json={"fileId": 1})]
    )

    assert rest_client._request_multipart("PUT", MULTIPART_URL, MULTIPART_FILES) == {"fileId": 1}

    assert _counts() == {
        ("rest", "PUT", MULTIPART_FAMILY, "401"): 1,
        ("rest_retry", "PUT", MULTIPART_FAMILY, "200"): 1,
    }


@respx.mock
def test_multipart_network_error_records_error(rest_client, mock_session):
    respx.put(f"{mock_session.rest_url}{MULTIPART_URL}").mock(side_effect=httpx.ConnectError("no route"))

    with pytest.raises(httpx.ConnectError):
        rest_client._request_multipart("PUT", MULTIPART_URL, MULTIPART_FILES)

    assert _counts() == {("rest", "PUT", MULTIPART_FAMILY, "error"): 1}


@respx.mock
def test_multipart_retry_network_error_records_rest_retry_error(rest_client, mock_session):
    respx.put(f"{mock_session.rest_url}{MULTIPART_URL}").mock(
        side_effect=[httpx.Response(401, json={}), httpx.ReadTimeout("slow")]
    )

    with pytest.raises(httpx.ReadTimeout):
        rest_client._request_multipart("PUT", MULTIPART_URL, MULTIPART_FILES)

    assert _counts() == {
        ("rest", "PUT", MULTIPART_FAMILY, "401"): 1,
        ("rest_retry", "PUT", MULTIPART_FAMILY, "error"): 1,
    }


# --- auth ---

AUTH_CODE = "AUTHCODE-Zq81"
ACCESS_TOKEN = "ACCESSTOKEN-Zq82"
REFRESH_TOKEN = "REFRESHTOKEN-Zq83"
REST_TOKEN = "RESTTOKEN-Zq84"
APAC = "https://auth-apac.bullhornstaffing.com"


def _mock_token_and_login(config, token_status=200):
    respx.post(f"{config.auth_url}/oauth/token").mock(
        return_value=httpx.Response(
            token_status,
            json={"access_token": ACCESS_TOKEN, "refresh_token": REFRESH_TOKEN, "expires_in": 600},
        )
    )
    respx.get(f"{config.login_url}/rest-services/login").mock(
        return_value=httpx.Response(
            200, json={"BhRestToken": REST_TOKEN, "restUrl": "https://rest99.bullhornstaffing.com/rest-services/abc/"}
        )
    )


@respx.mock
def test_auth_full_flow_records_each_request(sample_config):
    respx.get(f"{sample_config.auth_url}/oauth/authorize").mock(
        return_value=httpx.Response(302, headers={"location": f"https://callback.example.com?code={AUTH_CODE}"})
    )
    _mock_token_and_login(sample_config)

    assert BullhornAuth(sample_config).session.bh_rest_token == REST_TOKEN

    assert _counts() == {
        ("auth", "GET", "oauth/authorize", "302"): 1,
        ("auth", "POST", "oauth/token", "200"): 1,
        ("auth", "GET", "login", "200"): 1,
    }


def _mock_regional_flow(config):
    respx.get(f"{config.auth_url}/oauth/authorize").mock(
        return_value=httpx.Response(307, headers={"location": f"{APAC}/oauth/authorize?client_id=x&username=u&password=p"})
    )
    # The code redirect points back at the regional host, so the token exchange goes there too.
    respx.get(f"{APAC}/oauth/authorize").mock(
        return_value=httpx.Response(302, headers={"location": f"{APAC}/callback?code={AUTH_CODE}"})
    )
    respx.post(f"{APAC}/oauth/token").mock(
        return_value=httpx.Response(
            200, json={"access_token": ACCESS_TOKEN, "refresh_token": REFRESH_TOKEN, "expires_in": 600}
        )
    )
    respx.get(f"{config.login_url}/rest-services/login").mock(
        return_value=httpx.Response(
            200, json={"BhRestToken": REST_TOKEN, "restUrl": "https://rest99.bullhornstaffing.com/rest-services/abc/"}
        )
    )


@respx.mock
def test_auth_regional_redirect_counts_each_hop(sample_config):
    _mock_regional_flow(sample_config)

    BullhornAuth(sample_config).session

    assert _counts() == {
        ("auth", "GET", "oauth/authorize", "307"): 1,
        ("auth", "GET", "oauth/authorize", "302"): 1,
        ("auth", "POST", "oauth/token", "200"): 1,
        ("auth", "GET", "login", "200"): 1,
    }


@respx.mock
def test_refresh_records_token_and_login(sample_config):
    _mock_token_and_login(sample_config)
    auth = BullhornAuth(sample_config)
    auth._refresh_token = "old-refresh"
    auth._token_expires_at = 10**12

    auth._refresh_session()

    assert _counts() == {
        ("auth", "POST", "oauth/token", "200"): 1,
        ("auth", "GET", "login", "200"): 1,
    }


@pytest.mark.parametrize(
    "site, method, endpoint",
    [
        ("authorize", "GET", "oauth/authorize"),
        ("exchange", "POST", "oauth/token"),
        ("refresh", "POST", "oauth/token"),
        ("login", "GET", "login"),
    ],
)
@respx.mock
def test_auth_network_error_records_error(sample_config, site, method, endpoint):
    respx.get(f"{sample_config.auth_url}/oauth/authorize").mock(side_effect=httpx.ConnectError("down"))
    respx.post(f"{sample_config.auth_url}/oauth/token").mock(side_effect=httpx.ConnectError("down"))
    respx.get(f"{sample_config.login_url}/rest-services/login").mock(side_effect=httpx.ConnectError("down"))
    auth = BullhornAuth(sample_config)
    auth._access_token = ACCESS_TOKEN
    auth._refresh_token = REFRESH_TOKEN
    call = {
        "authorize": auth._get_auth_code,
        "exchange": lambda: auth._exchange_auth_code(AUTH_CODE),
        "refresh": auth._refresh_access_token,
        "login": auth._rest_login,
    }[site]

    with pytest.raises(httpx.ConnectError):
        call()

    assert _counts() == {("auth", method, endpoint, "error"): 1}


@respx.mock
def test_auth_records_no_query_string_or_credentials(sample_config):
    _mock_regional_flow(sample_config)

    BullhornAuth(sample_config).session

    rows = _rows()
    assert {r["endpoint"] for r in rows} == {"oauth/authorize", "oauth/token", "login"}
    secrets = [
        sample_config.username,
        sample_config.password,
        sample_config.client_secret,
        AUTH_CODE,
        ACCESS_TOKEN,
        REFRESH_TOKEN,
        REST_TOKEN,
        "?",
    ]
    for row in rows:
        for column, value in row.items():
            for secret in secrets:
                assert secret not in str(value), f"{secret!r} found in column {column}"

    usage_log.close()
    db = Path(os.environ["BULLHORN_USAGE_DB"])
    raw = b"".join(p.read_bytes() for p in (db, Path(f"{db}-wal")) if p.exists())
    assert b"api_calls" in raw
    assert sample_config.password.encode() not in raw
    assert sample_config.username.encode() not in raw
    assert sample_config.client_secret.encode() not in raw


@respx.mock
def test_recording_failure_does_not_break_request(rest_client, mock_session, sample_config, monkeypatch):
    def broken():
        raise sqlite3.OperationalError("disk I/O error")

    monkeypatch.setattr(usage_log, "_connection", broken)
    respx.get(f"{mock_session.rest_url}{ENTITY_URL}").mock(return_value=httpx.Response(200, json={"data": {"id": 51437}}))
    respx.get(f"{sample_config.auth_url}/oauth/authorize").mock(
        return_value=httpx.Response(302, headers={"location": f"https://callback.example.com?code={AUTH_CODE}"})
    )
    _mock_token_and_login(sample_config)

    assert rest_client._request("GET", ENTITY_URL) == {"data": {"id": 51437}}
    assert BullhornAuth(sample_config).session.bh_rest_token == REST_TOKEN


@respx.mock
def test_duplicate_retrieval_searches_attributed_to_tool(mock_session):
    base = mock_session.rest_url
    searches = []

    def search(request: httpx.Request):
        query = request.url.params["query"]
        searches.append(query)
        if query.startswith("(id:[1 TO *])"):
            return httpx.Response(200, json={"data": [{"id": 1}], "total": 5000})
        return httpx.Response(200, json={"data": [], "total": 0})

    respx.get(f"{base}/meta/Candidate").mock(
        return_value=httpx.Response(200, json={"entity": "Candidate", "fields": [{"name": "isDeleted"}]})
    )
    respx.get(url__regex=rf"{base}/search/Candidate.*").mock(side_effect=search)
    auth = Mock(spec=BullhornAuth)
    type(auth).session = PropertyMock(return_value=mock_session)
    client = BullhornClient(auth)
    dr._reset_n_cache()
    profile = CandidateProfile(first_name="Aoife", last_name="Zephyr", emails=["aoife.z@example.test"])

    reset = call_context.current_tool.set("find_duplicate_candidates")
    try:
        with patch(TOKEN, return_value=SimpleNamespace(claims={"sub": "s1", "email": "Admin@Example.com"})):
            dr.retrieve_pool(client, profile, default_match_config())
    finally:
        call_context.current_tool.reset(reset)
        dr._reset_n_cache()

    # Precondition: several searches ran, so several pool tasks ran in worker threads.
    assert len(searches) > 1
    rows = _rows()
    assert sum(r["count"] for r in rows if r["endpoint"] == "search/Candidate") == len(searches)
    assert {r["kind"] for r in rows} == {"rest"}
    assert {r["tool"] for r in rows} == {"find_duplicate_candidates"}
    assert {r["user"] for r in rows} == {"admin@example.com"}
