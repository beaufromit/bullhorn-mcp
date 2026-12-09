"""Sprint 47 (CR51): call-context middleware (T47.4), usage report and the get_api_usage tool (T47.5),
and the end-to-end flow from a tool call to a usage row (T47.6)."""

import asyncio
import json
import socket
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, PropertyMock, patch

import fastmcp
import httpx
import pytest
import respx
from fastmcp.exceptions import ToolError

from bullhorn_mcp import call_context, server, usage_log
from bullhorn_mcp.auth import BullhornAuth
from bullhorn_mcp.client import BullhornClient

from tests.conftest import USAGE_TOKEN as TOKEN, usage_rows as _rows

REST = "https://rest99.bullhornstaffing.com/rest-services/abc123"
ADMIN = "Admin@Example.com"


# ----- helpers -------------------------------------------------------------------------------


def _token(email=ADMIN):
    """A patched access token, patched at the use site (call_context)."""
    return patch(TOKEN, return_value=SimpleNamespace(claims={"sub": "s1", "email": email}))


def _no_token():
    return patch(TOKEN, return_value=None)


def _facts(rows=None):
    """Stored rows as (user, tool, kind, method, endpoint, status, count), without the hour."""
    keys = ("user", "tool", "kind", "method", "endpoint", "status", "count")
    return [tuple(r[k] for k in keys) for r in (_rows() if rows is None else rows)]


@contextmanager
def _served_over_http(app_server, tokens):
    """Serve a FastMCP server on localhost with bearer-token auth; yields a call(token, tool, args).

    The listening socket is bound to port 0 here and handed to uvicorn still open,
    so no other process can take the port between choosing it and using it.
    """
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


def _seed(hour_utc, user="u@x.com", tool="get_job", kind="rest", method="GET",
          endpoint="entity/JobOrder/{id}", status="200", count=1):
    """Insert one counter row directly, with a known UTC hour."""
    with usage_log._lock:
        conn = usage_log._connection()
        with conn:
            conn.execute(
                "INSERT INTO api_calls (hour_utc, user, tool, kind, method, endpoint, status, count) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (hour_utc, user, tool, kind, method, endpoint, status, count),
            )


def _report(start, end, group_by, tz="UTC"):
    return usage_log.report(date.fromisoformat(start), date.fromisoformat(end), group_by, tz)


def _probe(*tools, **kwargs):
    """A small server carrying the real middleware class and the given tool functions."""
    m = fastmcp.FastMCP("probe", **kwargs)
    m.add_middleware(server._CallContextMiddleware())
    for fn in tools:
        m.tool()(fn)
    return m


def _call(m, name, args=None):
    async def run():
        async with fastmcp.Client(m) as c:
            return await c.call_tool(name, args or {})

    return asyncio.run(run())


# ----- T47.4: middleware ---------------------------------------------------------------------


