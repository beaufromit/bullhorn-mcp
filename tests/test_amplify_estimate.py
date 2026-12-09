"""Tests for the Amplify estimate arithmetic and Part B readers (CR52, T48.3 / T48.4)."""

from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, PropertyMock, patch

import httpx
import pytest
import respx

from bullhorn_mcp import amplify_estimate, amplify_log
from bullhorn_mcp.amplify_estimate import PartBTooLarge, estimate
from bullhorn_mcp.auth import BullhornAuth
from bullhorn_mcp.client import BullhornAPIError, BullhornClient

REST = "https://rest99.bullhornstaffing.com/rest-services/abc123"
NOW = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
D1, D2 = date(2026, 12, 1), date(2026, 12, 7)
MIN = 60000


def ms(y, mo, d, h=10, mi=0):
    return int(datetime(y, mo, d, h, mi, tzinfo=timezone.utc).timestamp() * 1000)


@pytest.fixture
def client(mock_session):
    auth = Mock(spec=BullhornAuth)
    type(auth).session = PropertyMock(return_value=mock_session)
    return BullhornClient(auth)


@pytest.fixture
def api():
    """respx router with empty Appointment, Sendout and CorporateUser answers."""
    with respx.mock(assert_all_called=False) as router:
        router.appt = router.get(f"{REST}/query/Appointment").mock(return_value=httpx.Response(200, json={"data": []}))
        router.send = router.get(f"{REST}/query/Sendout").mock(return_value=httpx.Response(200, json={"data": []}))
        router.users = router.get(f"{REST}/query/CorporateUser").mock(return_value=httpx.Response(200, json={"data": []}))
        yield router


def set_rows(route, rows):
    """`rows` as the first page; any later page is empty (the reader stops on an empty page)."""
    route.mock(side_effect=lambda req: httpx.Response(
        200, json={"data": rows if req.url.params["start"] == "0" else []}))


def appt(id, begin_min=0, length=60, loc="Microsoft Teams Meeting", desc=None, uuid="auto", owner=7, day=(2026, 12, 2),
         subject=None):
    begin = ms(*day) + begin_min * MIN
    return {
        "id": id, "appointmentUUID": f"u{id}" if uuid == "auto" else uuid, "subject": subject, "location": loc,
        "description": desc, "dateBegin": begin, "dateEnd": begin + length * MIN,
        "owner": {"id": owner} if owner is not None else None,
    }


def event(ts, user, kind, **kw):
    """Record one Part A event at ts (UTC datetime) for user."""
    token = SimpleNamespace(claims={"email": user}) if user else None
    with patch("bullhorn_mcp.amplify_log._now_utc", return_value=ts), \
            patch("bullhorn_mcp.call_context.get_access_token", return_value=token):
        if kind == "call":
            amplify_log.record_call("get_job", kw.get("ok", True))
        elif kind == "fields":
            amplify_log.record_fields("update_job", kw["n"])
        else:
            amplify_log.record_match("shortlist_candidate", kw["job"])


def utc(d, h=10, mi=0):
    return datetime(2026, 12, d, h, mi, tzinfo=timezone.utc)


def run(client, group_by=("month",), tz="Europe/Dublin", start=D1, end=D2):
    return estimate(client, start, end, list(group_by), tz, now=NOW)


def params(call):
    return dict(call.request.url.params)


# ----- Transcribe ---------------------------------------------------------------------------


