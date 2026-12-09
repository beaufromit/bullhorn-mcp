"""Sprint 48 (CR52): Amplify event hooks (T48.2) and the get_amplify_estimate tool (T48.4)."""

import asyncio
import json
import sqlite3
import threading
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

import fastmcp
import httpx
import pytest

from bullhorn_mcp import amplify_estimate, amplify_log, server
from bullhorn_mcp.auth import AuthenticationError
from bullhorn_mcp.client import BullhornAPIError
from bullhorn_mcp.metadata import BullhornMetadata

from tests.conftest import USAGE_TOKEN as TOKEN, amplify_rows, served_over_http

ADMIN = "Admin@Example.com"
NOW = datetime(2026, 12, 8, 23, 30, tzinfo=timezone.utc)


# ----- helpers -------------------------------------------------------------------------------


def _token(email=ADMIN):
    return patch(TOKEN, return_value=SimpleNamespace(claims={"sub": "s1", "email": email}))


def _facts():
    """Stored events as (user, tool, kind, ok, fields, job_id), without the timestamp."""
    keys = ("user", "tool", "kind", "ok", "fields", "job_id")
    return [tuple(r[k] for k in keys) for r in amplify_rows()]


def _call(tool, args=None, raise_on_error=True):
    """Call a tool through the in-memory MCP client (so the middleware runs), then wait for the flush."""

    async def run():
        async with fastmcp.Client(server.mcp) as c:
            return await c.call_tool(tool, args or {}, raise_on_error=raise_on_error)

    try:
        return asyncio.run(run())
    finally:
        amplify_log.flush(wait=True)


@pytest.fixture
def client():
    c = Mock()
    c.get.return_value = {"id": 1, "title": "Job"}
    with patch.object(server, "get_client", return_value=c):
        yield c


@pytest.fixture
def meta():
    m = Mock(spec=BullhornMetadata)
    m.resolve_fields.side_effect = lambda entity, fields: dict(fields)
    m.get_fields.return_value = []
    with patch.object(server, "get_metadata", return_value=m):
        yield m


@pytest.fixture
def shortlist(client, meta):
    client.query.return_value = []
    client.create.side_effect = lambda entity, payload: {"changedEntityId": 900, "changeType": "INSERT", "data": {}}
    with patch.object(server, "resolve_caller", return_value={"id": 42}):
        yield client


# ----- T48.2: Chat events from the middleware --------------------------------------------------


