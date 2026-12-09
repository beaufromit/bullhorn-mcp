"""Shared test fixtures."""

import asyncio
import socket
import sqlite3
import threading
import time
from contextlib import closing, contextmanager
from unittest.mock import patch

import pytest
from bullhorn_mcp.config import BullhornConfig
from bullhorn_mcp.auth import BullhornAuth, BullhornSession
from bullhorn_mcp.client import BullhornClient


# API usage log (CR51) helpers shared by test_usage_log, test_call_context and test_server_cr51.
# call_context reads the token through its own get_access_token, so patch that use site.
USAGE_TOKEN = "bullhorn_mcp.call_context.get_access_token"


def usage_rows():
    """Every stored usage row as a dict, read through a separate connection that is closed again."""
    from bullhorn_mcp import usage_log

    with closing(sqlite3.connect(str(usage_log.db_path()))) as conn:
        conn.row_factory = sqlite3.Row
        return [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM api_calls ORDER BY hour_utc, user, tool, kind, method, endpoint, status"
            )
        ]


@pytest.fixture(autouse=True)
def isolated_usage_db(tmp_path, monkeypatch):
    """Point the API usage log (CR51) at a per-test file.

    Every Bullhorn request records a row, so without this any test that sends
    one (over respx) would write to the real database in the home directory.
    The default path is redirected too, in case a test clears the env var.

    Recording is off by default (only the server's `main()` switches it on), so
    it is switched on here for every test and the module state (the flag, held
    counts, the cached connection) is reset before and after. A test of the
    default calls `usage_log._reset()` first.
    """
    from bullhorn_mcp import usage_log

    usage_log._reset()
    monkeypatch.setenv("BULLHORN_USAGE_DB", str(tmp_path / "api-usage.sqlite3"))
    monkeypatch.setattr(usage_log, "_default_db_path", lambda: tmp_path / "default-api-usage.sqlite3")
    usage_log.enable()
    yield
    usage_log._reset()


@pytest.fixture(autouse=True)
def isolated_amplify_db(tmp_path, monkeypatch):
    """Point the Amplify activity log (CR52) at a per-test file.

    Separate from the usage fixture above: the two logs share nothing. Tools
    record events when called, so without this a test that calls one would
    write to the real database in the home directory. The default path is
    redirected too, in case a test clears the env var. Recording is switched on
    for every test (only `main()` does so in the server) and the module state is
    reset before and after.
    """
    from bullhorn_mcp import amplify_log

    amplify_log._reset()
    monkeypatch.setenv("BULLHORN_AMPLIFY_DB", str(tmp_path / "amplify-activity.sqlite3"))
    monkeypatch.setattr(amplify_log, "_default_db_path", lambda: tmp_path / "default-amplify-activity.sqlite3")
    amplify_log.enable()
    yield
    amplify_log._reset()


def amplify_rows():
    """Every stored Amplify event as a dict, read through a separate connection that is closed again."""
    from bullhorn_mcp import amplify_log

    path = amplify_log.db_path()
    if not path.exists():
        return []
    with closing(sqlite3.connect(str(path))) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute("SELECT * FROM events ORDER BY rowid")]