class TestTranscribe:
    def test_transcribe_teams_by_location_any_language(self, client, api):
        set_rows(api.appt, [appt(1, loc="Microsoft Teams-Besprechung"), appt(2, loc="MS TEAMS", owner=8)])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == (4, 2)

    def test_transcribe_teams_by_description_link(self, client, api):
        set_rows(api.appt, [appt(1, loc=None, desc="Join https://Teams.Microsoft.com/l/meetup")])
        assert run(client)["totals"]["transcribe_meetings"] == 1

    def test_transcribe_non_teams_excluded(self, client, api):
        set_rows(api.appt, [appt(1, loc="Office", desc="Zoom"), appt(2, loc=None, desc=None)])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == (0, 0)

    def test_transcribe_dedup_by_uuid(self, client, api):
        set_rows(api.appt, [appt(1, uuid="same"), appt(2, uuid="same")])
        assert run(client)["totals"]["transcribe_meetings"] == 1

    def test_transcribe_null_uuid_falls_back_to_id(self, client, api):
        set_rows(api.appt, [appt(1, uuid=None), appt(2, uuid="", owner=8), appt(3, uuid=None, owner=9)])
        assert run(client)["totals"]["transcribe_meetings"] == 3

    @pytest.mark.parametrize("minutes,blocks", [(4, 0), (5, 1), (30, 1), (31, 2), (60, 2), (61, 3)])
    def test_transcribe_blocks_parametrised(self, client, api, minutes, blocks):
        set_rows(api.appt, [appt(1, length=minutes)])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == (blocks, 1)

    def test_missing_or_reversed_end_counts_meeting_with_no_activities(self, client, api):
        no_end = appt(1) | {"dateEnd": None}
        reversed_end = appt(2, length=-30)
        set_rows(api.appt, [no_end, reversed_end])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == (0, 2)

    def test_transcribe_future_excluded_by_query(self, client, api):
        """Bullhorn applies `dateEnd < now`; the reader adds no check of its own, so this pins the clause sent."""
        run(client)
        where = params(api.appt.calls[0])["where"]
        assert f"dateEnd < {int(NOW.timestamp() * 1000)}" in where
        assert "isDeleted = false" in where
        assert "(candidateReference IS NOT NULL OR clientContactReference IS NOT NULL)" in where

    def test_query_where_has_no_parentappointment_is_null(self, client, api):
        run(client)
        assert "parentAppointment" not in params(api.appt.calls[0])["where"]

    def test_transcribe_query_params_exact(self, client, api):
        run(client)
        p = params(api.appt.calls[0])
        lo = ms(2026, 12, 1, 0)  # Dublin is UTC in December
        hi = ms(2026, 12, 8, 0)
        assert p["where"].startswith(f"dateBegin >= {lo} AND dateBegin < {hi} AND ")
        assert p["fields"] == "id,appointmentUUID,subject,location,description,dateBegin,dateEnd,owner"
        assert (p["orderBy"], p["count"], p["start"]) == ("id", "500", "0")

    def test_transcribe_null_owner_unknown(self, client, api):
        set_rows(api.appt, [appt(1, owner=None)])
        rows = run(client, ["user"])["rows"]
        assert [(r["user"], r["transcribe"]) for r in rows] == [("(unknown)", 2)]
        assert api.users.call_count == 0

    def test_transcribe_paging(self, client, api):
        page1 = [appt(i, uuid=f"p{i}", owner=i) for i in range(1, 501)]
        page2 = [page1[-1], appt(501, uuid="p501", owner=501)]  # row 500 repeated across pages
        pages = {"0": page1, "500": page2}
        api.appt.mock(side_effect=lambda req: httpx.Response(
            200, json={"data": pages.get(req.url.params["start"], [])}))
        assert run(client)["totals"]["transcribe_meetings"] == 501
        assert [params(c)["start"] for c in api.appt.calls] == ["0", "500", "502"]
        assert all(params(c)["orderBy"] == "id" and params(c)["count"] == "500" for c in api.appt.calls)

    def test_page_cap_raises_part_b_too_large(self, client, api):
        full = [{"id": i} for i in range(500)]
        api.appt.mock(side_effect=lambda req: httpx.Response(200, json={"data": full}))
        with pytest.raises(PartBTooLarge):
            run(client)
        assert api.appt.call_count == amplify_estimate.MAX_PAGES

    def test_short_page_that_is_not_the_last_is_followed(self, client, api):
        # Bullhorn may answer a 500-row request with fewer rows while more remain.
        pages = {"0": [appt(i, owner=i) for i in range(1, 201)], "200": [appt(i, owner=i) for i in range(201, 351)]}
        api.appt.mock(side_effect=lambda req: httpx.Response(
            200, json={"data": pages.get(req.url.params["start"], [])}))
        assert run(client)["totals"]["transcribe_meetings"] == 350
        assert [params(c)["start"] for c in api.appt.calls] == ["0", "200", "350"]

    def test_bullhorn_error_propagates(self, client, api):
        api.send.mock(return_value=httpx.Response(400, json={"errorMessage": "bad"}))
        with pytest.raises(BullhornAPIError):
            run(client)

    def test_http_error_propagates(self, client, api):
        api.appt.mock(side_effect=httpx.ConnectError("down"))
        with pytest.raises(httpx.HTTPError):
            run(client)