class TestCallEvents:
    def test_call_event_ok(self, client):
        _call("get_job", {"job_id": 1})

        assert _facts() == [("(none)", "get_job", "call", 1, 0, None)]

    def test_call_event_error_string(self, client):
        client.get.side_effect = BullhornAPIError("boom")

        result = _call("get_job", {"job_id": 1})

        assert result.content[0].text.startswith("ERROR:")
        assert _facts() == [("(none)", "get_job", "call", 0, 0, None)]

    def test_call_event_error_envelope(self, client):
        _call("shortlist_candidate", {"job_id": -1, "candidate_id": 2})

        assert _facts() == [("(none)", "shortlist_candidate", "call", 0, 0, None)]

    def test_call_event_on_exception_reraised(self, client):
        client.get.side_effect = RuntimeError("kaboom unique text")

        with pytest.raises(Exception, match="kaboom unique text") as info:
            _call("get_job", {"job_id": 1})

        assert type(info.value).__name__ == "ToolError"
        assert _facts() == [("(none)", "get_job", "call", 0, 0, None)]

    def test_unknown_tool_name_not_recorded(self, client):
        with pytest.raises(Exception, match="nope_not_a_tool"):
            _call("nope_not_a_tool")

        assert amplify_rows() == []

    def test_usage_tools_not_recorded(self, client):
        with patch.object(server, "_transport_mode", "stdio"), \
                patch.object(server.amplify_estimate, "estimate", return_value={"rows": []}):
            _call("get_amplify_estimate")
            _call("get_api_usage")

        assert amplify_rows() == []

    def test_call_event_user_from_token(self, client):
        with _token("Jane.Doe@Example.COM"):
            _call("get_job", {"job_id": 1})

        assert _facts() == [("jane.doe@example.com", "get_job", "call", 1, 0, None)]

    def test_recording_failure_does_not_change_result(self, client):
        with patch.object(amplify_log, "record_call", side_effect=RuntimeError("log broke")):
            result = _call("get_job", {"job_id": 1})

        assert json.loads(result.content[0].text)["id"] == 1
        assert amplify_rows() == []

    def test_recording_failure_does_not_mask_tool_exception(self, client):
        client.get.side_effect = RuntimeError("original failure")
        with patch.object(amplify_log, "record_call", side_effect=RuntimeError("log broke")):
            with pytest.raises(Exception, match="original failure"):
                _call("get_job", {"job_id": 1})

    def test_middleware_never_writes_sqlite_on_the_event_loop(self, client):
        """The Chat event is written by an executor thread, never by the loop's own thread."""
        loop_thread = threading.get_ident()
        writers = []
        real_write = amplify_log._write_held

        def spy():
            writers.append(threading.get_ident())
            return real_write()

        async def run():
            async with fastmcp.Client(server.mcp) as c:
                return await c.call_tool("get_job", {"job_id": 1})

        with patch.object(amplify_log, "_write_held", spy):
            asyncio.run(run())  # waits for the default executor before returning

        assert writers and loop_thread not in writers
        assert _facts() == [("(none)", "get_job", "call", 1, 0, None)]

    def test_main_switches_recording_on(self):
        """main() enables the Amplify log; the autouse fixture's enable() is undone first."""
        async def fake_enrich(mcp, client):
            return server._metadata

        amplify_log._reset()
        assert amplify_log._enabled is False
        with patch.object(server, "enrich_tool_descriptions", fake_enrich), \
                patch.object(server, "get_client", return_value=Mock()), \
                patch.object(server, "_configure_logging"), \
                patch.object(server, "_transport_mode", "stdio"), \
                patch.object(server.mcp, "run") as run:
            server.main()

        assert amplify_log._enabled is True
        run.assert_called_once_with()
        assert amplify_log._conn is None

    def test_empty_content_counts_as_ok(self):
        assert server._tool_result_failed(SimpleNamespace(content=[])) is False
        assert server._tool_result_failed(SimpleNamespace(content=[SimpleNamespace(type="image")])) is False
        assert server._tool_result_failed(SimpleNamespace(content=None)) is False


class TestCallEventsOverHttp:
    def test_chat_user_from_bearer_token_over_http(self, client):
        """Real localhost HTTP with a bearer token: the middleware reads the token's email after
        the tool has returned, so the Chat event carries the signed-in user, not (none)."""
        with served_over_http(server.mcp, {"tok": "Consultant@Example.com"}) as call:
            result = call("tok", "get_job", {"job_id": 1})
        amplify_log.flush(wait=True)

        assert json.loads(result.content[0].text)["id"] == 1
        assert _facts() == [("consultant@example.com", "get_job", "call", 1, 0, None)]


# ----- T48.2: Enrich Standard events ---------------------------------------------------------