# Localhost HTTP with bearer tokens, shared by test_server_cr51 and test_server_cr52.
@contextmanager
def served_over_http(app_server, tokens):
    """Serve a FastMCP server on localhost with bearer-token auth; yields a call(token, tool, args).

    The listening socket is bound to port 0 here and handed to uvicorn still open,
    so no other process can take the port between choosing it and using it.
    """
    import fastmcp
    import uvicorn
    from fastmcp.client.transports import StreamableHttpTransport
    from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

    verifier = StaticTokenVerifier(
        tokens={t: {"client_id": "c", "scopes": [], "email": email, "sub": t} for t, email in tokens.items()}
    )
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    with patch.object(app_server, "auth", verifier):
        srv = uvicorn.Server(uvicorn.Config(app_server.http_app(), log_level="error", ws="none"))
        thread = threading.Thread(target=srv.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.time() + 15
            while not srv.started:
                assert thread.is_alive() and time.time() < deadline, "HTTP server did not start"
                time.sleep(0.05)

            def call(token, tool, args=None):
                async def run():
                    transport = StreamableHttpTransport(f"http://127.0.0.1:{port}/mcp", auth=token)
                    async with fastmcp.Client(transport, timeout=20) as c:
                        return await asyncio.wait_for(
                            c.call_tool(tool, args or {}, raise_on_error=False), timeout=20
                        )

                return asyncio.run(run())

            yield call
        finally:
            srv.should_exit = True
            thread.join(timeout=10)
            sock.close()


@pytest.fixture
def sample_config():
    """Create a sample configuration for testing."""
    return BullhornConfig(
        client_id="test_client_id",
        client_secret="test_client_secret",
        username="test_user",
        password="test_password",
        auth_url="https://auth.bullhornstaffing.com",
        login_url="https://rest.bullhornstaffing.com",
    )


@pytest.fixture
def mock_session():
    """Create a mock Bullhorn session."""
    import time
    return BullhornSession(
        bh_rest_token="test_token_123",
        rest_url="https://rest99.bullhornstaffing.com/rest-services/abc123",  # No trailing slash
        expires_at=time.time() + 600,
    )


@pytest.fixture
def sample_job():
    """Sample job order data."""
    return {
        "id": 12345,
        "title": "Software Engineer",
        "status": "Open",
        "employmentType": "Direct Hire",
        "dateAdded": 1704067200000,
        "salary": 150000,
        "isOpen": True,
        "numOpenings": 2,
        "description": "We are looking for a skilled software engineer...",
    }


@pytest.fixture
def sample_candidate():
    """Sample candidate data."""
    return {
        "id": 67890,
        "firstName": "John",
        "lastName": "Smith",
        "email": "john.smith@example.com",
        "phone": "555-1234",
        "status": "Active",
        "dateAdded": 1704067200000,
        "occupation": "Software Developer",
    }


@pytest.fixture
def sample_note_records():
    """Sample Note records as returned by /entity/Note/<ids>."""
    return [
        {
            "id": 1001,
            "action": "General Note",
            "comments": "Candidate is a strong fit.",
            "dateAdded": 1700000000000,
            "isDeleted": False,
            "commentingPerson": {"id": 10, "firstName": "Alice", "lastName": "Recruiter"},
            "personReference": {"id": 169020, "firstName": "John", "lastName": "Doe"},
            "jobOrder": None,
            "clientCorporation": None,
        },
        {
            "id": 1002,
            "action": "Phone Call",
            "comments": "Left voicemail. [cc:abcd1234-0000-0000-0000-000000000001,+61400000000,+61400000001,inbound]",
            "dateAdded": 1699000000000,
            "isDeleted": False,
            "commentingPerson": {"id": 10, "firstName": "Alice", "lastName": "Recruiter"},
            "personReference": {"id": 169020, "firstName": "John", "lastName": "Doe"},
            "jobOrder": None,
            "clientCorporation": None,
        },
        {
            "id": 1003,
            "action": "General Note",
            "comments": "Old deleted note.",
            "dateAdded": 1698000000000,
            "isDeleted": True,
            "commentingPerson": None,
            "personReference": {"id": 169020, "firstName": "John", "lastName": "Doe"},
            "jobOrder": None,
            "clientCorporation": None,
        },
    ]


@pytest.fixture
def sample_cc_telemetry_comment():
    """A comments string with an embedded click-to-call tag."""
    return "Left voicemail. [cc:abcd1234-0000-0000-0000-000000000001,+61400000000,+61400000001,inbound]"


@pytest.fixture
def sample_parsed_resume():
    """Mirrors the live /resume/parseToCandidate shape, verified 2026-09-29.

    skillList is a list of strings, primarySkills is [{name, id}], and
    rawParsedOutput is omitted. All data is synthetic.
    """
    return {
        "confidenceScore": 0.87,
        "candidate": {
            "firstName": "Jane",
            "lastName": "Doe",
            "email": "jane.doe@example.com",
            "phone": "555-0001",
            "occupation": "Financial Accountant",
            "companyName": "",
            "description": "<html><body><p>Jane Doe</p><p>Financial Accountant with 8 years in group reporting.</p></body></html>",
            "address": {"city": "Dublin", "state": "", "zip": ""},
        },
        "candidateEducation": [
            {"school": "University College Dublin", "major": "Accounting", "graduationDate": 1214870400000},
            {"certification": "ACCA"},
        ],
        "candidateWorkHistory": [
            {   # parser merged the employer into the title and left companyName out
                "title": "Financial Accountant Sample Gadgets Ireland",
                "startDate": 1514764800000,
                "endDate": 1717200000000,
                "comments": "Month-end close and group reporting.",
            },
            {
                "companyName": "Beta Systems",
                "title": "Assistant Accountant",
                "startDate": 1388534400000,
                "endDate": 1514764800000,
                "comments": "Accounts payable and reconciliations.",
            },
        ],
        "skillList": ["EXCEL", "ANNUAL BUDGET", "IFRS"],
        "primarySkills": [{"name": "IFRS", "id": 1000125}, {"name": "Python", "id": 1000200}],
    }