# ----- CR54: Dax invites and overlapping meetings ----------------------------------------------


class TestTranscribeDaxInvites:
    @pytest.mark.parametrize("subject", [
        "The Panel - Dax lunch",
        "The Panel's annual lunch @ Dax Restaurant - Friday 27th, November",
        "DAX Industry",
        "dax",
        "Dax's lunch",
    ])
    def test_dax_subject_excluded(self, client, api, subject):
        set_rows(api.appt, [appt(1, subject=subject)])
        r = run(client)
        assert (r["totals"]["transcribe"], r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (0, 0, 1)

    @pytest.mark.parametrize("subject", ["Call with Daxton", "Addax review", "Daxx"])
    def test_dax_inside_a_word_kept(self, client, api, subject):
        set_rows(api.appt, [appt(1, subject=subject)])
        r = run(client)
        assert (r["totals"]["transcribe"], r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (2, 1, 0)

    @pytest.mark.parametrize("loc,desc", [
        ("Dax Restaurant", "Join https://teams.microsoft.com/l/meetup-join/abc"),
        ("Microsoft Teams Meeting", "Join https://teams.microsoft.com/l/meetup-join/MGQyDaxZ"),
        ("Microsoft Teams Meeting", "Join https://teams.microsoft.com/l/meetup-join/abc The Panel - Dax lunch"),
    ])
    def test_dax_only_in_location_or_description_kept(self, client, api, loc, desc):
        set_rows(api.appt, [appt(1, subject="Lunch catch up", loc=loc, desc=desc)])
        r = run(client)
        assert (r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (1, 0)

    def test_missing_subject_kept(self, client, api):
        set_rows(api.appt, [appt(1, subject=None)])
        r = run(client)
        assert (r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (1, 0)

    def test_dax_count_after_uuid_dedupe(self, client, api):
        set_rows(api.appt, [appt(1, uuid="same", subject="Dax lunch"), appt(2, uuid="same", subject="Dax lunch")])
        r = run(client)
        assert (r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (0, 1)

    def test_dax_non_teams_not_in_count(self, client, api):
        set_rows(api.appt, [appt(1, loc="Office", desc=None, subject="Dax lunch")])
        r = run(client)
        assert (r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (0, 0)

    def test_dax_removed_before_merge(self, client, api):
        set_rows(api.appt, [appt(1, begin_min=13 * 60 - 600, length=210, subject="Dax lunch"),
                            appt(2, begin_min=13 * 60 - 600 + 30, length=30)])
        r = run(client)
        assert (r["totals"]["transcribe"], r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (1, 1, 1)


class TestTranscribeOverlaps:
    @pytest.mark.parametrize("spans,expected", [
        ([(0, 30), (0, 30)], (1, 1)),
        ([(0, 30), (0, 60)], (2, 1)),
        ([(0, 60), (15, 30)], (2, 1)),
        ([(0, 45), (30, 60)], (2, 1)),
        ([(0, 30), (25, 55)], (2, 1)),
        ([(0, 20), (20, 40)], (2, 2)),
        ([(0, 25), (25, 50)], (2, 2)),
        ([(0, 10), (10, 20)], (2, 2)),
        ([(0, 20), (20, 40), (40, 60)], (3, 3)),
        ([(0, 30), (45, 75)], (2, 2)),
        ([(0, 60), (10, 13)], (2, 1)),
        ([(0, 3), (2, 6)], (1, 1)),
    ], ids=[f"row{i}" for i in range(1, 13)])
    def test_overlap_case_table(self, client, api, spans, expected):
        set_rows(api.appt, [appt(i, begin_min=b, length=e - b) for i, (b, e) in enumerate(spans, 1)])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == expected

    def test_overlap_needs_same_owner(self, client, api):
        set_rows(api.appt, [appt(1, length=30, owner=7), appt(2, length=30, owner=8)])
        r = run(client, ["user"])
        assert (r["totals"]["transcribe"], r["totals"]["transcribe_meetings"]) == (2, 2)
        assert len(r["rows"]) == 2

    def test_unknown_owner_never_joined(self, client, api):
        set_rows(api.appt, [appt(1, length=30, owner=None), appt(2, length=30, owner=None)])
        r = run(client, ["user"])
        assert [(x["user"], x["transcribe"], x["transcribe_meetings"]) for x in r["rows"]] == [("(unknown)", 2, 2)]

    def test_missing_or_reversed_end_never_joined(self, client, api):
        set_rows(api.appt, [appt(1, length=60), appt(2, begin_min=10, length=-30)])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == (2, 2)
        set_rows(api.appt, [appt(1, length=60), appt(2, begin_min=10) | {"dateEnd": None}])
        t = run(client)["totals"]
        assert (t["transcribe"], t["transcribe_meetings"]) == (2, 2)

    def test_joined_span_counts_on_day_of_earliest_start(self, client, api):
        # 23:30 to 00:30 Dublin (UTC in December) and 00:00 to 00:20 the next day.
        set_rows(api.appt, [
            appt(1, length=60, day=(2026, 12, 2, 23, 30)),
            appt(2, length=20, day=(2026, 12, 3, 0, 0)),
        ])
        rows = run(client, ["day"])["rows"]
        assert [(r["day"], r["transcribe"], r["transcribe_meetings"]) for r in rows] == [("2026-12-02", 2, 1)]

    def test_joined_rows_add_up_to_totals(self, client, api):
        rows = [
            appt(1, length=60, owner=7), appt(2, begin_min=30, length=60, owner=7),
            appt(3, length=30, owner=7, day=(2026, 12, 3)), appt(4, length=30, owner=7, day=(2026, 12, 3)),
            appt(5, length=45, owner=8), appt(6, begin_min=20, length=45, owner=8),
            appt(7, length=30, owner=8, day=(2026, 12, 4)), appt(8, begin_min=10, length=60, owner=8, day=(2026, 12, 4)),
        ]
        set_rows(api.appt, rows)
        grouped = run(client, ["user", "day"])
        for metric in ("transcribe", "transcribe_meetings"):
            assert sum(r[metric] for r in grouped["rows"]) == grouped["totals"][metric]
        assert grouped["totals"] == run(client, ["month"])["totals"]
        assert (grouped["totals"]["transcribe"], grouped["totals"]["transcribe_meetings"]) == (3 + 1 + 3 + 3, 4)

    def test_t48_5_example_shape(self, client, api):
        invites = [appt(i, begin_min=13 * 60 - 600, length=210, subject="The Panel - Dax lunch", uuid=f"d{i}") for i in range(1, 6)]
        set_rows(api.appt, invites + [appt(6, begin_min=13 * 60 - 600, length=30)])
        r = run(client)
        assert (r["totals"]["transcribe"], r["totals"]["transcribe_meetings"], r["transcribe_dax_excluded"]) == (1, 1, 5)


# ----- Present and user join ----------------------------------------------------------------


class TestPresentAndJoin:
    def test_present_two_per_sendout(self, client, api):
        set_rows(api.send, [{"id": i, "dateAdded": ms(2026, 12, 3), "user": {"id": 7}} for i in (1, 2, 3)])
        assert run(client)["totals"]["present"] == 6
        p = params(api.send.calls[0])
        assert p["where"] == f"dateAdded >= {ms(2026, 12, 1, 0)} AND dateAdded < {ms(2026, 12, 8, 0)}"
        assert p["fields"] == "id,dateAdded,user"
        assert (p["orderBy"], p["count"]) == ("id", "500")

    def test_present_null_user_unknown(self, client, api):
        set_rows(api.send, [{"id": 1, "dateAdded": ms(2026, 12, 3), "user": None}])
        assert [(r["user"], r["present"]) for r in run(client, ["user"])["rows"]] == [("(unknown)", 2)]

    def test_present_paging(self, client, api):
        mk = lambda i: {"id": i, "dateAdded": ms(2026, 12, 3), "user": {"id": 1}}
        page1 = [mk(i) for i in range(1, 501)]
        pages = {"0": page1, "500": [mk(500), mk(501)]}
        api.send.mock(side_effect=lambda req: httpx.Response(
            200, json={"data": pages.get(req.url.params["start"], [])}))
        assert run(client)["totals"]["present"] == 1002
        assert [params(c)["start"] for c in api.send.calls] == ["0", "500", "502"]

    def test_user_join_maps_ids_to_email(self, client, api):
        set_rows(api.send, [{"id": i, "dateAdded": ms(2026, 12, 3), "user": {"id": i}} for i in range(1, 151)])
        api.users.mock(side_effect=lambda req: httpx.Response(200, json={"data": [
            {"id": int(n), "email": f"  User{n}@Panel.COM "}
            for n in req.url.params["where"][len("id IN ("):-1].split(",")]}))
        rows = run(client, ["user"])["rows"]
        assert len(rows) == 150 and rows[0]["user"] == "user100@panel.com"  # text order
        assert api.users.call_count == 2
        first, second = [params(c) for c in api.users.calls]
        assert first["where"].count(",") == 99 and second["where"].count(",") == 49
        assert first["where"].startswith("id IN (1,2,3,")
        assert first["fields"] == "id,email"

    def test_user_join_missing_email(self, client, api):
        set_rows(api.send, [{"id": i, "dateAdded": ms(2026, 12, 3), "user": {"id": i}} for i in (1, 2, 3)])
        set_rows(api.users, [{"id": 1, "email": "a@x.com"}, {"id": 2, "email": ""}])
        assert [r["user"] for r in run(client, ["user"])["rows"]] == ["a@x.com", "user:2", "user:3"]

    def test_no_corporateuser_call_without_user_group(self, client, api):
        set_rows(api.send, [{"id": 1, "dateAdded": ms(2026, 12, 3), "user": {"id": 1}}])
        run(client, ["day"])
        assert api.users.call_count == 0

    def test_read_order(self, client, api):
        set_rows(api.send, [{"id": 1, "dateAdded": ms(2026, 12, 3), "user": {"id": 1}}])
        order = []
        for name in ("appt", "send", "users"):
            route = getattr(api, name)
            route.mock(side_effect=lambda req, n=name, r=route: (order.append(n), httpx.Response(200, json={"data": [
                {"id": 1, "dateAdded": ms(2026, 12, 3), "user": {"id": 1}}]
                if n == "send" and req.url.params["start"] == "0" else []}))[1])
        run(client, ["user"])
        assert order == ["appt", "send", "send", "users"]


# ----- Part A -------------------------------------------------------------------------------


class TestPartA:
    def test_chat_two_per_distinct_user_day(self, client, api):
        for d, h in ((2, 9), (2, 11), (3, 9)):
            event(utc(d, h), "a@x.com", "call")
        event(utc(2, 12), "b@x.com", "call")
        rows = run(client, ["user"])["rows"]
        assert {r["user"]: r["chat"] for r in rows} == {"a@x.com": 4, "b@x.com": 2}

    def test_chat_ignores_failed_calls(self, client, api):
        event(utc(2), "a@x.com", "call", ok=False)
        assert run(client)["totals"]["chat"] == 0

    def test_chat_excludes_none_user(self, client, api):
        event(utc(2), None, "call")
        event(utc(2), None, "fields", n=5)
        t = run(client, ["user"])
        assert t["totals"]["chat"] == 0 and t["rows"][0]["user"] == "(none)"
        assert t["rows"][0]["enrich_standard_fields"] == 5

    def test_match_distinct_job_day(self, client, api):
        event(utc(2, 9), "a@x.com", "match", job=100)
        event(utc(2, 15), "b@x.com", "match", job=100)  # same job, same day: 1, attributed to a
        event(utc(3), "b@x.com", "match", job=100)
        event(utc(4), "b@x.com", "match", job=100)
        r = run(client, ["user"])
        assert r["totals"]["match"] == 3
        assert {x["user"]: x["match"] for x in r["rows"]} == {"a@x.com": 1, "b@x.com": 2}

    def test_enrich_fractional_and_rounded_output_only(self, client, api):
        event(utc(2), "a@x.com", "fields", n=3)
        t = run(client)["totals"]
        assert (t["enrich_standard"], t["enrich_standard_fields"], t["total"]) == (0.0006, 3, 0.0006)
        event(utc(3), "a@x.com", "fields", n=11997)
        t = run(client)["totals"]
        assert (t["enrich_standard"], t["enrich_standard_fields"], t["total"]) == (2.4, 12000, 2.4)

    def test_group_by_user_merges_part_a_and_b(self, client, api):
        event(utc(2), "Ann@Panel.com", "call")
        set_rows(api.send, [{"id": 1, "dateAdded": ms(2026, 12, 3), "user": {"id": 5}}])
        set_rows(api.users, [{"id": 5, "email": "ANN@panel.com"}])
        rows = run(client, ["user"])["rows"]
        assert len(rows) == 1
        assert (rows[0]["user"], rows[0]["chat"], rows[0]["present"], rows[0]["total"]) == ("ann@panel.com", 2, 2, 4)

    def test_group_by_day_week_month(self, client, api):
        event(datetime(2025, 12, 29, 10, tzinfo=timezone.utc), "a@x.com", "call")
        event(datetime(2026, 1, 5, 10, tzinfo=timezone.utc), "a@x.com", "call")
        kw = dict(start=date(2025, 12, 1), end=date(2026, 1, 31))
        assert [r["week"] for r in run(client, ["week"], **kw)["rows"]] == ["2026-W01", "2026-W02"]
        assert [r["day"] for r in run(client, ["day"], **kw)["rows"]] == ["2025-12-29", "2026-01-05"]
        assert [r["month"] for r in run(client, ["month"], **kw)["rows"]] == ["2025-12", "2026-01"]
        two = run(client, ["month", "day"], **kw)
        assert two["rows"][0]["month"] == "2025-12" and two["group_by"] == ["month", "day"]

    def test_dublin_day_boundary(self, client, api):
        event(datetime(2026, 7, 10, 23, 30, tzinfo=timezone.utc), "a@x.com", "call")  # BST: 11 July 00:30
        event(datetime(2026, 12, 10, 23, 30, tzinfo=timezone.utc), "a@x.com", "call")  # GMT: same day
        kw = dict(start=date(2026, 7, 1), end=date(2026, 12, 31))
        days = [r["day"] for r in run(client, ["day"], **kw)["rows"]]
        assert days == ["2026-07-11", "2026-12-10"]
        assert run(client, ["day"], tz="UTC", **kw)["rows"][0]["day"] == "2026-07-10"

    def test_day_window_bounds_use_local_midnight(self, client, api):
        run(client, start=date(2026, 7, 1), end=date(2026, 7, 1))
        p = params(api.send.calls[0])
        # Dublin is UTC+1 in July: local midnight is 23:00 UTC the day before.
        assert p["where"] == (f"dateAdded >= {ms(2026, 6, 30, 23)} AND dateAdded < {ms(2026, 7, 1, 23)}")

    def test_event_outside_range_ignored(self, client, api):
        event(utc(9), "a@x.com", "call")
        assert run(client)["totals"]["chat"] == 0


# ----- Output shape -------------------------------------------------------------------------


def seed_everything(api):
    event(utc(2, 9), "a@x.com", "call")
    event(utc(3, 9), "b@x.com", "call")
    event(utc(3, 9), "b@x.com", "fields", n=7)
    event(utc(4, 9), "a@x.com", "match", job=1)
    set_rows(api.appt, [appt(1, owner=7, day=(2026, 12, 2)), appt(2, owner=8, day=(2026, 12, 20 - 14))])
    set_rows(api.send, [{"id": 1, "dateAdded": ms(2026, 12, 5), "user": {"id": 7}}])
    set_rows(api.users, [{"id": 7, "email": "a@x.com"}, {"id": 8, "email": "c@x.com"}])


class TestOutput:
    def test_totals_identical_across_group_by(self, client, api):
        seed_everything(api)
        results = [run(client, g)["totals"] for g in (["day"], ["user"], ["month", "user"], ["week"])]
        assert all(t == results[0] for t in results)
        assert results[0]["chat"] == 4 and results[0]["match"] == 1 and results[0]["present"] == 2
        assert results[0]["transcribe"] == 4 and results[0]["enrich_standard_fields"] == 7

    def test_totals_row_equals_sum_of_rows(self, client, api):
        seed_everything(api)
        r = run(client, ["user"])
        for m in ("chat", "enrich_standard_fields", "match", "transcribe", "transcribe_meetings", "present"):
            assert sum(row[m] for row in r["rows"]) == r["totals"][m]
        assert sum(row["total"] for row in r["rows"]) == pytest.approx(r["totals"]["total"], abs=1e-3)

    def test_no_empty_groups_and_sorted(self, client, api):
        seed_everything(api)
        rows = run(client, ["user"])["rows"]
        assert [r["user"] for r in rows] == sorted(r["user"] for r in rows)
        assert all(r["total"] > 0 for r in rows)
        assert run(client, ["day"])["rows"] == sorted(run(client, ["day"])["rows"], key=lambda r: r["day"])

    def test_duplicate_group_keys_deduped(self, client, api):
        assert run(client, ["day", "day"])["group_by"] == ["day"]

    def test_notes_and_tracking_started(self, client, api):
        r = run(client)
        assert r["mcp_tracking_started"] is None
        assert r["notes"] == amplify_estimate.NOTES
        assert "truncated" not in r and "not_counted" not in r
        assert (r["start_date"], r["end_date"], r["timezone"]) == ("2026-12-01", "2026-12-07", "Europe/Dublin")
        event(datetime(2026, 7, 1, 8, 5, 30, tzinfo=timezone.utc), "a@x.com", "call")  # before the range
        event(utc(2), "a@x.com", "call")
        assert run(client)["mcp_tracking_started"] == "2026-07-01 09:05"
        assert r["transcribe_dax_excluded"] == 0
        text = " ".join(amplify_estimate.NOTES)
        for word in ("Enrich Advanced", "Audit", "Screen", "Outreach", "Live Transcribe", "(unknown)", "mcp_tracking_started", "Dax", "overlapping"):
            assert word in text

    def test_rows_capped_truncated(self, client, api, monkeypatch):
        monkeypatch.setattr(amplify_estimate, "MAX_ROWS", 2)
        for d in (2, 3, 4):
            event(utc(d), "a@x.com", "call")
        r = run(client, ["day"])
        assert len(r["rows"]) == 2 and r["truncated"] is True
        assert r["totals"]["chat"] == 6  # totals cover every row, not just the kept ones

    def test_not_counted_only_when_lost(self, client, api):
        assert "not_counted" not in run(client)
        with patch.object(amplify_log, "_lost", 3):
            assert run(client)["not_counted"] == 3

    def test_does_not_import_usage_log(self):
        import inspect

        assert "usage_log" not in inspect.getsource(amplify_estimate).replace("`usage_log`", "")