class TestEnrichEvents:
    def test_update_record_records_sent_field_count_including_name(self, client, meta):
        client.update.return_value = {"changedEntityId": 10, "changeType": "UPDATE", "data": {}}

        server.update_record("Candidate", 10, {"firstName": "New", "lastName": "Name"})

        sent = client.update.call_args.args[2]
        assert sent["name"] == "New Name"
        assert _facts() == [("(none)", "update_record", "fields", 1, 3, None)]

    def test_update_record_reassignment_error_records_nothing(self, client, meta):
        result = server.update_record("ClientContact", 1, {"clientCorporation": {"id": 2}})

        assert json.loads(result)["error"] == "company_reassignment_not_supported"
        client.update.assert_not_called()
        assert amplify_rows() == []

    def test_update_job_records_fields(self, client, meta):
        client.update.return_value = {"changedEntityId": 5, "changeType": "UPDATE", "data": {}}

        with _token():
            server.update_job(5, {"title": "T", "publish on website": 0})

        assert _facts() == [("admin@example.com", "update_job", "fields", 1, 2, None)]

    def test_update_job_invalid_start_date_records_nothing(self, client, meta):
        result = server.update_job(5, {"startDate": "not a date"})

        assert json.loads(result)["error"] == "invalid_start_date"
        client.update.assert_not_called()
        assert amplify_rows() == []

    @pytest.mark.parametrize("call", [
        lambda: server.update_job(5, {"title": "T"}),
        lambda: server.update_record("ClientContact", 1, {"occupation": "CTO"}),
    ])
    def test_update_bullhorn_error_records_nothing(self, client, meta, call):
        client.update.side_effect = BullhornAPIError("rejected")

        assert call().startswith("ERROR:")
        assert amplify_rows() == []

    def test_update_whose_read_back_fails_records_nothing(self, meta, mock_session):
        """Bullhorn took the write but the GET after it failed: the tool reports an error and,
        as P3 says for any exception, nothing is counted (the fields are not in Enrich Standard)."""
        from unittest.mock import PropertyMock

        import respx

        from bullhorn_mcp.auth import BullhornAuth
        from bullhorn_mcp.client import BullhornClient

        auth = Mock(spec=BullhornAuth)
        type(auth).session = PropertyMock(return_value=mock_session)
        rest = mock_session.rest_url
        with respx.mock(assert_all_called=True) as api, \
                patch.object(server, "get_client", return_value=BullhornClient(auth)):
            api.post(f"{rest}/entity/JobOrder/5").mock(return_value=httpx.Response(200, json={"changedEntityId": 5}))
            api.get(f"{rest}/entity/JobOrder/5").mock(return_value=httpx.Response(500, json={"errorMessage": "x"}))
            assert server.update_job(5, {"title": "T"}).startswith("ERROR:")

        assert amplify_rows() == []


# ----- T48.2: Match events -------------------------------------------------------------------


class TestMatchEvents:
    def test_shortlist_created_records_match(self, shortlist):
        server.shortlist_candidate(job_id=10, candidate_id=20)

        assert _facts() == [("(none)", "shortlist_candidate", "match", 1, 0, 10)]

    def test_shortlist_duplicate_records_nothing(self, shortlist):
        shortlist.query.return_value = [{"id": 9999, "status": "Shortlisted"}]

        result = server.shortlist_candidate(job_id=10, candidate_id=20)

        assert json.loads(result)["duplicate"] is True
        assert amplify_rows() == []

    def test_shortlist_candidates_any_created_records_one(self, shortlist):
        shortlist.query.side_effect = [[{"id": 1, "status": "Shortlisted"}], [], []]

        server.shortlist_candidates(job_id=10, candidate_ids=[20, 21, 22])

        assert _facts() == [("(none)", "shortlist_candidates", "match", 1, 0, 10)]

    def test_shortlist_candidates_all_duplicate_records_nothing(self, shortlist):
        shortlist.query.return_value = [{"id": 1, "status": "Shortlisted"}]

        server.shortlist_candidates(job_id=10, candidate_ids=[20, 21])

        assert amplify_rows() == []

    def test_shortlist_invalid_job_id_records_nothing(self, shortlist):
        server.shortlist_candidate(job_id=0, candidate_id=20)
        server.shortlist_candidates(job_id=-3, candidate_ids=[20])

        assert amplify_rows() == []


# ----- T48.4: the get_amplify_estimate tool --------------------------------------------------


REPORT = {"rows": [], "totals": {"total": 0}}


def _estimate(**kwargs):
    return json.loads(server.get_amplify_estimate(**kwargs))


@pytest.fixture
def est(client):
    """stdio transport (admin gate open), a fixed clock and the estimate stubbed."""
    with patch.object(server, "_transport_mode", "stdio"), \
            patch("bullhorn_mcp.server._now_utc", return_value=NOW), \
            patch.object(server.amplify_estimate, "estimate", return_value=REPORT) as m:
        yield m


