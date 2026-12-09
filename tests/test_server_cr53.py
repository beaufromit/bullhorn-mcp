"""Sprint 49 (CR53): record ID and entity name checks before any Bullhorn request.

Groups: A record id, B malformed filter, C end to end (real BullhornClient over respx),
D entity names in the four generic tools, E update_record / search_notes wording.
Descriptions are read through mcp.list_tools(): FastMCP does not ship the whole docstring.
"""

import asyncio
import json
from unittest.mock import Mock, PropertyMock, patch

import fastmcp
import httpx
import pytest
import respx

from bullhorn_mcp import server
from bullhorn_mcp.auth import BullhornAuth
from bullhorn_mcp.client import BullhornClient

REST = "https://rest99.bullhornstaffing.com/rest-services/abc123"
HOST = "rest99.bullhornstaffing.com"

BAD_IDS = [
    173063.0,
    173063.5,
    0,
    -5,
    "0",
    "-5",
    "0173063",
    "9" * 5000,
    10**12,
    "abc",
    "",
    " 173063",
    "173063\n",
    "173063?",
    "173063#",
    "173063,145635",
    "173063/../../JobOrder/51437?",
    "²",  # superscript two
    "１７０６３",  # full-width digits
    True,
    False,
    [173063],
    {"id": 173063},
]

MALFORMED_FILTERS = [
    {"type": "Candidate"},
    {"type": "Candidate", "id": None},
    {"id": 173063},
    {"type": None, "id": 173063},
    {"type": "", "id": 173063},
    {"type": "candidate", "id": 173063},
    {"type": "Contact", "id": 173063},
    {"type": "Note", "id": 173063},
    {"type": ["Candidate"], "id": 173063},
    {"type": {"a": 1}, "id": 173063},
    {"Type": "Candidate", "ID": 173063},
]

BAD_ENTITY_NAMES = [
    "Candidate/1",
    "Candidate?x",
    "../meta/Candidate",
    "Candidate#",
    "Zzz Not An Entity 12345",
    "",
    "  Note  ",
    "A" * 101,
    "1Candidate",
    "_Candidate",
    "Cändidate",
    "Candidate\n",
    # None and 5 reach only in-process callers: over MCP the tool schema refuses a
    # non-string entity before the function runs.
    None,
    5,
]

GENERIC_TOOLS = ["search_entities", "query_entities", "get_entity_fields", "update_record"]


def _call_generic(tool, entity):
    if tool == "search_entities":
        return server.search_entities(entity=entity, query="id:1")
    if tool == "query_entities":
        return server.query_entities(entity=entity, where="id=1")
    if tool == "get_entity_fields":
        return server.get_entity_fields(entity=entity)
    return server.update_record(entity, 173063, {"occupation": "CTO"})


def _tools():
    async def run():
        return {t.name: t for t in await server.mcp.list_tools()}

    return asyncio.run(run())


@pytest.fixture
def mock_client():
    """Patch get_client with a Mock; get_metadata with a Mock too. Tests assert on both."""
    client = Mock()
    meta = Mock()
    with patch.object(server, "get_client", return_value=client) as gc, \
         patch.object(server, "get_metadata", return_value=meta) as gm:
        client.get_client = gc
        client.get_metadata = gm
        client.meta = meta
        yield client


@pytest.fixture
def real_client(mock_session):
    auth = Mock(spec=BullhornAuth)
    type(auth).session = PropertyMock(return_value=mock_session)
    c = BullhornClient(auth)
    with patch.object(server, "get_client", return_value=c), patch.object(server, "_metadata", None):
        yield c


def _nothing_sent(mock_client):
    mock_client.get_client.assert_not_called()
    mock_client.get_metadata.assert_not_called()
    mock_client.search_with_meta.assert_not_called()
    mock_client.get_association.assert_not_called()


# ----- A. record id -------------------------------------------------------------------------