class TestCallContextMiddleware:
    def test_middleware_sets_tool_name_during_call(self):
        def which_tool() -> str:
            return call_context.current_tool.get()

        assert _call(_probe(which_tool), "which_tool").data == "which_tool"

    def test_middleware_resets_after_call(self):
        def first() -> str:
            return call_context.current_tool.get()

        def second() -> str:
            return call_context.current_tool.get()

        m = _probe(first, second)

        async def run():
            async with fastmcp.Client(m) as c:
                a = (await c.call_tool("first", {})).data
                after_a = call_context.current_tool.get()
                b = (await c.call_tool("second", {})).data
                return a, after_a, b, call_context.current_tool.get()

        assert asyncio.run(run()) == ("first", "(none)", "second", "(none)")

    def test_middleware_passes_result_unchanged(self):
        def add(a: int, b: int) -> dict:
            return {"sum": a + b, "echo": [a, b]}

        with_mw = _call(_probe(add), "add", {"a": 2, "b": 3})
        plain = fastmcp.FastMCP("plain")
        plain.tool()(add)
        without_mw = _call(plain, "add", {"a": 2, "b": 3})

        assert with_mw.data == {"sum": 5, "echo": [2, 3]}
        assert with_mw.content[0].text == without_mw.content[0].text
        assert with_mw.structured_content == without_mw.structured_content

    def test_middleware_reraises_tool_exception(self):
        def boom() -> str:
            raise RuntimeError("probe failure")

        async def run():
            async with fastmcp.Client(_probe(boom)) as c:
                with pytest.raises(ToolError, match="probe failure"):
                    await c.call_tool("boom", {})
                return call_context.current_tool.get()

        assert asyncio.run(run()) == "(none)"

    def test_middleware_registered_on_real_server(self):
        seen = {}
        client = Mock()

        def fake_get(**kwargs):
            seen["tool"] = call_context.current_tool.get()
            return {"id": 51437}

        client.get.side_effect = fake_get

        async def run():
            async with fastmcp.Client(server.mcp) as c:
                return await c.call_tool("get_job", {"job_id": 51437})

        with patch.object(server, "get_client", return_value=client):
            asyncio.run(run())

        assert seen == {"tool": "get_job"}
        assert any(isinstance(m, server._CallContextMiddleware) for m in server.mcp.middleware)

    @respx.mock
    def test_calls_outside_tools_record_none(self, mock_session):
        """A Bullhorn request made outside any tool call (startup enrichment reads /meta
        this way) goes through the client hook with no tool set and no token."""
        respx.get(f"{REST}/meta/JobOrder").mock(return_value=httpx.Response(200, json={"fields": []}))
        auth = Mock(spec=BullhornAuth)
        type(auth).session = PropertyMock(return_value=mock_session)

        BullhornClient(auth).get_meta("JobOrder")

        assert _facts() == [("(none)", "(none)", "rest", "GET", "meta/JobOrder", "200", 1)]

    def test_main_switches_recording_on_before_the_first_request(self):
        """main() enables recording before startup enrichment, so those requests are counted."""
        seen = {}

        async def fake_enrich(mcp, client):
            seen["enabled_at_enrichment"] = usage_log._enabled
            return None

        usage_log._reset()
        assert usage_log._enabled is False
        with patch.object(server, "enrich_tool_descriptions", fake_enrich), \
                patch.object(server, "get_client", return_value=Mock()), \
                patch.object(server, "_configure_logging"), \
                patch.object(server, "_transport_mode", "stdio"), \
                patch.object(server.mcp, "run") as run:
            server.main()

        assert seen == {"enabled_at_enrichment": True}
        run.assert_called_once_with()
        assert usage_log._conn is None

    def test_user_recorded_from_bearer_token_over_http(self):
        pool = ThreadPoolExecutor(max_workers=1)

        def probe_tool() -> str:
            usage_log.record("rest", "GET", "/entity/JobOrder/51437", 200)
            call_context.submit_with_context(
                pool, usage_log.record, "rest", "GET", "/entity/JobOrder/51437", 200
            ).result(timeout=10)
            return "ok"

        try:
            with _served_over_http(_probe(probe_tool), {"tok": ADMIN}) as call:
                result = call("tok", "probe_tool")
        finally:
            pool.shutdown(wait=True)

        assert result.data == "ok"
        assert _facts() == [("admin@example.com", "probe_tool", "rest", "GET", "entity/JobOrder/{id}", "200", 2)]


# ----- T47.5: usage_log.report ---------------------------------------------------------------