class TestGetAmplifyEstimate:
    def test_default_range_and_group_by(self, est, client):
        assert _estimate() == REPORT

        args = est.call_args.args
        assert args == (client, date(2026, 12, 2), date(2026, 12, 8), ["month"], "Europe/Dublin")

    def test_default_end_uses_timezone(self, est):
        _estimate(timezone="Pacific/Auckland")

        assert est.call_args.args[2] == date(2026, 12, 9)

    @pytest.mark.parametrize("group_by", ["user,day", ["user", "day"], " user , day "])
    def test_group_by_string_and_list(self, est, group_by):
        _estimate(group_by=group_by)

        assert est.call_args.args[3] == ["user", "day"]

    @pytest.mark.parametrize("kwargs,fragment", [
        ({"start_date": "2026-13-01"}, "start_date"),
        ({"end_date": "tomorrow"}, "end_date"),
        ({"start_date": "2026-12-09", "end_date": "2026-12-08"}, "is after end_date"),
        ({"group_by": ["hour"]}, "'hour'"),
        ({"group_by": "tool"}, "'tool'"),
        ({"group_by": ["day", "bogus"]}, "'bogus'"),
        ({"timezone": "Mars/Base"}, "IANA"),
    ])
    def test_invalid_args_parametrised(self, est, kwargs, fragment):
        data = _estimate(**kwargs)

        assert data["error"] == "invalid_argument"
        assert fragment in data["message"]
        est.assert_not_called()

    def test_unknown_key_message_lists_amplify_keys(self, est):
        data = _estimate(group_by=["hour"])

        assert data["message"].endswith("Valid keys: day, week, month, user.")

    def test_range_366_ok_367_refused(self, est):
        ok = _estimate(start_date="2025-12-08", end_date="2026-12-08")  # 366 days inclusive
        assert ok == REPORT
        est.assert_called_once()
        est.reset_mock()

        refused = _estimate(start_date="2025-12-07", end_date="2026-12-08")  # 367 days

        assert refused["error"] == "invalid_argument"
        assert "366" in refused["message"]
        est.assert_not_called()

    @pytest.mark.parametrize("exc", [
        BullhornAPIError("api down"),
        AuthenticationError("login failed"),
        httpx.ConnectError("no route"),
        amplify_estimate.PartBTooLarge("too many pages"),
    ])
    def test_bullhorn_error_no_partial(self, est, exc):
        est.side_effect = exc

        data = _estimate()

        assert data == {"error": "bullhorn_error", "message": str(exc)}

    def test_log_unreadable_envelope(self, est, caplog):
        est.side_effect = sqlite3.OperationalError("disk I/O error")

        with caplog.at_level("WARNING"):
            data = _estimate()

        assert data == {
            "error": "amplify_log_unavailable",
            "message": "The Amplify activity log could not be read. Check the server log.",
        }
        assert any("get_amplify_estimate" in r.getMessage() and r.levelname == "WARNING" for r in caplog.records)

    def test_admin_gate_reused(self, client, monkeypatch):
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", "admin@example.com")
        with patch.object(server.amplify_estimate, "estimate", return_value=REPORT) as m:
            with patch.object(server, "_transport_mode", "http"), _token("other@example.com"):
                refused = _estimate()
            assert refused["error"] == "not_authorized"
            m.assert_not_called()

            with patch.object(server, "_transport_mode", "http"), _token(ADMIN), \
                    patch("bullhorn_mcp.server._now_utc", return_value=NOW):
                assert _estimate() == REPORT
            with patch.object(server, "_transport_mode", "stdio"), \
                    patch("bullhorn_mcp.server._now_utc", return_value=NOW):
                assert _estimate() == REPORT

    def test_get_api_usage_unchanged_by_refactor(self, monkeypatch):
        with patch.object(server, "_transport_mode", "stdio"):
            bad_tz = json.loads(server.get_api_usage(timezone="Mars/Base"))
            bad_key = json.loads(server.get_api_usage(group_by=["minute", "tool"]))
            bad_date = json.loads(server.get_api_usage(start_date="2026-02-30"))
            reversed_ = json.loads(server.get_api_usage(start_date="2026-12-09", end_date="2026-12-08"))

        assert bad_tz == {
            "error": "invalid_argument",
            "message": "timezone 'Mars/Base' is not a valid IANA zone name, for example Europe/Dublin.",
        }
        assert bad_key["message"] == (
            "Unknown group_by key(s): 'minute'. Valid keys: "
            + ", ".join(server.usage_log.GROUP_KEYS) + "."
        )
        assert bad_date["message"] == "start_date '2026-02-30' must be a real date in the form YYYY-MM-DD."
        assert reversed_["message"] == "start_date 2026-12-09 is after end_date 2026-12-08."

    def test_tool_not_in_entity_map_and_not_importing_usage_log(self):
        import inspect
        import re

        from bullhorn_mcp.descriptions import TOOL_ENTITY_MAP

        assert "get_amplify_estimate" not in TOOL_ENTITY_MAP
        assert not re.search(r"^\s*(from|import)\b.*usage_log", inspect.getsource(amplify_log), re.M)
        assert not re.search(r"^\s*(from|import)\b.*amplify_log", inspect.getsource(server.usage_log), re.M)