class TestSearchNotesFilterIdRejected:
    @pytest.mark.parametrize("bad_id", BAD_IDS, ids=[repr(b)[:30] for b in BAD_IDS])
    def test_bad_id_sends_nothing(self, mock_client, bad_id):
        result = json.loads(server.search_notes("visa", entity_filter={"type": "Candidate", "id": bad_id}))

        assert result["error"] == "invalid_argument"
        _nothing_sent(mock_client)

    def test_int_past_str_digit_limit_sends_nothing(self, mock_client):
        # Kept out of BAD_IDS: repr() of this int raises, which would break the test ids.
        result = json.loads(server.search_notes("visa", entity_filter={"type": "Candidate", "id": 10**5000}))

        assert result["error"] == "invalid_argument"
        _nothing_sent(mock_client)

    def test_bad_id_on_client_corporation_sends_nothing(self, mock_client):
        result = json.loads(
            server.search_notes("visa", entity_filter={"type": "ClientCorporation", "id": "10666?"})
        )

        assert result["error"] == "invalid_argument"
        _nothing_sent(mock_client)

    def test_bad_id_error_has_message_and_hint(self, mock_client):
        result = json.loads(server.search_notes("visa", entity_filter={"type": "Candidate", "id": "abc"}))

        assert result == {
            "error": "invalid_argument",
            "message": "entity_filter id must be a positive whole number, e.g. 169020.",
            "hint": 'Pass entity_filter={"type": "Candidate", "id": 169020} to search one record\'s notes.',
        }
        assert result["hint"] == server._NOTE_FILTER_HINT


class TestSearchNotesFilterIdAccepted:
    @pytest.mark.parametrize("good_id", [173063, "173063"])
    def test_valid_id_sends_same_call(self, mock_client, good_id):
        mock_client.get_association.return_value = [{"id": 1, "comments": "visa sponsor"}]

        result = json.loads(server.search_notes("visa", entity_filter={"type": "Candidate", "id": good_id}))

        mock_client.get_association.assert_called_once_with(
            "Candidate", 173063, "notes", fields=server._NOTE_DEFAULT_FIELDS, count=500
        )
        assert isinstance(mock_client.get_association.call_args.args[1], int)
        assert result["pagination"]["total"] == 1

    def test_client_corporation_string_id_reads_contact_notes(self, mock_client):
        mock_client.get_association.return_value = []

        server.search_notes("visa", entity_filter={"type": "ClientCorporation", "id": "10666"})

        mock_client.get_association.assert_called_once_with(
            "ClientCorporation", 10666, "clientContactNotes", fields=server._NOTE_DEFAULT_FIELDS, count=500
        )

    @pytest.mark.parametrize("good_id", [9999999999, "9999999999"])
    def test_ten_digit_id_accepted(self, mock_client, good_id):
        mock_client.get_association.return_value = []

        server.search_notes("visa", entity_filter={"type": "Candidate", "id": good_id})

        mock_client.get_association.assert_called_once_with(
            "Candidate", 9999999999, "notes", fields=server._NOTE_DEFAULT_FIELDS, count=500
        )
        assert isinstance(mock_client.get_association.call_args.args[1], int)


# ----- B. malformed filter ------------------------------------------------------------------


class TestSearchNotesMalformedFilterRefused:
    @pytest.mark.parametrize("bad_filter", MALFORMED_FILTERS, ids=[repr(f)[:40] for f in MALFORMED_FILTERS])
    def test_malformed_filter_sends_nothing(self, mock_client, bad_filter):
        result = json.loads(server.search_notes("visa", entity_filter=bad_filter))

        assert result["error"] == "invalid_argument"
        assert result["hint"] == server._NOTE_FILTER_HINT
        _nothing_sent(mock_client)

    def test_unsupported_type_message_lists_supported_types(self, mock_client):
        result = json.loads(server.search_notes("visa", entity_filter={"type": "Contact", "id": 173063}))

        assert result["message"] == (
            "entity_filter type must be one of: Candidate, ClientContact, ClientCorporation, "
            "JobOrder, Lead, Opportunity, Placement."
        )