class TestReport:
    @pytest.fixture(autouse=True)
    def _table(self):
        usage_log.record("rest", "GET", "/x", 200)  # creates the table
        with usage_log._lock:
            with usage_log._connection() as conn:
                conn.execute("DELETE FROM api_calls")

    @pytest.mark.parametrize(
        "key,expected",
        [
            ("hour", [("2026-12-08 09:00", 3), ("2026-12-08 10:00", 4)]),
            ("day", [("2026-12-08", 7)]),
            ("week", [("2026-W50", 7)]),
            ("month", [("2026-12", 7)]),
            ("user", [("a@x.com", 5), ("b@x.com", 2)]),
            ("tool", [("get_job", 5), ("list_jobs", 2)]),
            ("kind", [("auth", 2), ("rest", 5)]),
            ("endpoint", [("entity/JobOrder/{id}", 5), ("login", 2)]),
            ("status", [("200", 5), ("401", 2)]),
        ],
    )
    def test_report_group_by_each_key(self, key, expected):
        _seed("2026-12-08T09:00Z", user="a@x.com", tool="get_job", kind="rest", endpoint="entity/JobOrder/{id}",
              status="200", count=3)
        _seed("2026-12-08T10:00Z", user="a@x.com", tool="get_job", kind="rest", endpoint="entity/JobOrder/{id}",
              status="200", count=2)
        _seed("2026-12-08T10:00Z", user="b@x.com", tool="list_jobs", kind="auth", method="POST",
              endpoint="login", status="401", count=2)

        out = _report("2026-12-08", "2026-12-08", [key])

        assert out["rows"] == [{key: v, "count": c} for v, c in expected]
        assert out["total"] == 7

    def test_report_dublin_day_boundary_summer_and_winter(self):
        _seed("2026-07-01T23:00Z", tool="summer_a", count=1)  # 00:00 on 2 July in Dublin (UTC+1)
        _seed("2026-07-02T23:00Z", tool="summer_b", count=2)  # 00:00 on 3 July in Dublin
        _seed("2026-12-08T23:00Z", tool="winter", count=4)  # 23:00 on 8 Dec in Dublin (UTC+0)

        dublin = _report("2026-07-01", "2026-07-03", ["day"], "Europe/Dublin")
        utc = _report("2026-07-01", "2026-07-03", ["day"], "UTC")
        winter = _report("2026-12-08", "2026-12-08", ["day"], "Europe/Dublin")

        assert dublin["rows"] == [{"day": "2026-07-02", "count": 1}, {"day": "2026-07-03", "count": 2}]
        assert utc["rows"] == [{"day": "2026-07-01", "count": 1}, {"day": "2026-07-02", "count": 2}]
        assert winter["rows"] == [{"day": "2026-12-08", "count": 4}]
        # The range filter works on local dates: 2 July in Dublin holds only the 07-01 23:00Z row.
        only_second = _report("2026-07-02", "2026-07-02", ["tool"], "Europe/Dublin")
        assert only_second["rows"] == [{"tool": "summer_a", "count": 1}]
        assert only_second["total"] == 1
        # In UTC the same 2 July holds only the 07-02 23:00Z row.
        utc_second = _report("2026-07-02", "2026-07-02", ["tool"], "UTC")
        assert utc_second["rows"] == [{"tool": "summer_b", "count": 2}]

    def test_report_hour_label_local(self):
        _seed("2026-07-01T23:00Z", count=3)

        out = _report("2026-07-02", "2026-07-02", ["hour"], "Europe/Dublin")

        assert out["rows"] == [{"hour": "2026-07-02 00:00", "count": 3}]

    def test_report_iso_week_label(self):
        _seed("2026-12-08T12:00Z", count=1)  # Tuesday of 2026-W50
        _seed("2025-12-29T12:00Z", count=2)  # Monday, ISO week 1 of 2026
        _seed("2026-01-04T12:00Z", count=4)  # Sunday, still 2026-W01
        _seed("2026-01-05T12:00Z", count=8)  # Monday, 2026-W02

        out = _report("2025-12-01", "2026-12-31", ["week"])

        assert out["rows"] == [
            {"week": "2026-W01", "count": 6},
            {"week": "2026-W02", "count": 8},
            {"week": "2026-W50", "count": 1},
        ]

    def test_report_week_sunday_and_monday_differ(self):
        _seed("2026-12-06T12:00Z", count=1)  # Sunday
        _seed("2026-12-07T12:00Z", count=2)  # Monday

        out = _report("2026-12-01", "2026-12-31", ["week"])

        assert out["rows"] == [{"week": "2026-W49", "count": 1}, {"week": "2026-W50", "count": 2}]

    def test_report_month_label(self):
        _seed("2026-11-30T12:00Z", count=1)
        _seed("2026-12-01T12:00Z", count=2)
        _seed("2026-12-31T12:00Z", count=3)

        out = _report("2026-11-01", "2026-12-31", ["month"])

        assert out["rows"] == [{"month": "2026-11", "count": 1}, {"month": "2026-12", "count": 5}]

    def test_report_multi_key_grouping(self):
        _seed("2026-12-07T10:00Z", user="b@x.com", tool="get_job", count=1)
        _seed("2026-12-07T11:00Z", user="a@x.com", tool="list_jobs", count=2)
        _seed("2026-12-08T10:00Z", user="a@x.com", tool="get_job", count=4)
        _seed("2026-12-08T11:00Z", user="a@x.com", tool="get_job", count=8)

        out = _report("2026-12-07", "2026-12-08", ["day", "user", "tool"])

        assert out["rows"] == [
            {"day": "2026-12-07", "user": "a@x.com", "tool": "list_jobs", "count": 2},
            {"day": "2026-12-07", "user": "b@x.com", "tool": "get_job", "count": 1},
            {"day": "2026-12-08", "user": "a@x.com", "tool": "get_job", "count": 12},
        ]
        assert [list(r) for r in out["rows"]] == [["day", "user", "tool", "count"]] * 3
        # Key order in each row follows group_by, not the table order.
        flipped = _report("2026-12-07", "2026-12-08", ["tool", "day"])
        assert [list(r) for r in flipped["rows"]] == [["tool", "day", "count"]] * 3

    def test_report_row_cap_truncated(self):
        with usage_log._lock:
            with usage_log._connection() as conn:
                conn.executemany(
                    "INSERT INTO api_calls VALUES (?, 'u@x.com', ?, 'rest', 'GET', 'e', '200', 2)",
                    [("2026-12-08T10:00Z", f"tool{i:04d}") for i in range(1001)],
                )

        out = _report("2026-12-08", "2026-12-08", ["tool"])

        assert len(out["rows"]) == 1000
        assert out["truncated"] is True
        assert out["total"] == 2002
        assert out["rows"][0] == {"tool": "tool0000", "count": 2}
        assert out["rows"][-1] == {"tool": "tool0999", "count": 2}

    def test_report_exactly_cap_rows_not_truncated(self):
        with usage_log._lock:
            with usage_log._connection() as conn:
                conn.executemany(
                    "INSERT INTO api_calls VALUES (?, 'u@x.com', ?, 'rest', 'GET', 'e', '200', 1)",
                    [("2026-12-08T10:00Z", f"tool{i:04d}") for i in range(1000)],
                )

        out = _report("2026-12-08", "2026-12-08", ["tool"])

        assert len(out["rows"]) == 1000
        assert "truncated" not in out
        assert out["total"] == 1000

    def test_report_tracking_started(self):
        _seed("2026-11-01T08:00Z", count=1)
        _seed("2026-12-08T08:00Z", count=1)

        out = _report("2026-12-08", "2026-12-08", ["day"])

        assert out["tracking_started"] == "2026-11-01 08:00"
        assert out["total"] == 1

    def test_report_tracking_started_is_in_the_report_zone_like_hour_labels(self):
        # 23:00 UTC on 30 June is 00:00 on 1 July in Dublin (UTC+1).
        _seed("2026-06-30T23:00Z", count=1)

        out = _report("2026-07-01", "2026-07-01", ["hour"], tz="Europe/Dublin")

        assert out["rows"] == [{"hour": "2026-07-01 00:00", "count": 1}]
        assert out["tracking_started"] == "2026-07-01 00:00"

    def test_report_many_rows_per_hour_all_counted(self):
        """The time labels are worked out once per hour; every row of that hour still counts."""
        for n in range(30):
            _seed("2026-12-08T08:00Z", user=f"u{n}@x.com", count=2)
            _seed("2026-12-09T08:00Z", user=f"u{n}@x.com", count=1)  # out of range

        out = _report("2026-12-08", "2026-12-08", ["hour"])

        assert out["rows"] == [{"hour": "2026-12-08 08:00", "count": 60}]
        assert out["total"] == 60

    def test_report_tracking_started_none_when_empty(self):
        out = _report("2026-12-08", "2026-12-08", ["day"])

        assert out["tracking_started"] is None
        assert out["rows"] == []

    def test_report_empty_range_total_zero(self):
        _seed("2026-12-01T08:00Z", count=5)

        out = _report("2026-12-08", "2026-12-09", ["day"])

        assert out == {
            "total": 0,
            "rows": [],
            "start_date": "2026-12-08",
            "end_date": "2026-12-09",
            "timezone": "UTC",
            "tracking_started": "2026-12-01 08:00",
        }

    def test_report_duplicate_group_keys_deduped(self):
        _seed("2026-12-08T08:00Z", tool="get_job", count=3)

        out = _report("2026-12-08", "2026-12-08", ["tool", "tool", "day", "tool"])

        assert out["rows"] == [{"tool": "get_job", "day": "2026-12-08", "count": 3}]

    def test_report_unknown_key_raises_value_error(self):
        with pytest.raises(ValueError, match="minute"):
            _report("2026-12-08", "2026-12-08", ["day", "minute"])