# ----- T48.5: end to end (US-58 acceptance) -----------------------------------------------------


class TestEndToEnd:
    def test_us58_shortlist_two_update_three_then_estimate(self, shortlist, meta, mock_session, monkeypatch):
        """A consultant shortlists two candidates to one job and updates 3 fields; the admin's
        estimate for today shows Chat 2, Match 1, Enrich 3 fields (0.0006), plus Transcribe and
        Present read from Bullhorn (mocked here), all on the consultant's row."""
        import respx
        from unittest.mock import PropertyMock

        from bullhorn_mcp.auth import BullhornAuth
        from bullhorn_mcp.client import BullhornClient

        consultant = "Consultant@Example.com"
        monkeypatch.setenv("BULLHORN_USAGE_ADMINS", ADMIN)
        shortlist.update.return_value = {"changedEntityId": 5, "changeType": "UPDATE", "data": {}}
        with patch.object(server, "_transport_mode", "http"), _token(consultant):
            batch = json.loads(_call("shortlist_candidates", {"job_id": 51437, "candidate_ids": [11, 12]}).content[0].text)
            _call("update_record", {"entity": "ClientCorporation", "entity_id": 5,
                                    "fields": {"status": "Active", "phone": "1", "address1": "x"}})
        assert batch["summary"]["created"] == 2

        rest = mock_session.rest_url
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        meeting = {"id": 1, "appointmentUUID": "u1", "location": "Microsoft Teams Meeting", "description": None,
                   "dateBegin": now_ms - 3 * 3600_000, "dateEnd": now_ms - 3 * 3600_000 + 45 * 60_000,
                   "owner": {"id": 7}}
        auth = Mock(spec=BullhornAuth)
        type(auth).session = PropertyMock(return_value=mock_session)
        real = BullhornClient(auth)
        with respx.mock(assert_all_called=True) as api, patch.object(server, "get_client", return_value=real), \
                patch.object(server, "_transport_mode", "http"):
            sendout = {"id": 9, "dateAdded": now_ms - 3600_000, "user": {"id": 7}}
            api.get(f"{rest}/query/Appointment").mock(side_effect=lambda req: httpx.Response(
                200, json={"data": [meeting] if req.url.params["start"] == "0" else []}))
            api.get(f"{rest}/query/Sendout").mock(side_effect=lambda req: httpx.Response(
                200, json={"data": [sendout] if req.url.params["start"] == "0" else []}))
            api.get(f"{rest}/query/CorporateUser").mock(return_value=httpx.Response(200, json={
                "data": [{"id": 7, "email": "CONSULTANT@example.com"}]}))
            with _token("other@example.com"):
                refused = json.loads(_call("get_amplify_estimate", {"group_by": ["user"]}).content[0].text)
            with _token(ADMIN):
                report = json.loads(_call("get_amplify_estimate", {"group_by": ["user"]}).content[0].text)

        assert refused["error"] == "not_authorized"
        assert report["rows"] == [{
            "user": "consultant@example.com", "chat": 2, "enrich_standard": 0.0006, "enrich_standard_fields": 3,
            "match": 1, "transcribe": 2, "transcribe_meetings": 1, "present": 2, "total": 7.0006,
        }]
        assert report["totals"]["total"] == 7.0006
        assert report["mcp_tracking_started"] is not None