class TestSearchNotesNoFilterUnchanged:
    @pytest.mark.parametrize("kwargs", [{}, {"entity_filter": None}, {"entity_filter": {}}],
                             ids=["left_out", "none", "empty_dict"])
    def test_no_filter_uses_lucene(self, mock_client, kwargs):
        mock_client.search_with_meta.return_value = {"data": [{"id": 1, "comments": "visa"}], "total": 1}

        result = json.loads(server.search_notes("visa", **kwargs))

        mock_client.search_with_meta.assert_called_once_with(
            "Note", query="visa", fields=server._NOTE_SEARCH_DEFAULT_FIELDS, count=20, start=0
        )
        mock_client.get_association.assert_not_called()
        assert result["pagination"]["total"] == 1

    def test_extra_keys_ignored(self, mock_client):
        mock_client.get_association.return_value = []

        result = json.loads(
            server.search_notes("visa", entity_filter={"type": "Candidate", "id": 173063, "note": "x"})
        )

        assert "error" not in result
        mock_client.get_association.assert_called_once_with(
            "Candidate", 173063, "notes", fields=server._NOTE_DEFAULT_FIELDS, count=500
        )
        mock_client.search_with_meta.assert_not_called()


# ----- C. end to end ------------------------------------------------------------------------


def _catch_all(router):
    return router.route(host=HOST).mock(return_value=httpx.Response(200, json={"data": []}))


class TestSearchNotesFilterE2E:
    def test_string_id_sends_same_request_as_int(self, real_client):
        with respx.mock(assert_all_called=False) as router:
            route = router.get(f"{REST}/entity/Candidate/173063/notes").mock(
                return_value=httpx.Response(200, json={"data": [{"id": 1, "comments": "visa"}]})
            )
            other = _catch_all(router)
            server.search_notes("visa", entity_filter={"type": "Candidate", "id": 173063})
            server.search_notes("visa", entity_filter={"type": "Candidate", "id": "173063"})

        assert route.call_count == 2
        assert other.call_count == 0
        urls = [c.request.url for c in route.calls]
        assert urls[0] == urls[1]
        assert urls[0].path.endswith("/entity/Candidate/173063/notes")
        params = dict(urls[0].params)
        assert params == {"fields": server._NOTE_DEFAULT_FIELDS, "count": "500", "start": "0"}

    @pytest.mark.parametrize(
        "bad_id",
        ["173063/../../JobOrder/51437?", "?", "173063,145635"],
        ids=["traversal", "bare_question_mark", "comma_list"],
    )
    def test_bad_id_sends_no_request(self, real_client, bad_id):
        with respx.mock(assert_all_called=False) as router:
            catch_all = _catch_all(router)
            result = json.loads(
                server.search_notes("visa", entity_filter={"type": "Candidate", "id": bad_id}, fields="id,title")
            )

        assert result["error"] == "invalid_argument"
        assert catch_all.call_count == 0

    def test_malformed_filter_sends_no_request(self, real_client):
        with respx.mock(assert_all_called=False) as router:
            catch_all = _catch_all(router)
            result = json.loads(server.search_notes("visa", entity_filter={"type": "Candidate"}))

        assert result["error"] == "invalid_argument"
        assert catch_all.call_count == 0

    def test_bad_id_through_mcp_returns_envelope(self, real_client):
        async def run():
            async with fastmcp.Client(server.mcp) as c:
                return await c.call_tool(
                    "search_notes",
                    {"query": "a", "entity_filter": {"type": "Candidate", "id": "173063?"}, "fields": "id,firstName"},
                    raise_on_error=False,
                )

        with respx.mock(assert_all_called=False) as router:
            catch_all = _catch_all(router)
            result = asyncio.run(run())

        assert not result.is_error
        body = json.loads(result.content[0].text)
        assert body["error"] == "invalid_argument"
        assert body["hint"] == server._NOTE_FILTER_HINT
        assert catch_all.call_count == 0

    def test_entity_filter_schema_mentions_numeric_id(self):
        description = _tools()["search_notes"].parameters["properties"]["entity_filter"]["description"]

        assert 'Format: {"type": "Candidate", "id": 169020}. id is the record\'s numeric ID.' in description


# ----- D. entity names ----------------------------------------------------------------------