# ----- T47.5: the get_api_usage tool ---------------------------------------------------------


@pytest.fixture
def http_admin(monkeypatch):
    """HTTP transport, a signed-in caller, and that caller listed as an admin."""
    monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
    with patch.object(server, "_transport_mode", "http"), _token():
        yield


def _usage(**kwargs):
    return json.loads(server.get_api_usage(**kwargs))


class TestGetApiUsage:
    def test_default_range_last_7_days(self, http_admin):
        now = datetime(2026, 12, 8, 23, 30, tzinfo=timezone.utc)
        _seed("2026-12-08T10:00Z", count=2)
        with patch("bullhorn_mcp.server._now_utc", return_value=now):
            data = _usage()

        assert data["start_date"] == "2026-12-02"
        assert data["end_date"] == "2026-12-08"
        assert data["timezone"] == "Europe/Dublin"
        assert data["rows"] == [{"day": "2026-12-08", "count": 2}]
        assert data["total"] == 2

    def test_default_end_date_uses_zone_local_today(self, http_admin):
        # 23:30 UTC on 1 July is already 2 July in Dublin (UTC+1).
        now = datetime(2026, 7, 1, 23, 30, tzinfo=timezone.utc)
        with patch("bullhorn_mcp.server._now_utc", return_value=now):
            dublin = _usage()
            utc = _usage(timezone="UTC")

        assert (dublin["start_date"], dublin["end_date"]) == ("2026-06-26", "2026-07-02")
        assert (utc["start_date"], utc["end_date"]) == ("2026-06-25", "2026-07-01")

    def test_only_start_given_end_defaults_to_today(self, http_admin):
        now = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
        with patch("bullhorn_mcp.server._now_utc", return_value=now):
            data = _usage(start_date="2026-12-01")

        assert (data["start_date"], data["end_date"]) == ("2026-12-01", "2026-12-08")

    @pytest.mark.parametrize(
        "kwargs,named",
        [
            ({"start_date": "08/12/2026"}, "08/12/2026"),
            ({"start_date": "2026-12-8"}, "2026-12-8"),
            ({"end_date": "2026-02-30"}, "2026-02-30"),
            ({"end_date": "today"}, "today"),
            ({"start_date": "0001-01-01"}, "0001-01-01"),
            ({"start_date": "1999-12-31"}, "1999-12-31"),
            ({"end_date": "9999-12-31"}, "9999-12-31"),
            ({"end_date": "2101-01-01"}, "2101-01-01"),
            ({"start_date": "2026-12-09", "end_date": "2026-12-08"}, "2026-12-09"),
            ({"group_by": ["minute"]}, "minute"),
            ({"group_by": ["day", "bogus"]}, "bogus"),
            ({"group_by": "minute"}, "minute"),
            ({"group_by": "day, bogus"}, "bogus"),
            ({"group_by": ["day", 7]}, "7"),
            ({"timezone": "Mars/Olympus"}, "Mars/Olympus"),
            ({"timezone": ""}, "''"),
        ],
    )
    def test_invalid_date_start_after_end_group_key_timezone(self, http_admin, kwargs, named):
        data = _usage(**kwargs)

        assert data["error"] == "invalid_argument"
        assert named in data["message"]
        assert set(data) == {"error", "message"}

    def test_start_after_end_names_both(self, http_admin):
        data = _usage(start_date="2026-12-09", end_date="2026-12-08")

        assert "2026-12-09" in data["message"] and "2026-12-08" in data["message"]

    def test_bad_group_key_lists_valid_keys(self, http_admin):
        data = _usage(group_by=["minute"])

        for key in usage_log.GROUP_KEYS:
            assert key in data["message"]

    def test_admin_allowed(self, http_admin):
        _seed("2026-12-08T10:00Z", count=3)

        data = _usage(start_date="2026-12-08", end_date="2026-12-08", group_by=["tool"])

        assert data["rows"] == [{"tool": "get_job", "count": 3}]
        assert data["total"] == 3

    def test_row_keys_pass_through_format_response(self, http_admin):
        _seed("2026-12-08T10:00Z", endpoint="entity/JobOrder/{id}", count=1)

        data = _usage(start_date="2026-12-08", end_date="2026-12-08", group_by=["endpoint"])

        assert data["rows"] == [{"endpoint": "entity/JobOrder/{id}", "count": 1}]

    def test_non_admin_not_authorized(self, monkeypatch):
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
        with patch.object(server, "_transport_mode", "http"), _token("other@example.com"):
            data = _usage()

        assert data["error"] == "not_authorized"
        assert "BULLHORN_USAGE_ADMINS" in data["message"]
        assert "admin@example.com" not in data["message"]

    def test_admins_unset_refuses_http(self, monkeypatch):
        monkeypatch.delenv("BULLHORN_USAGE_ADMINS", raising=False)
        with patch.object(server, "_transport_mode", "http"), _token():
            assert _usage()["error"] == "not_authorized"

    def test_admins_empty_refuses_http(self, monkeypatch):
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", " , ,")
        with patch.object(server, "_transport_mode", "http"), _token(""):
            assert _usage()["error"] == "not_authorized"
        with patch.object(server, "_transport_mode", "http"), _token():
            assert _usage()["error"] == "not_authorized"

    def test_http_no_token_refused(self, monkeypatch):
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
        with patch.object(server, "_transport_mode", "http"), _no_token():
            assert _usage()["error"] == "not_authorized"
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "(none)")
        with patch.object(server, "_transport_mode", "http"), _no_token():
            assert _usage()["error"] == "not_authorized"

    def test_stdio_allowed(self, monkeypatch):
        monkeypatch.delenv("BULLHORN_USAGE_ADMINS", raising=False)
        with patch.object(server, "_transport_mode", "stdio"), _no_token():
            data = _usage(start_date="2026-12-08", end_date="2026-12-08")

        assert data["total"] == 0
        assert "error" not in data

    def test_unknown_transport_value_is_not_stdio(self, monkeypatch):
        monkeypatch.delenv("BULLHORN_USAGE_ADMINS", raising=False)
        with patch.object(server, "_transport_mode", "sse"), _no_token():
            assert _usage()["error"] == "not_authorized"
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
        with patch.object(server, "_transport_mode", "sse"), _token():
            assert "error" not in _usage(start_date="2026-12-08", end_date="2026-12-08")

    def test_admin_list_trimmed_case_insensitive(self, monkeypatch):
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "  Admin@Example.com , other@example.com ")
        with patch.object(server, "_transport_mode", "http"), _token("ADMIN@example.COM"):
            assert "error" not in _usage(start_date="2026-12-08", end_date="2026-12-08")
        with patch.object(server, "_transport_mode", "http"), _token("other@example.com"):
            assert "error" not in _usage(start_date="2026-12-08", end_date="2026-12-08")

    def test_not_authorized_before_validation(self, monkeypatch):
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
        with patch.object(server, "_transport_mode", "http"), _token("other@example.com"):
            data = _usage(start_date="not-a-date", group_by=["minute"], timezone="Mars/Olympus")

        assert data["error"] == "not_authorized"

    def test_group_by_string_is_one_key_or_a_comma_list(self, http_admin):
        _seed("2026-12-08T08:00Z", tool="get_job", count=3)

        one = _usage(start_date="2026-12-08", end_date="2026-12-08", group_by="tool")
        two = _usage(start_date="2026-12-08", end_date="2026-12-08", group_by="tool, day")
        blank = _usage(start_date="2026-12-08", end_date="2026-12-08", group_by=" ")

        assert one["rows"] == [{"tool": "get_job", "count": 3}]
        assert two["rows"] == [{"tool": "get_job", "day": "2026-12-08", "count": 3}]
        assert blank["rows"] == [{"day": "2026-12-08", "count": 3}]

    def test_group_by_string_over_mcp_gets_the_envelope_not_a_schema_error(self, monkeypatch):
        """Through the MCP layer: a string group_by reaches the tool, so a refused caller
        gets not_authorized and an admin gets invalid_argument (or the report)."""
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")

        def over_mcp(args):
            async def run():
                async with fastmcp.Client(server.mcp) as c:
                    return await c.call_tool("get_api_usage", args)

            return json.loads(asyncio.run(run()).content[0].text)

        with patch.object(server, "_transport_mode", "http"):
            with _token("other@example.com"):
                assert over_mcp({"group_by": "bogus"})["error"] == "not_authorized"
            with _token():
                assert over_mcp({"group_by": "bogus"})["error"] == "invalid_argument"
                assert "error" not in over_mcp({"group_by": "day"})

    def test_report_failure_returns_error_envelope(self, http_admin):
        with patch.object(usage_log, "report", side_effect=sqlite3.OperationalError("disk I/O error")):
            raw = server.get_api_usage()

        data = json.loads(raw)
        assert data["error"] == "usage_log_unavailable"
        assert "disk I/O error" not in raw

    def test_get_api_usage_makes_no_bullhorn_call(self, http_admin):
        boom = Mock(side_effect=AssertionError("get_client must not be called"))
        with respx.mock(assert_all_called=False) as router, patch.object(server, "get_client", boom):
            data = _usage(start_date="2026-12-08", end_date="2026-12-08")
            assert router.calls.call_count == 0

        assert data["total"] == 0
        boom.assert_not_called()

    def test_get_api_usage_registered_with_schema(self):
        tools = {t.name: t for t in asyncio.run(server.mcp.list_tools())}
        tool = tools["get_api_usage"]
        props = tool.parameters["properties"]

        assert list(props) == ["start_date", "end_date", "group_by", "timezone"]
        assert {"array", "string"} <= {t.get("type") for t in props["group_by"]["anyOf"]}
        assert not tool.parameters.get("required")
        descriptions = [props[k].get("description", "") for k in props]
        assert all(d.strip() for d in descriptions)
        assert len(tool.description) + sum(len(d) for d in descriptions) < 900
        assert "Admin only" in tool.description
        assert "tracking_started" in tool.description
        from bullhorn_mcp.descriptions import TOOL_ENTITY_MAP

        assert "get_api_usage" not in TOOL_ENTITY_MAP


# ----- T47.6: end to end ---------------------------------------------------------------------


@pytest.fixture
def real_client(mock_session):
    auth = Mock(spec=BullhornAuth)
    type(auth).session = PropertyMock(return_value=mock_session)
    c = BullhornClient(auth)
    with patch.object(server, "get_client", return_value=c):
        yield c


class TestEndToEnd:
    def test_e2e_get_job_then_usage_report(self, real_client):
        """Needs the usage_log.record hook in BullhornClient._request (Sprint 47, client.py)."""
        async def run():
            async with fastmcp.Client(server.mcp) as c:
                job = await c.call_tool("get_job", {"job_id": 51437})
                usage = await c.call_tool("get_api_usage", {"group_by": ["tool", "endpoint"]})
                return job, usage

        with patch.object(server, "_transport_mode", "stdio"), respx.mock(assert_all_called=True) as router:
            route = router.get(f"{REST}/entity/JobOrder/51437").mock(
                return_value=httpx.Response(200, json={"data": {"id": 51437, "title": "Controller"}})
            )
            job, usage = asyncio.run(run())

        assert route.call_count == 1
        assert json.loads(job.content[0].text)["id"] == 51437
        report = json.loads(usage.content[0].text)
        assert report["rows"] == [{"tool": "get_job", "endpoint": "entity/JobOrder/{id}", "count": 1}]
        assert report["total"] == 1
        assert report["tracking_started"] is not None

    def test_e2e_over_http_admin_reads_the_report_and_non_admin_is_refused(self, real_client, monkeypatch):
        """The real server over real HTTP with real bearer tokens: the admin's tool call is
        counted under their email and they can read it; a signed-in non-admin is refused."""
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
        with patch.object(server, "_transport_mode", "http"), respx.mock(assert_all_called=True) as router:
            router.route(host="127.0.0.1").pass_through()
            route = router.get(f"{REST}/entity/JobOrder/51437").mock(
                return_value=httpx.Response(200, json={"data": {"id": 51437, "title": "Controller"}})
            )
            with _served_over_http(server.mcp, {"admin-tok": ADMIN, "other-tok": "other@example.com"}) as call:
                job = call("admin-tok", "get_job", {"job_id": 51437})
                usage = call("admin-tok", "get_api_usage", {"group_by": ["user", "tool", "endpoint"]})
                refused = call("other-tok", "get_api_usage", {"group_by": ["user"]})

        assert route.call_count == 1
        assert json.loads(job.content[0].text)["id"] == 51437
        report = json.loads(usage.content[0].text)
        assert report["rows"] == [
            {"user": "admin@example.com", "tool": "get_job", "endpoint": "entity/JobOrder/{id}", "count": 1}
        ]
        assert json.loads(refused.content[0].text)["error"] == "not_authorized"

    def test_e2e_caller_text_in_a_tool_argument_is_not_stored(self, real_client, tmp_path, monkeypatch):
        """Tool arguments reach the request path: the entity of search_entities and
        query_entities, and the filter ID of search_notes (an untyped dict). Neither free text
        nor a made-up name reaches the table, whether Bullhorn answers 400 or 500 or no response
        arrives. The 400 body is a stand-in: the rule never reads it. Each failure mode writes to
        its own database, so each round's rows are checked on their own."""
        calls = [
            ("search_entities", {"entity": "Candidate/jane.doe@example.com/Secret Co", "query": "id:1"}),
            ("query_entities", {"entity": "Zzz Not An Entity 12345", "where": "id=1"}),
            ("search_entities", {"entity": "SecretCo", "query": "id:1"}),
            ("query_entities", {"entity": "jane_doe", "where": "id=1"}),
            ("search_notes", {"query": "visa", "entity_filter": {"type": "Candidate", "id": "jane_doe"}}),
            ("search_notes", {"query": "visa", "entity_filter": {"type": "Candidate", "id": "JaneDoe"}}),
        ]

        async def run():
            async with fastmcp.Client(server.mcp) as c:
                # A real request first, so the real names are accepted as on a running server.
                await c.call_tool("get_job", {"job_id": 51437})
                for tool, args in calls:
                    await c.call_tool(tool, args, raise_on_error=False)

        def bad_command(request):
            return httpx.Response(400, json={
                "errorMessage": f"Unknown or badly structured command: {request.url.path}.",
                "errorMessageKey": "errors.badCommand",
            })

        rounds = (
            (bad_command, "400"),
            (httpx.Response(500, json={"errorMessage": "Server error"}), "500"),
            (httpx.ConnectError("down"), "error"),
        )
        for i, (answer, failed_status) in enumerate(rounds):
            usage_log._reset()
            monkeypatch.setenv("BULLHORN_USAGE_DB", str(tmp_path / f"round-{i}.sqlite3"))
            usage_log.enable()
            with respx.mock(assert_all_called=False) as router:
                router.get(f"{REST}/entity/JobOrder/51437").mock(
                    return_value=httpx.Response(200, json={"data": {"id": 51437, "title": "Controller"}})
                )
                failing = router.route(host="rest99.bullhornstaffing.com").mock(side_effect=answer)
                asyncio.run(run())
                assert failing.call_count >= len(calls)
                paths = [call.request.url.path for call in failing.calls]

            # Precondition: the made-up text really was in the request paths.
            assert any("jane_doe" in p for p in paths) and any("SecretCo" in p for p in paths)
            assert any(p.endswith("/entity/Candidate/JaneDoe/notes") for p in paths)

            rows = _rows()
            assert {r["status"] for r in rows} == {"200", failed_status}, rows
            endpoints = {r["endpoint"] for r in rows}
            assert "entity/JobOrder/{id}" in endpoints
            stored = " ".join(endpoints)
            for text in ("jane", "Jane", "Secret", "Zzz", "example"):
                assert text not in stored, (text, endpoints)
            names = {seg for e in endpoints for seg in e.split("/")[1:]} - {"{id}", "{other}"}
            assert names == {"JobOrder"}, endpoints