class TestGenericToolsEntityNameShape:
    @pytest.mark.parametrize("entity", BAD_ENTITY_NAMES, ids=[repr(e)[:25] for e in BAD_ENTITY_NAMES])
    @pytest.mark.parametrize("tool", GENERIC_TOOLS)
    def test_bad_entity_name_sends_nothing(self, mock_client, tool, entity):
        result = json.loads(_call_generic(tool, entity))

        assert result["error"] == "invalid_entity"
        if isinstance(entity, str) and entity:
            # the caller's text is never echoed; compare its JSON-escaped form, since
            # json.dumps escapes non-ASCII letters and newlines
            assert json.dumps(entity)[1:-1] not in json.dumps(result)
        _nothing_sent(mock_client)
        mock_client.update.assert_not_called()
        mock_client.query_with_meta.assert_not_called()

    def test_valid_entity_name_unchanged_search_entities(self, mock_client):
        mock_client.search_with_meta.return_value = {"data": [{"id": 1}], "total": 1}

        server.search_entities(entity="JobOrder", query="id:1")

        mock_client.search_with_meta.assert_called_once_with(
            entity="JobOrder", query="id:1", fields=None, count=20, start=0
        )

    def test_valid_entity_name_unchanged_query_entities(self, mock_client):
        mock_client.query_with_meta.return_value = {"data": [{"id": 1}], "total": 1}

        server.query_entities(entity="JobOrder", where="id=1")

        mock_client.query_with_meta.assert_called_once_with(
            entity="JobOrder", where="id=1", fields=None, count=20, start=0, order_by=None
        )

    def test_valid_entity_name_unchanged_get_entity_fields(self, mock_client):
        mock_client.meta.get_fields.return_value = [{"name": "id", "label": "ID", "type": "Integer"}]

        result = json.loads(server.get_entity_fields(entity="JobOrder"))

        mock_client.meta.get_fields.assert_called_once_with("JobOrder")
        assert result == [{"name": "id", "label": "ID", "type": "Integer"}]

    def test_valid_entity_name_unchanged_update_record(self, mock_client):
        mock_client.meta.resolve_fields.return_value = {"status": "Active Account"}
        mock_client.update.return_value = {"changedEntityId": 10666, "changeType": "UPDATE", "data": {}}

        result = json.loads(server.update_record("ClientCorporation", 10666, {"status": "Active Account"}))

        mock_client.meta.resolve_fields.assert_called_once_with("ClientCorporation", {"status": "Active Account"})
        mock_client.update.assert_called_once_with("ClientCorporation", 10666, {"status": "Active Account"})
        assert result["changedEntityId"] == 10666

    def test_hundred_character_name_accepted(self, mock_client):
        name = "A" + "b" * 99
        mock_client.search_with_meta.return_value = {"data": [], "total": 0}

        server.search_entities(entity=name, query="id:1")

        mock_client.search_with_meta.assert_called_once_with(
            entity=name, query="id:1", fields=None, count=20, start=0
        )

    def test_query_entities_note_keeps_its_own_error(self, mock_client):
        result = json.loads(server.query_entities(entity="Note", where="id=1"))

        assert result["error"] == "entity_not_queryable"
        _nothing_sent(mock_client)

    def test_update_record_bad_entity_sends_no_write(self, real_client):
        with respx.mock(assert_all_called=False) as router:
            catch_all = _catch_all(router)
            result = json.loads(server.update_record("Candidate?x", 173063, {"occupation": "CTO"}))

        assert result["error"] == "invalid_entity"
        assert catch_all.call_count == 0


# ----- E. wording ---------------------------------------------------------------------------


class TestUpdateRecordWording:
    def test_update_record_description_says_any_entity(self):
        description = _tools()["update_record"].description

        assert "any Bullhorn entity type" in description
        assert "ClientCorporation, ClientContact, or Candidate record" not in description

    def test_update_record_description_points_joborder_to_update_job(self):
        tool = _tools()["update_record"]

        assert "For JobOrder, use update_job." in tool.description
        assert "For JobOrder, use update_job." not in json.dumps(tool.parameters)
        assert tool.description.startswith(
            "Update fields on an existing record of any Bullhorn entity type.\nFor JobOrder, use update_job."
        )

    def test_update_record_entity_param_keeps_examples(self):
        description = _tools()["update_record"].parameters["properties"]["entity"]["description"]

        assert description == "Entity type (ClientContact, ClientCorporation, Candidate, etc.)"

    def test_update_record_fields_guidance_kept(self):
        description = _tools()["update_record"].parameters["properties"]["fields"]["description"]

        assert "Company reassignment (changing clientCorporation on a ClientContact) is not supported" in description
        assert "'occupation' for job title" in description
