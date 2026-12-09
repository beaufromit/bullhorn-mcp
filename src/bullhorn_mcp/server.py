"""Bullhorn CRM MCP Server - Query and manage CRM data via AI assistants."""

import asyncio
import hashlib
import json
from datetime import date, datetime, timedelta, timezone
import logging
import os
import re
import sqlite3
import time
import httpx
from importlib import resources as _pkg_resources
from typing import Any
from urllib.parse import urlparse
from zoneinfo import ZoneInfo
from starlette.formparsers import MultiPartException, MultiPartParser
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from fastmcp import FastMCP
from fastmcp.tools import ToolResult
from fastmcp.apps.config import UI_EXTENSION_ID, AppConfig, ResourceCSP
from fastmcp.server.auth.oidc_proxy import OIDCProxy
from fastmcp.server.dependencies import get_context
from fastmcp.server.middleware import Middleware, MiddlewareContext

from .config import BullhornConfig
from .auth import BullhornAuth, AuthenticationError
from .client import BullhornClient, BullhornAPIError, DEFAULT_FIELDS
from .metadata import BullhornMetadata
from .candidate_config import get_candidate_defaults, get_candidate_required, get_mcp_source
from .joborder_config import get_joborder_defaults, get_joborder_required
from .shortlist_config import get_shortlist_status
from .fuzzy import score_company_match, categorize_score, score_contact_match
from .bulk import BulkImporter
from .identity import resolve_caller, resolve_caller_sub, IdentityResolutionError
from .descriptions import enrich_tool_descriptions
from . import amplify_estimate, amplify_log, call_context, match_log, usage_log
from .duplicate_retrieval import match_candidates
from .duplicates import CandidateProfile, profile_from_fields, profile_from_parse, public_match_result
from .perplexity import search_people, PerplexityError
from .uploads import (
    CV_EXTENSIONS,
    MAX_UPLOAD_BYTES,
    UploadError,
    upload_store,
)
from dotenv import load_dotenv
load_dotenv()

# Named explicitly, not from __name__: under `python -m bullhorn_mcp.server` __name__ is
# "__main__", which is outside the bullhorn_mcp logger that _configure_logging sets up.
_logger = logging.getLogger("bullhorn_mcp.server")


def _name_replaced_warning(entity: str) -> str:
    """The warning for a caller-supplied ``name``: the MCP always writes its own (CR26)."""
    return (
        f"Field 'name' on the {entity} payload was replaced with the name computed from "
        "firstName and lastName, to keep them in sync."
    )


def _strip_contact_title(fields: dict, entity: str) -> tuple[dict, list[str]]:
    """Strip readonly/wrong-entity fields from write payloads; return a warnings list."""
    warnings = []
    if entity == "ClientContact" and "title" in fields:
        fields = dict(fields)
        del fields["title"]
        msg = "Field 'title' was stripped from the ClientContact payload. Use 'occupation' for job title or 'namePrefix' for salutation."
        _logger.warning(msg)
        warnings.append(msg)
    if entity == "Candidate":
        fields = dict(fields)
        if "title" in fields:
            del fields["title"]
            msg = "Field 'title' was stripped from the Candidate payload. Use 'occupation' for job title — Candidate has no title field."
            _logger.warning(msg)
            warnings.append(msg)
    if entity in ("Candidate", "ClientContact") and "name" in fields:
        fields = dict(fields)
        del fields["name"]
        msg = _name_replaced_warning(entity)
        _logger.warning(msg)
        warnings.append(msg)
    return fields, warnings


def _compute_person_name(fields: dict) -> str | None:
    """Return computed name from firstName + lastName, or None if neither is present."""
    first = str(fields.get("firstName") or "").strip()
    last = str(fields.get("lastName") or "").strip()
    combined = f"{first} {last}".strip()
    return combined or None


def _match_caller(client: BullhornClient):
    """Who the match log records: the CorporateUser id, else the Entra sub, else None. Never raises."""
    try:
        return resolve_caller(client)["id"]
    except Exception:  # noqa: BLE001 - the log must never block a tool
        pass
    try:
        return resolve_caller_sub()
    except Exception:  # noqa: BLE001
        return None


def _run_match_check(client: BullhornClient, profile: CandidateProfile, errors: list[str] | None = None) -> dict | None:
    """The one Candidate match check (CR44), or None when it could not run (non-fatal).

    ``errors`` collects the failure text so a create path can warn about it.
    """
    # Only Bullhorn and network failures are swallowed: a bug in retrieval or
    # scoring must surface, not silently turn duplicate protection off.
    try:
        return match_candidates(client, profile, caller=_match_caller(client))
    except (AuthenticationError, BullhornAPIError, httpx.HTTPError) as exc:
        _logger.warning("Candidate match check could not run: %s", exc)
        if errors is not None:
            errors.append(str(exc))
        return None


def _log_match_outcome(client: BullhornClient, match_check_id: str | None, outcome: str, candidate_id: int | None) -> None:
    """Log an outcome under a match_check_id (D12). No id, nothing logged. Never raises."""
    if not match_check_id:
        return
    try:
        match_log.log_outcome(match_check_id, outcome, candidate_id, caller=_match_caller(client))
    except Exception as exc:  # noqa: BLE001
        _logger.warning("match log: outcome not logged: %s", exc)


def _log_create_outcome(
    client: BullhornClient, check: dict | None, match_check_id: str | None, force: bool, candidate_id: int | None,
) -> None:
    """Log a create's outcome (T43.8). force: under the passed id only (the check was skipped).

    Otherwise under the fresh check's id AND the passed id when it differs: the
    consultant saw the passed id's matches, so that is the check the outcome belongs to.
    """
    if force:
        _log_match_outcome(client, match_check_id, "created_with_force", candidate_id)
        return
    fresh = check["match_check_id"] if check else None
    _log_match_outcome(client, fresh, "created_new", candidate_id)
    if match_check_id and match_check_id != fresh:
        _log_match_outcome(client, match_check_id, "created_new", candidate_id)


def _public_check(check: dict | None) -> dict | None:
    """A match result as sent to the agent: no raw points (Q4). Log first, then call this."""
    return public_match_result(check) if check else check


def _is_guaranteed(match: dict) -> bool:
    return any(str(f).startswith("guaranteed_match:") for f in match.get("flags") or [])


def _match_summary(match: dict) -> str:
    reasons = "; ".join(b.get("reason", "") for b in match.get("breakdown") or [] if b.get("reason"))
    text = f"{match.get('name')} (Candidate {match.get('candidate_id')}) {match.get('percentage')}% {match.get('band')}"
    return f"{text}: {reasons}" if reasons else text


def _duplicate_policy(result: dict | None, hint: str) -> dict | None:
    """D9: the stop response for a create, or None when the create may go ahead.

    A high band or a guaranteed identifier gives ``duplicate_found``; otherwise any
    uncertain match gives ``possible_duplicates``. ``hint`` may hold ``{candidate_id}``
    and ``{match_check_id}`` placeholders. A deleted match alone never stops.
    """
    if not result:
        return None
    matches = result.get("matches") or []
    strong = [m for m in matches if m.get("band") == "high" or _is_guaranteed(m)]
    uncertain = [m for m in matches if m.get("band") == "uncertain"]
    if strong:
        kind, listed = "duplicate_found", strong
        intro = "This Candidate looks like one already on file"
    elif uncertain:
        kind, listed = "possible_duplicates", matches
        intro = "This Candidate may already be on file"
    else:
        return None
    check_id = result.get("match_check_id")
    top = listed[0]
    hint = hint.replace("{candidate_id}", str(top.get("candidate_id"))).replace("{match_check_id}", str(check_id))
    if len(listed) > 1:
        hint = (
            f"{len(listed)} candidates are listed; Candidate {top.get('candidate_id')} is the top match. "
            "Ask the consultant which one, if any, is this person, and use that id. " + hint
        )
    # Public view: the log was written from the original result, points stay out of responses.
    public = public_match_result(result)
    return {
        kind: True,
        "match_check_id": check_id,
        "matches": public.get("matches") or [],
        "deleted_matches": public.get("deleted_matches") or [],
        "flags": result.get("flags") or [],
        "message": f"{intro}. Nothing was created. " + " | ".join(_match_summary(m) for m in listed),
        "hint": hint,
    }


def _truncate_against_meta(metadata: BullhornMetadata, entity: str, fields: dict) -> dict:
    """Clip string field values that exceed their /meta maxLength limit.

    Non-string values and fields not in metadata are passed through unchanged.
    """
    try:
        meta_fields = {f["name"]: f for f in metadata.get_fields(entity)}
    except Exception:
        return fields

    result = {}
    for key, value in fields.items():
        if isinstance(value, str) and key in meta_fields:
            max_len = meta_fields[key].get("maxLength") or meta_fields[key].get("max_length")
            if max_len and isinstance(max_len, int) and len(value) > max_len:
                value = value[:max_len]
        result[key] = value
    return result


def _company_broad_query(company_name: str) -> str:
    """Build a broad Lucene name query for fuzzy company matching."""
    stripped = company_name.strip()
    if not stripped:
        return ""
    first_term = stripped.split()[0]
    # Acronyms like BNY need candidates such as "Bank of New York Mellon" to be
    # returned before local fuzzy scoring can identify the abbreviation match.
    if first_term.isupper() and first_term.isalpha() and 2 <= len(first_term) <= 6:
        return f"name:{first_term[0]}*"
    return f"name:{first_term}*"


# Read transport configuration at module load so FastMCP receives the right host/port.
# MCP_TRANSPORT: "stdio" (default, backward-compatible) or "http" (hosted deployment).
# PORT: HTTP listen port (default 8000). Ignored in stdio mode.
# HOST: HTTP bind address override. Defaults to 0.0.0.0 for http mode, 127.0.0.1 for stdio.
_transport_mode = os.environ.get("MCP_TRANSPORT", "stdio")
_port = int(os.environ.get("PORT", 8000))
_default_host = "0.0.0.0" if _transport_mode == "http" else "127.0.0.1"
_host = os.environ.get("HOST", _default_host)


def _build_auth() -> OIDCProxy | None:
    """Configure Entra OAuth when running in HTTP mode.

    In stdio mode, returns None — no auth required.
    In HTTP mode, all four Entra env vars must be present or the server
    refuses to start. This makes it impossible to accidentally run an
    unprotected HTTP endpoint.
    """
    if _transport_mode != "http":
        return None

    tenant_id = os.environ.get("ENTRA_TENANT_ID")
    client_id = os.environ.get("ENTRA_CLIENT_ID")
    client_secret = os.environ.get("ENTRA_CLIENT_SECRET")
    base_url = os.environ.get("MCP_BASE_URL")

    missing = [
        name for name, val in {
            "ENTRA_TENANT_ID": tenant_id,
            "ENTRA_CLIENT_ID": client_id,
            "ENTRA_CLIENT_SECRET": client_secret,
            "MCP_BASE_URL": base_url,
        }.items() if not val
    ]

    if missing:
        raise ValueError(
            f"HTTP transport requires Entra OAuth. Missing env vars: {', '.join(missing)}"
        )
    
    return OIDCProxy(
        config_url=f"https://login.microsoftonline.com/{tenant_id}/v2.0/.well-known/openid-configuration",
        client_id=client_id,
        client_secret=client_secret,
        base_url=base_url,
        required_scopes=["openid", "profile", "email"],
        forward_resource=False,
        audience=client_id,
        verify_id_token=True,
        extra_authorize_params={
            "scope": "openid profile email offline_access",
        },
    )


# Initialize MCP server
mcp = FastMCP(
    "Bullhorn CRM",
    auth=_build_auth(),
    instructions=(
        "Query and manage Bullhorn CRM data — jobs, candidates, contacts, companies, "
        "and placements. Supports field metadata resolution between API names and "
        "display labels. For any file (CV, image, email), call request_file_upload first; "
        "never pass file contents in a tool argument."
    ),
)


# CR52: the usage tools are not recorded as Chat, so an admin checking usage does
# not count as an active consultant.
_AMPLIFY_UNRECORDED_TOOLS = frozenset({"get_api_usage", "get_amplify_estimate"})


def _tool_result_failed(result: Any) -> bool:
    """True when a tool result is one of the two error forms: `ERROR: ...` text or a JSON object with an `error` key.

    Reads the first text block only. Empty or non-text content is not a failure
    and never raises. Text without `"error"` is not parsed, so most results cost
    the event loop a substring scan, not a JSON parse.
    """
    try:
        for block in getattr(result, "content", None) or []:
            text = getattr(block, "text", None)
            if getattr(block, "type", None) != "text" or not isinstance(text, str):
                continue
            if text.startswith("ERROR:"):
                return True
            if '"error"' not in text:
                return False
            try:
                data = json.loads(text)
            except ValueError:
                return False
            return isinstance(data, dict) and "error" in data
    except Exception:
        return False
    return False


class _CallContextMiddleware(Middleware):
    """Name the running tool for the usage logs (CR51) and record Chat events (CR52).

    Sync tools run in a worker thread that copies the context of the task that
    called them, so the name set here is visible to every Bullhorn request the
    tool makes. The user is not stored: it is read lazily from the access token.
    """

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        name = context.message.name
        reset = call_context.current_tool.set(name)
        try:
            try:
                result = await call_next(context)
            except Exception:
                await self._record_call(name, False)
                raise
            await self._record_call(name, not _tool_result_failed(result))
            return result
        finally:
            call_context.current_tool.reset(reset)

    @staticmethod
    async def _record_call(name: str, ok: bool) -> None:
        """Hold one Amplify Chat event and flush it off the event loop. Never raises.

        Only a registered tool name is stored (an unknown name is never kept), and
        the SQLite write runs in a worker thread so the loop never waits on it.
        """
        try:
            if name in _AMPLIFY_UNRECORDED_TOOLS or await mcp.get_tool(name) is None:
                return
            amplify_log.record_call(name, ok, write=False)
            future = asyncio.get_running_loop().run_in_executor(None, amplify_log.flush)
            future.add_done_callback(lambda f: f.cancelled() or f.exception())
        except Exception:
            return


mcp.add_middleware(_CallContextMiddleware())

# Global instances (initialized on first use)
_client: BullhornClient | None = None
_metadata: BullhornMetadata | None = None
_shortlist_status_validated: bool = False
_valid_note_actions: set[str] | None = None


def get_client() -> BullhornClient:
    """Get or create the Bullhorn API client."""
    global _client
    if _client is None:
        config = BullhornConfig.from_env()
        auth = BullhornAuth(config)
        _client = BullhornClient(auth)
    return _client


def get_metadata() -> BullhornMetadata:
    """Get or create the Bullhorn metadata resolver."""
    global _metadata
    if _metadata is None:
        _metadata = BullhornMetadata(get_client())
    return _metadata


# CR50 F2: a file's ``description`` holds its extracted text and can run to tens of
# thousands of characters. Reads return only a preview; get_file_text pages the rest.
_FILE_DESCRIPTION_PREVIEW = 500
_FILE_ROW_KEYS = ("fileAttachments", "parsedResumeFile")


def _cap_file_row(row):
    """Return ``row`` with an over-long ``description`` previewed; the row itself is never mutated."""
    if not isinstance(row, dict):
        return row
    description = row.get("description")
    if not isinstance(description, str) or len(description) <= _FILE_DESCRIPTION_PREVIEW:
        return row
    capped = dict(row)
    capped["description"] = description[:_FILE_DESCRIPTION_PREVIEW]
    capped["description_truncated"] = True
    capped["description_length"] = len(description)
    return capped


def _cap_file_rows(rows: list):
    """Cap every row of a list; return the same list object when nothing changed."""
    capped = [_cap_file_row(r) for r in rows]
    if any(new is not old for new, old in zip(capped, rows)):
        return capped
    return rows


def _cap_file_value(value):
    """Cap the value of a file key: an envelope ``{"total", "data": [...]}``, a plain list or one row."""
    if isinstance(value, list):
        return _cap_file_rows(value)
    if isinstance(value, dict):
        if isinstance(value.get("data"), list):
            rows = _cap_file_rows(value["data"])
            if rows is value["data"]:
                return value
            return {**value, "data": rows}
        return _cap_file_row(value)
    return value


def _cap_walk(node):
    if isinstance(node, list):
        items = [_cap_walk(n) for n in node]
        if any(new is not old for new, old in zip(items, node)):
            return items
        return node
    if isinstance(node, dict):
        changed = {}
        for key, value in node.items():
            new = _cap_file_value(value) if key in _FILE_ROW_KEYS else _cap_walk(value)
            if new is not value:
                changed[key] = new
        return {**node, **changed} if changed else node
    return node


def _cap_file_descriptions(data, file_rows: bool = False):
    """Preview long file descriptions in a result (CR50 F2, P2).

    Only values under the keys ``fileAttachments`` and ``parsedResumeFile`` are
    touched, at any depth. With ``file_rows=True`` the top-level rows are file rows
    too (search/query on a ``*FileAttachment`` entity). Descriptions over
    ``_FILE_DESCRIPTION_PREVIEW`` characters are cut to that length and gain
    ``description_truncated`` and ``description_length``. Anything that changes is
    copied; the input is never mutated. All other values pass through untouched.
    """
    if file_rows:
        if isinstance(data, list):
            data = _cap_file_rows(data)
        elif isinstance(data, dict) and isinstance(data.get("data"), list):
            rows = _cap_file_rows(data["data"])
            if rows is not data["data"]:
                data = {**data, "data": rows}
    return _cap_walk(data)


def _is_file_entity(entity) -> bool:
    """True for a ``*FileAttachment`` entity, whose result rows are themselves file rows."""
    return isinstance(entity, str) and entity.strip().endswith("FileAttachment")


def format_response(data: list | dict, file_rows: bool = False) -> str:
    """Format API response as readable JSON, with long file descriptions previewed (CR50 F2).

    ``file_rows`` is passed to ``_cap_file_descriptions`` (query on a ``*FileAttachment`` entity).
    """
    return json.dumps(_cap_file_descriptions(data, file_rows=file_rows), indent=2, default=str)


def _iso_to_epoch_ms(date_str: str) -> int:
    """Convert an ISO-8601 date string (YYYY-MM-DD) to UTC midnight epoch milliseconds.

    Args:
        date_str: Date in YYYY-MM-DD format

    Returns:
        Epoch milliseconds (int) representing UTC midnight on that date

    Raises:
        ValueError: If the string cannot be parsed as YYYY-MM-DD
    """
    from datetime import datetime, timezone
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


# CR49: JobOrder.startDate is date-only. The Bullhorn UI stores the picked date
# as midnight America/New_York (04:00 UTC in summer, 05:00 in winter); a value
# sent as midnight UTC shows a day early in the UI. "Today" and the calendar day
# of a timestamp are read in the consultants' zone (Ireland), because the UI uses
# the consultant's date, not New York's. Fixed constants (owner, CR49 Q2); built
# at import, which is safe because tzdata is a declared dependency (CR49 Q3).
_BULLHORN_DATE_TZ = ZoneInfo("America/New_York")
_CONSULTANT_TZ = ZoneInfo("Europe/Dublin")
_ISO_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# A believable job start date. Rejects epoch seconds and other non-millisecond
# numbers (they land in January 1970) and typo years such as 0202.
_START_DATE_MIN_YEAR = 1980
_START_DATE_MAX_YEAR = 2100
_HINT_CREATE = "Pass the date as YYYY-MM-DD, or leave it out for today."
_HINT_UPDATE = (
    "Pass the date as YYYY-MM-DD; an empty value sets today. "
    "Leaving startDate out keeps the job's current start date."
)
_HINT_ENV_DEFAULT = (
    "The startDate in the server's BULLHORN_JOBORDER_DEFAULTS is invalid; "
    "ask the administrator to fix it, or pass startDate as YYYY-MM-DD."
)


def _now_utc() -> datetime:
    """Current time in UTC. A seam so tests can freeze "today" (CR49 P2)."""
    return datetime.now(timezone.utc)


def _job_start_date_ms(value: Any, *, now: datetime | None = None) -> int:
    """Return epoch ms for midnight New York on the intended JobOrder start date.

    - None or "": today's date in Europe/Dublin.
    - "YYYY-MM-DD" (exactly): that date.
    - int/float epoch ms (not bool): the calendar day in Europe/Dublin. This
      reads every encoding seen on the tenant as the intended date (midnight
      UTC, midnight or noon New York, midnight Dublin), and a correct value
      comes back unchanged, so reading a job and writing its date back is safe.

    Raises:
        ValueError: for any other value, including dates that cannot exist,
            numbers that cannot become a date (NaN, infinity, out of range),
            and dates outside 1980-2100 (e.g. epoch seconds, year 0202).
    """
    if value is None or value == "":
        day = (now or _now_utc()).astimezone(_CONSULTANT_TZ).date()
    elif isinstance(value, str):
        if not _ISO_DATE_RE.fullmatch(value):
            raise ValueError(f"Start date {value!r} is not a YYYY-MM-DD date.")
        try:
            day = datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"Start date {value!r} is not a real date.") from None
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        try:
            day = datetime.fromtimestamp(value / 1000, tz=_CONSULTANT_TZ).date()
        except (OverflowError, OSError, ValueError):
            raise ValueError(f"Start date {value!r} is not a valid epoch-millisecond timestamp.") from None
    else:
        raise ValueError(f"Start date must be a YYYY-MM-DD string or epoch milliseconds, not {type(value).__name__}.")
    if not _START_DATE_MIN_YEAR <= day.year <= _START_DATE_MAX_YEAR:
        msg = f"Start date {value!r} is {day.isoformat()}, outside {_START_DATE_MIN_YEAR}-{_START_DATE_MAX_YEAR}."
        if not isinstance(value, str):
            msg += " Numbers must be epoch milliseconds, not seconds."
        raise ValueError(msg)
    midnight = datetime(day.year, day.month, day.day, tzinfo=_BULLHORN_DATE_TZ)
    return int(midnight.timestamp() * 1000)


def _invalid_start_date_error(e: ValueError, hint: str) -> str:
    return format_response({
        "error": "invalid_start_date",
        "message": str(e),
        "hint": hint,
    })


def _paginate_envelope(meta: dict, start: int, count: int) -> dict:
    """Build the user-facing pagination envelope from a *_with_meta client result."""
    total = meta.get("total")
    data = meta["data"]
    returned = len(data)
    if total is None:
        has_more = returned == count
        next_start = start + returned if has_more else None
    else:
        has_more = (start + returned) < total
        next_start = start + returned if has_more else None
    return {
        "data": data,
        "pagination": {
            "total": total,
            "start": start,
            "count": returned,
            "has_more": has_more,
            "next_start": next_start,
        },
    }


def _note_action_clause(note_action: str) -> tuple[str | None, dict | None]:
    """Build the nested Lucene clause filtering a parent entity by note action.

    Note fields are reachable as nested fields on the parent entity's index
    (``notes.action``), which returns PARENT records rather than notes. The value
    must be double-quoted or a multi-word action silently matches nothing, so the
    quoting is done here rather than left to the caller.

    Validation is best-effort: when the Note.action picklist is unavailable the
    clause is still built, because blocking a working search on a failed metadata
    call would turn a degraded server into an unusable one.

    Args:
        note_action: A Note.action picklist value, e.g. "BD Call".

    Returns:
        ``(clause, None)`` on success, or ``(None, error_dict)`` if the value is
        rejected.
    """
    value = note_action.strip()
    if not value:
        return None, {
            "error": "invalid_note_action",
            "message": "note_action must be a non-empty Note action value.",
        }
    if '"' in value or "'" in value:
        return None, {
            "error": "invalid_note_action",
            "message": (
                "note_action must not contain quote characters. Pass the bare "
                'action value, e.g. note_action="BD Call".'
            ),
        }

    valid_actions = _load_valid_note_actions(get_metadata())
    if valid_actions is not None:
        # Lucene matches note actions case-insensitively, so accept any casing
        # and normalise to the picklist's own spelling.
        by_lower = {a.lower(): a for a in valid_actions}
        if value.lower() not in by_lower:
            return None, {
                "error": "invalid_note_action",
                "message": (
                    f"'{value}' is not a valid Note action for this Bullhorn instance."
                ),
                "valid_actions": sorted(valid_actions),
            }
        value = by_lower[value.lower()]

    return f'notes.action:"{value}"', None


def _and_clause(search_query: str, clause: str) -> str:
    """AND a clause onto a Lucene query, parenthesising the existing query."""
    return f"({search_query}) AND {clause}" if search_query else clause


@mcp.tool()
def list_jobs(
    query: str | None = None,
    status: str | None = None,
    note_action: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """List and filter job orders from Bullhorn CRM.

    Filtering by note fields: note fields are searchable as nested fields on this
    entity's own index, which is the reliable way to answer "which jobs have a note
    like X". Results are PARENT records, deduplicated, never notes — a job with
    three "BD Call" notes is returned once, so the total is a job count, not a note
    count; for the notes themselves use get_notes_for_entity. Prefer the
    note_action parameter, which validates the value and quotes it. In a raw query,
    multi-word values MUST be double-quoted: notes.action:"BD Call" matches,
    notes.action:BD Call matches nothing. Verified paths: notes.action,
    notes.comments, notes.dateAdded (range style [20260721000000 TO 20260729000000]),
    notes.commentingPerson.id. notes.isDeleted is unsupported and matches nothing;
    the top-level isDeleted filter on the job itself still applies.

    Args:
        query: Lucene search query (e.g., "title:Engineer AND isOpen:1")
        status: Filter by job status
        note_action: Return only jobs carrying at least one note with this action
            (e.g. "BD Call"). Validated against the live Note.action picklist.
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset — index of the first record to return (default 0).
               Use with limit to page through results: start=0 limit=500 for page 1,
               start=500 limit=500 for page 2, etc.
        fields: Comma-separated fields to return

    Returns:
        JSON object with ``data`` (array of job orders) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - list_jobs() - Get recent jobs
        - list_jobs(query="isOpen:1") - Get open jobs
        - list_jobs(query="title:Software AND employmentType:Direct Hire", limit=10)
        - list_jobs(status="Accepting Candidates")
        - list_jobs(note_action="BD Call", status="Accepting Candidates")
        - list_jobs(limit=500, start=500) - Get records 501-1000
    """
    try:
        client = get_client()

        # Build search query
        search_query = query or ""
        if status:
            search_query = _and_clause(search_query, f'status:"{status}"')
        if note_action:
            clause, err = _note_action_clause(note_action)
            if err:
                return format_response(err)
            search_query = _and_clause(search_query, clause)

        meta = client.search_with_meta(
            entity="JobOrder",
            query=search_query,
            fields=fields,
            count=limit,
            start=start,
            sort="-dateAdded",
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def list_candidates(
    query: str | None = None,
    status: str | None = None,
    note_action: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """List and filter candidates from Bullhorn CRM.

    Filtering by note fields: note fields are searchable as nested fields on this
    entity's own index, which is the reliable way to answer "which candidates have
    a note like X". Results are PARENT records, deduplicated, never notes — a
    candidate with three "Agent added" notes is returned once, so the total is a
    candidate count, not a note count; for the notes themselves use
    get_notes_for_entity. Prefer the note_action parameter, which validates the
    value and quotes it. In a raw query, multi-word values MUST be double-quoted:
    notes.action:"Agent added" matches, notes.action:Agent added matches nothing.
    Verified paths: notes.action, notes.comments, notes.dateAdded (range style
    [20260721000000 TO 20260729000000]), notes.commentingPerson.id.
    notes.isDeleted is unsupported and matches nothing; the top-level isDeleted
    filter on the candidate itself still applies.

    Args:
        query: Lucene search query (e.g., "lastName:Smith" or "skillSet:Python")
        status: Filter by candidate status
        note_action: Return only candidates carrying at least one note with this
            action (e.g. "BD Call"). Validated against the live Note.action picklist.
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset — index of the first record to return (default 0).
               Use with limit to page through results: start=0 limit=500 for page 1,
               start=500 limit=500 for page 2, etc.
        fields: Comma-separated fields to return

    Returns:
        JSON object with ``data`` (array of candidates) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - list_candidates() - Get recent candidates
        - list_candidates(query="skillSet:Python") - Find Python developers
        - list_candidates(query="lastName:Smith AND status:Active")
        - list_candidates(status="Active", limit=50)
        - list_candidates(note_action="Agent added", status="Active")
        - list_candidates(limit=500, start=500) - Get records 501-1000
    """
    try:
        client = get_client()

        # Build search query
        search_query = query or ""
        if status:
            search_query = _and_clause(search_query, f'status:"{status}"')
        if note_action:
            clause, err = _note_action_clause(note_action)
            if err:
                return format_response(err)
            search_query = _and_clause(search_query, clause)

        meta = client.search_with_meta(
            entity="Candidate",
            query=search_query,
            fields=fields,
            count=limit,
            start=start,
            sort="-dateAdded",
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def list_contacts(
    query: str | None = None,
    status: str | None = None,
    note_action: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """List and filter client contacts from Bullhorn CRM.

    Filtering by note fields: note fields are searchable as nested fields on this
    entity's own index, which is the reliable way to answer "which contacts have a
    note like X". Results are PARENT records, deduplicated, never notes — a contact
    with three "BD Call" notes is returned once, so the total is a contact count,
    not a note count; for the notes themselves use get_notes_for_entity. Prefer the
    note_action parameter, which validates the value and quotes it. In a raw query,
    multi-word values MUST be double-quoted: notes.action:"BD Call" matches,
    notes.action:BD Call matches nothing. Verified paths: notes.action,
    notes.comments, notes.dateAdded (range style [20260721000000 TO 20260729000000]),
    notes.commentingPerson.id. notes.isDeleted is unsupported and matches nothing;
    the top-level isDeleted filter on the contact itself still applies.

    Args:
        query: Lucene search query (e.g., "lastName:Smith" or "occupation:Manager")
        status: Filter by contact status (e.g., "Active")
        note_action: Return only contacts carrying at least one note with this
            action (e.g. "BD Call"). Validated against the live Note.action picklist.
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset — index of the first record to return (default 0).
               Use with limit to page through results: start=0 limit=500 for page 1,
               start=500 limit=500 for page 2, etc.
        fields: Comma-separated fields to return

    Returns:
        JSON object with ``data`` (array of client contacts) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - list_contacts() - Get recent contacts
        - list_contacts(query="lastName:Smith") - Find contacts named Smith
        - list_contacts(query="occupation:Manager AND clientCorporation.name:Acme")
        - list_contacts(status="Active", limit=50)
        - list_contacts(note_action="BD Call", status="Active") - Contacts with a BD Call note
        - list_contacts(limit=500, start=500) - Get records 501-1000
    """
    try:
        client = get_client()

        # Build search query
        search_query = query or ""
        if status:
            search_query = _and_clause(search_query, f'status:"{status}"')
        if note_action:
            clause, err = _note_action_clause(note_action)
            if err:
                return format_response(err)
            search_query = _and_clause(search_query, clause)

        meta = client.search_with_meta(
            entity="ClientContact",
            query=search_query,
            fields=fields,
            count=limit,
            start=start,
            sort="-dateAdded",
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def list_companies(
    query: str | None = None,
    status: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """List and filter client companies from Bullhorn CRM.

    Args:
        query: Lucene search query (e.g., "name:Acme*" or "phone:555*")
        status: Filter by company status (e.g., "Active")
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset — index of the first record to return (default 0).
               Use with limit to page through results: start=0 limit=500 for page 1,
               start=500 limit=500 for page 2, etc.
        fields: Comma-separated fields to return

    Returns:
        JSON object with ``data`` (array of client companies) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - list_companies() - Get recent companies
        - list_companies(query="name:Acme*") - Find companies starting with Acme
        - list_companies(status="Active", limit=50)
        - list_companies(limit=500, start=500) - Get records 501-1000
    """
    try:
        client = get_client()

        # Build search query
        search_query = query or ""
        if status:
            search_query = f"({search_query}) AND status:\"{status}\"" if search_query else f"status:\"{status}\""

        meta = client.search_with_meta(
            entity="ClientCorporation",
            query=search_query,
            fields=fields,
            count=limit,
            start=start,
            sort="-dateAdded",
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


# Default field sets for list_placements.
# Mirrors DEFAULT_FIELDS["Placement"] in client.py — kept in sync deliberately.
_PLACEMENT_DEFAULT_FIELDS = DEFAULT_FIELDS["Placement"]
_PCR_DEFAULT_FIELDS = (
    "id,requestType,requestStatus,status,dateBegin,dateEnd,requestCustomDate1,dateAdded,"
    "placement(id,status,dateBegin,dateEnd,"
    "candidate(id,name),jobOrder(id,title),clientCorporation(id,name))"
)


@mcp.tool()
def list_placements(
    record_type: str = "new",
    since: str | None = None,
    until: str | None = None,
    status: str | None = None,
    query: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
    order_by: str | None = None,
) -> str:
    """List placements and/or contract extensions from Bullhorn CRM.

    This tool handles two distinct start-event types that must never be
    combined, because they live in different entities and use different date
    fields:

    | record_type   | Entity                 | "Start" date field   |
    |---------------|------------------------|----------------------|
    | "new"         | Placement              | dateBegin            |
    | "extensions"  | PlacementChangeRequest | requestCustomDate1   |

    Use ``since``/``until`` to filter by that start date.  Placement 10982
    is a good example: its ``dateBegin`` is Jun 2023 (the original start),
    but it has 34 Contract Extension change requests each with their own
    ``requestCustomDate1`` stepping forward monthly.  Querying
    ``record_type="new", since="2024-01-01"`` correctly excludes it;
    ``record_type="extensions", since="2024-01-01"`` returns its recent
    extensions.

    Args:
        record_type: Which start events to return.
            "new"        -- new Placement starts (Placement.dateBegin).
            "extensions" -- Contract Extension events
                           (PlacementChangeRequest.requestCustomDate1).
            "both"       -- both, returned as separate top-level keys
                           "new" and "extensions"; never merged.
        since: ISO-8601 date lower bound (YYYY-MM-DD, inclusive) applied to
            the start date field for the chosen record_type.
        until: ISO-8601 date upper bound (YYYY-MM-DD, inclusive) applied to
            the start date field.
        status: Filter by Placement.status (e.g. "Approved"). Applies to
            "new" only; ignored for "extensions".
        query: Optional extra raw SQL WHERE fragment appended to the
            generated clause (e.g. "employmentType='Daily Rate'").
        limit: Maximum records per type (1-500, default 20).
        start: Pagination offset.  When record_type="both", applies
            independently to each type.
        fields: Comma-separated fields to return.  Overrides the default
            field set for the chosen type(s).
        order_by: Sort field.  Defaults to "-dateBegin" for "new" and
            "-requestCustomDate1" for "extensions".

    Returns:
        For "new" or "extensions": JSON object with ``data`` (rows tagged
        with ``record_type``) and ``pagination``
        (total, start, count, has_more, next_start).
        For "both": JSON object with top-level keys "new" and "extensions",
        each containing a full data+pagination envelope.

    Examples:
        - list_placements()
          -- recent new placements
        - list_placements(record_type="new", since="2025-01-01")
          -- placements that genuinely started in 2025 (extensions excluded)
        - list_placements(record_type="extensions", since="2025-01-01")
          -- Contract Extensions with a start date in 2025
        - list_placements(record_type="both", since="2024-06-01", until="2025-06-17")
          -- both new placements and extensions that started in the period
        - list_placements(record_type="new", status="Approved", limit=50)
        - list_placements(limit=500, start=500)
          -- page 2 of new placements
    """
    _VALID_RECORD_TYPES = {"new", "extensions", "both"}
    if record_type not in _VALID_RECORD_TYPES:
        return format_response({
            "error": "invalid_record_type",
            "message": (
                f"record_type must be one of: {', '.join(sorted(_VALID_RECORD_TYPES))}. "
                f"Got: {record_type!r}"
            ),
        })

    # Parse since/until to epoch ms.
    since_ms: int | None = None
    until_ms: int | None = None
    if since is not None:
        try:
            since_ms = _iso_to_epoch_ms(since)
        except ValueError:
            return format_response({
                "error": "invalid_date",
                "message": f"since must be YYYY-MM-DD. Got: {since!r}",
            })
    if until is not None:
        try:
            # Include the full until day: add 86400000 ms (one day) to midnight.
            until_ms = _iso_to_epoch_ms(until) + 86_400_000
        except ValueError:
            return format_response({
                "error": "invalid_date",
                "message": f"until must be YYYY-MM-DD. Got: {until!r}",
            })
    if status is not None and "'" in status:
        return format_response({
            "error": "invalid_status",
            "message": f"status must not contain single quotes. Got: {status!r}",
        })

    try:
        client = get_client()

        def _build_placement_where() -> str:
            clauses = []
            if since_ms is not None:
                clauses.append(f"dateBegin >= {since_ms}")
            if until_ms is not None:
                clauses.append(f"dateBegin < {until_ms}")
            if status is not None:
                clauses.append(f"status='{status}'")
            if query:
                clauses.append(f"({query})")
            return " AND ".join(clauses) if clauses else "id IS NOT NULL"

        def _build_pcr_where() -> str:
            clauses = ["requestType='Contract Extension'"]
            if since_ms is not None:
                clauses.append(f"requestCustomDate1 >= {since_ms}")
            if until_ms is not None:
                clauses.append(f"requestCustomDate1 < {until_ms}")
            if query:
                clauses.append(f"({query})")
            return " AND ".join(clauses)

        def _fetch_new() -> dict:
            eff_order = order_by or "-dateBegin"
            eff_fields = fields or _PLACEMENT_DEFAULT_FIELDS
            meta = client.query_with_meta(
                entity="Placement",
                where=_build_placement_where(),
                fields=eff_fields,
                count=limit,
                start=start,
                order_by=eff_order,
            )
            for row in meta["data"]:
                row["record_type"] = "new"
            return _paginate_envelope(meta, start, limit)

        def _fetch_extensions() -> dict:
            eff_order = order_by or "-requestCustomDate1"
            eff_fields = fields or _PCR_DEFAULT_FIELDS
            meta = client.query_with_meta(
                entity="PlacementChangeRequest",
                where=_build_pcr_where(),
                fields=eff_fields,
                count=limit,
                start=start,
                order_by=eff_order,
            )
            for row in meta["data"]:
                row["record_type"] = "extension"
            return _paginate_envelope(meta, start, limit)

        if record_type == "new":
            return format_response(_fetch_new())
        if record_type == "extensions":
            return format_response(_fetch_extensions())
        # both
        return format_response({
            "new": _fetch_new(),
            "extensions": _fetch_extensions(),
        })

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_job(job_id: int, fields: str | None = None) -> str:
    """Get details for a specific job order by ID.

    Args:
        job_id: The JobOrder ID
        fields: Comma-separated fields to return (default: all common fields)

    Returns:
        JSON object with job details.

    Note on notes: the JobOrder record's notes association returns IDs only unless
    expanded as notes(id,action,comments,...) in fields. For any non-trivial notes
    read, use get_notes_for_entity("JobOrder", job_id) instead.
    """
    try:
        client = get_client()
        result = client.get(entity="JobOrder", entity_id=job_id, fields=fields)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_candidate(candidate_id: int, fields: str | None = None) -> str:
    """Get details for a specific candidate by ID.

    Args:
        candidate_id: The Candidate ID
        fields: Comma-separated fields to return (default: all common fields)

    Returns:
        JSON object with candidate details.

    Note on notes: the Candidate record's notes association returns IDs only unless
    expanded as notes(id,action,comments,...) in fields. For any non-trivial notes
    read, use get_notes_for_entity("Candidate", candidate_id) instead.
    """
    try:
        client = get_client()
        result = client.get(entity="Candidate", entity_id=candidate_id, fields=fields)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_company(company_id: int, fields: str | None = None) -> str:
    """Get details for a specific client company (ClientCorporation) by ID.

    Args:
        company_id: The ClientCorporation ID
        fields: Comma-separated fields to return (default: id,name,status,phone,address,dateAdded)

    Returns:
        JSON object with company details.

    Note on notes: use get_notes_for_entity("ClientCorporation", company_id) for company notes.
    """
    try:
        client = get_client()
        result = client.get(entity="ClientCorporation", entity_id=company_id, fields=fields)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_contact(contact_id: int, fields: str | None = None) -> str:
    """Get details for a specific client contact by ID.

    Args:
        contact_id: The ClientContact ID
        fields: Comma-separated fields to return
                (default: id,firstName,lastName,name,email,phone,occupation,
                 status,clientCorporation,owner,dateAdded)

    Returns:
        JSON object with contact details.

    Note on notes: use get_notes_for_entity("ClientContact", contact_id) for contact notes.
    """
    try:
        client = get_client()
        result = client.get(entity="ClientContact", entity_id=contact_id, fields=fields)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def list_tearsheets(
    name: str | None = None,
    owner_id: int | None = None,
    where: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """List tearsheets (hotlists) from Bullhorn, newest first.

    Tearsheet is not a Lucene /search entity, so filter with name, owner_id or a
    SQL-style where clause (e.g. "isPrivate=false"); filters combine with AND.
    With no filter, all tearsheets are listed. Example: list_tearsheets(name="CFO")
    returns tearsheets whose name contains CFO, in any case.

    Args:
        name: Case-insensitive substring of the tearsheet name
        owner_id: CorporateUser ID of the tearsheet owner
        where: Extra SQL-style WHERE clause, e.g. "isPrivate=false"
        limit: Maximum number of results (1-500, default 20; above 500 is capped)
        start: Pagination offset (default 0)
        fields: Comma-separated fields to return
                (default: id,name,description,owner,dateAdded)

    Returns:
        JSON object with ``data`` (array of tearsheets) and ``pagination``.
    """
    if name is not None and "'" in name:
        return format_response({
            "error": "invalid_name",
            "message": f"name must not contain single quotes. Got: {name!r}",
        })
    if limit < 1:
        return format_response({
            "error": "invalid_limit",
            "message": f"limit must be between 1 and 500. Got: {limit}",
        })
    # The client caps count at 500 and /query returns total: null, so has_more
    # must be judged against the capped page size or a larger limit looks final.
    limit = min(limit, 500)

    clauses = []
    if name:
        # /query has no LIKE ESCAPE; brackets make [, % and _ literal (checked live).
        literal = name.replace("[", "[[]").replace("%", "[%]").replace("_", "[_]")
        clauses.append(f"name LIKE '%{literal}%'")
    if owner_id is not None:
        clauses.append(f"owner.id={owner_id}")
    if where and where.strip():
        clauses.append(f"({where.strip()})")

    try:
        client = get_client()
        # /search/Tearsheet does not exist ("Unknown search entity"), so this
        # goes through /query, which needs a where clause: id>0 lists them all.
        meta = client.query_with_meta(
            entity="Tearsheet",
            where=" AND ".join(clauses) or "id>0",
            fields=fields,
            count=limit,
            start=start,
            order_by="-dateAdded",
        )
        return format_response(_paginate_envelope(meta, start, limit))
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_tearsheet(
    tearsheet_id: int,
    candidate_limit: int = 200,
    candidate_fields: str | None = None,
) -> str:
    """Get a tearsheet and its candidate members by ID.

    Args:
        tearsheet_id: The Tearsheet ID
        candidate_limit: Maximum number of candidate members to return (default 200)
        candidate_fields: Comma-separated fields to return for each candidate
                          (default: id,firstName,lastName,email,occupation,status)

    Returns:
        JSON object with tearsheet metadata and a ``candidates`` key containing
        ``data`` (array of candidates) and ``pagination``.
    """
    try:
        client = get_client()
        default_candidate_fields = "id,firstName,lastName,email,occupation,status"

        tearsheet = client.get("Tearsheet", tearsheet_id)
        members_meta = client.get_association_with_meta(
            entity="Tearsheet",
            entity_id=tearsheet_id,
            association="candidates",
            fields=candidate_fields or default_candidate_fields,
            count=candidate_limit,
            start=0,
        )
        tearsheet["candidates"] = _paginate_envelope(members_meta, 0, candidate_limit)
        return format_response(tearsheet)
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_tearsheet(
    name: str,
    description: str | None = None,
    owner: int | None = None,
) -> str:
    """Create a new tearsheet (hotlist) in Bullhorn.

    Args:
        name: Name of the tearsheet
        description: Optional description
        owner: Bullhorn CorporateUser ID to assign as owner.
               If omitted, the authenticated user is resolved automatically.

    Returns:
        JSON object with changedEntityId, changeType, and the created tearsheet record.
    """
    try:
        client = get_client()
        payload: dict[str, Any] = {"name": name}
        if description:
            payload["description"] = description

        if owner is not None:
            payload["owner"] = {"id": owner}
        else:
            try:
                caller = resolve_caller(client)
                payload["owner"] = {"id": caller["id"]}
            except IdentityResolutionError:
                return format_response({
                    "error": "identity_resolution_failed",
                    "message": "Could not resolve authenticated user to a Bullhorn CorporateUser. Provide owner explicitly.",
                })

        result = client.create("Tearsheet", payload)
        return format_response(result)
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def add_to_tearsheet(tearsheet_id: int, candidate_ids: list[int]) -> str:
    """Add one or more candidates to a tearsheet.

    Args:
        tearsheet_id: The Tearsheet ID
        candidate_ids: List of Candidate IDs to add

    Returns:
        JSON object confirming the operation and listing the added candidate IDs.

    Examples:
        - add_to_tearsheet(tearsheet_id=55, candidate_ids=[101, 102, 103])
    """
    if not candidate_ids:
        return format_response({
            "error": "invalid_argument",
            "message": "candidate_ids must be a non-empty list.",
        })
    try:
        client = get_client()
        client.add_association("Tearsheet", tearsheet_id, "candidates", candidate_ids)
        return format_response({
            "tearsheet_id": tearsheet_id,
            "added": candidate_ids,
            "count": len(candidate_ids),
        })
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def remove_from_tearsheet(tearsheet_id: int, candidate_ids: list[int]) -> str:
    """Remove one or more candidates from a tearsheet.

    Args:
        tearsheet_id: The Tearsheet ID
        candidate_ids: List of Candidate IDs to remove

    Returns:
        JSON object confirming the operation and listing the removed candidate IDs.

    Examples:
        - remove_from_tearsheet(tearsheet_id=55, candidate_ids=[101, 102])
    """
    if not candidate_ids:
        return format_response({
            "error": "invalid_argument",
            "message": "candidate_ids must be a non-empty list.",
        })
    try:
        client = get_client()
        client.remove_association("Tearsheet", tearsheet_id, "candidates", candidate_ids)
        return format_response({
            "tearsheet_id": tearsheet_id,
            "removed": candidate_ids,
            "count": len(candidate_ids),
        })
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_job_submissions(
    job_id: int,
    status: str | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """Get all candidate submissions (pipeline) for a specific job.

    Args:
        job_id: The JobOrder ID to fetch submissions for
        status: Filter by submission status (e.g., "Shortlisted", "Interviewing",
                "Offered", "Placed"). Omit to return all statuses.
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset (default 0). Use with limit to page through results.
        fields: Comma-separated fields to return
                (default: id,candidate(id,firstName,lastName,email),
                 status,dateAdded,sendingUser(id,name))

    Returns:
        JSON object with ``data`` (array of job submissions) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - get_job_submissions(job_id=12345) — All submissions for job 12345
        - get_job_submissions(job_id=12345, status="Shortlisted") — Shortlisted only
        - get_job_submissions(job_id=12345, limit=50, start=0) — First 50 results
    """
    if status is not None and "'" in status:
        return format_response({
            "error": "invalid_status",
            "message": f"status must not contain single quotes. Got: {status!r}",
        })

    try:
        client = get_client()

        where = f"jobOrder.id={job_id}"
        if status:
            where += f" AND status='{status}'"

        default_fields = "id,candidate(id,firstName,lastName,email),status,dateAdded,sendingUser(id,name)"
        meta = client.query_with_meta(
            entity="JobSubmission",
            where=where,
            fields=fields or default_fields,
            count=limit,
            start=start,
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


_ENTITY_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,99}")


def _entity_name_error(entity: object) -> str | None:
    """Return an invalid_entity response unless entity has the shape of a Bullhorn entity name."""
    if isinstance(entity, str) and _ENTITY_NAME.fullmatch(entity):
        return None
    return format_response({
        "error": "invalid_entity",
        "message": (
            "entity must be a Bullhorn entity name: a letter, then letters, digits or "
            'underscores, at most 100 characters, e.g. "Candidate".'
        ),
        "hint": "Use the exact Bullhorn name, such as Candidate, ClientContact or JobOrder.",
    })


@mcp.tool()
def search_entities(
    entity: str,
    query: str,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """Search any Bullhorn entity type using Lucene query syntax.

    Soft-deleted records (isDeleted=true) are excluded by default.

    Filtering by note fields (Candidate, ClientContact, JobOrder): note fields are
    searchable as nested fields on the PARENT entity's index and return parent
    records, deduplicated, never notes. This is the reliable way to answer "which
    records have a note like X", and it combines freely with parent filters:
    search_entities(entity="ClientContact", query='notes.action:"BD Call" AND status:Active').
    Multi-word values MUST be double-quoted: notes.action:"BD Call" matches,
    notes.action:BD Call matches nothing at all. Verified paths: notes.action,
    notes.comments, notes.dateAdded (range style [20260721000000 TO 20260729000000]),
    notes.commentingPerson.id. notes.isDeleted is unsupported and matches nothing.
    The list_contacts / list_candidates / list_jobs tools expose this as a
    validated note_action parameter, which is easier to get right.

    On entity="Note": /search/Note returns no documents for any query on this
    account, so it cannot be used to find notes, and filtering by subject-entity ID
    (e.g. personReference.id:N) is unreliable regardless. When that is detected the
    response carries a ``warnings`` key and the empty ``data`` says nothing about
    whether matching notes exist. Use get_notes_for_entity for a single record's
    notes, or the nested pattern above to find records.

    Args:
        entity: Entity type (JobOrder, Candidate, Placement, ClientCorporation, ClientContact, etc.)
        query: Lucene search query
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset — index of the first record to return (default 0).
               Use with limit to page through results: start=0 limit=500 for page 1,
               start=500 limit=500 for page 2, etc.
        fields: Comma-separated fields to return

    Returns:
        JSON object with ``data`` (array of matching entities) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - search_entities(entity="Placement", query="status:Approved")
        - search_entities(entity="ClientCorporation", query="name:Acme*")
        - search_entities(entity="JobSubmission", query="jobOrder.id:12345")
        - search_entities(entity="Candidate", query="status:Active", limit=500, start=500)

    For the full field list of any entity, call get_entity_fields(entity="<Entity>").
    """
    if (name_error := _entity_name_error(entity)) is not None:
        return name_error
    try:
        client = get_client()

        meta = client.search_with_meta(
            entity=entity,
            query=query,
            fields=fields,
            count=limit,
            start=start,
        )

        envelope = _paginate_envelope(meta, start, limit)

        # entity="Note" reaches the same /search/Note route as search_notes'
        # Lucene branch, so an empty result here is ambiguous in exactly the same
        # way: either "no matches" or "this route returns no documents at all".
        # Probe once so the route is never rendered as a factual answer about the
        # caller's data.
        if (
            (entity or "").strip().lower() == "note"
            and not envelope["data"]
            and not envelope["pagination"]["total"]
            and client.note_search_returns_results() is False
        ):
            envelope["warnings"] = [_NOTE_INDEX_EMPTY_WARNING]

        # No file_rows here: /search/*FileAttachment does not exist (400 "Unknown
        # search entity", checked live 2026-11-25), so only nested file keys are capped.
        return format_response(envelope)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def query_entities(
    entity: str,
    where: str,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
    order_by: str | None = None,
) -> str:
    """Query Bullhorn entities using SQL-like WHERE syntax.

    Soft-deleted records (isDeleted=true) are excluded by default.

    Args:
        entity: Entity type (JobOrder, Candidate, etc.)
        where: WHERE clause (e.g., "salary > 100000 AND status='Active'")
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset — index of the first record to return (default 0).
               Use with limit to page through results: start=0 limit=500 for page 1,
               start=500 limit=500 for page 2, etc.
        fields: Comma-separated fields to return
        order_by: Sort order (e.g., "-dateAdded" for newest first)

    Returns:
        JSON object with ``data`` (array of matching entities) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        When ``has_more`` is true, call again with ``start=<next_start>``
        to fetch the next page.

    Examples:
        - query_entities(entity="JobOrder", where="salary > 100000")
        - query_entities(entity="Candidate", where="status='Active'", order_by="-dateAdded")
        - query_entities(entity="Placement", where="status='Approved'", limit=500, start=500)

    Note: entity="Note" is not supported — Bullhorn does not expose /query/Note.
    Use get_notes_for_entity for record-scoped reads or search_notes for full-text search.

    For the full field list of any entity, call get_entity_fields(entity="<Entity>").
    """
    if (name_error := _entity_name_error(entity)) is not None:
        return name_error
    if entity == "Note":
        return format_response({
            "error": "entity_not_queryable",
            "message": (
                "Note does not support /query in Bullhorn. "
                "Use get_notes_for_entity(entity, entity_id) to fetch all notes on a record, "
                "or search_notes(query) to search note content by keyword."
            ),
        })

    try:
        client = get_client()

        meta = client.query_with_meta(
            entity=entity,
            where=where,
            fields=fields,
            count=limit,
            start=start,
            order_by=order_by,
        )

        return format_response(_paginate_envelope(meta, start, limit), file_rows=_is_file_entity(entity))

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def search_emails(
    person_id: int,
    user: str | dict | None = None,
    since: str | None = None,
    until: str | None = None,
    subject_contains: str | None = None,
    include_body: bool = False,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """Search Bullhorn email messages (UserMessage) for a person's mailbox.

    Returns emails sent to or from a Candidate or ClientContact, optionally
    filtered to those that also involve a specific recruiter (CorporateUser),
    a date range, or a subject substring. Sorted most-recent-first by
    smtpReceiveDate.

    Args:
        person_id: ID of the Candidate or ClientContact whose mailbox to
            search. CorporateUser ids are not accepted here — to filter by
            recruiter, put them on the ``user`` argument instead. Resolve
            names to ids first via list_candidates / list_contacts /
            search_entities.
        user: Optional CorporateUser filter. Accepts {"id": N} or a name
            string (resolved via /query/CorporateUser). If a name matches
            multiple users, returns disambiguation JSON instead of running
            the search. If omitted, defaults to the authenticated user when
            running in HTTP/Entra mode; otherwise no user filter is applied.
        since: ISO-8601 date lower bound on smtpSendDate (e.g., "2024-01-01").
        until: ISO-8601 date upper bound on smtpSendDate.
        subject_contains: Substring to match in subject. Caller is
            responsible for any Lucene escaping.
        include_body: If True, also returns the email body in the
            ``comments`` field (HTML, can be large). Off by default to keep
            responses small for bulk searches.
        limit: Maximum number of results (1-500, default 20).
        start: Pagination offset — index of the first record to return (default 0).
        fields: Override the default field selection.

    Returns:
        JSON object with ``data`` (array of UserMessage records) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        Each record's nested sender and recipients carry an auto-populated
        ``_subtype`` of "Candidate", "ClientContact", or "CorporateUser".
        Attachments are listed in ``messageFiles`` as metadata only — content
        download is not yet supported (pending Bullhorn support resolution).
        When ``has_more`` is true, call again with ``start=<next_start>`` for the
        next page.

    Examples:
        - search_emails(person_id=34389, limit=10)
        - search_emails(person_id=34389, user="Andrew Wynne", since="2020-01-01")
        - search_emails(person_id=34389, user={"id": 24}, include_body=True, limit=5)
    """
    try:
        client = get_client()

        # Resolve user filter to a CorporateUser id (or skip).
        user_id: int | None = None
        if user is not None:
            owner_result = client.resolve_owner(user)
            if isinstance(owner_result, list):
                return format_response({
                    "error": "user_ambiguous",
                    "matches": owner_result,
                    "message": "Multiple users matched. Specify user by ID.",
                })
            user_id = owner_result["id"]
        else:
            try:
                caller = resolve_caller(client)
                user_id = caller["id"]
            except IdentityResolutionError:
                # No JWT (stdio mode) or no matching CorporateUser —
                # search without a user filter rather than failing.
                user_id = None

        # Build Lucene query.
        clauses = [f"(sender.id:{person_id} OR recipients.id:{person_id})"]
        if user_id is not None:
            clauses.append(f"(sender.id:{user_id} OR recipients.id:{user_id})")
        if since or until:
            lo = since if since else "*"
            hi = until if until else "*"
            clauses.append(f"smtpSendDate:[{lo} TO {hi}]")
        if subject_contains:
            clauses.append(f"subject:({subject_contains})")
        query = " AND ".join(clauses)

        # Append ``comments`` only when the caller wants the body.
        resolved_fields = fields if fields is not None else DEFAULT_FIELDS["UserMessage"]
        if include_body:
            resolved_fields = f"{resolved_fields},comments"

        meta = client.search_with_meta(
            entity="UserMessage",
            query=query,
            fields=resolved_fields,
            count=limit,
            start=start,
            sort="-smtpReceiveDate",
            extra_params={"entityId": person_id},
        )

        return format_response(_paginate_envelope(meta, start, limit))

    except ValueError as e:
        # resolve_owner raises ValueError when no CorporateUser matches.
        return format_response({"error": "user_not_found", "message": str(e)})
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_company(fields: dict) -> str:
    """Create a new ClientCorporation record in Bullhorn CRM.

    Args:
        fields: Dictionary of field names (or display labels) and values for the new company.
                Field labels are resolved to API names automatically (e.g. "Industry" → "industryList").
                Optional: owner (auto-populated from authenticated user if absent).
                Example: {"name": "Acme Holdings Ltd", "status": "Prospect", "phone": "+1 555 0100"}

    Returns:
        JSON object with changedEntityId, changeType, and full data of the created record.

    Examples:
        - create_company({"name": "Acme Corp", "status": "Prospect"})
        - create_company({"name": "Globex", "status": "Active Account", "phone": "+1 212 555 0100",
                          "address": {"city": "New York", "state": "NY"}})
    """
    try:
        client = get_client()
        if "owner" not in fields:
            try:
                caller = resolve_caller(client)
                fields = dict(fields)  # don't mutate input
                fields["owner"] = {"id": caller["id"]}
            except IdentityResolutionError as e:
                return format_response({
                    "error": "identity_resolution_failed",
                    "message": str(e),
                    "hint": "Provide an explicit 'owner' field or check that your email matches a Bullhorn CorporateUser.",
                })
        resolved = get_metadata().resolve_fields("ClientCorporation", fields)
        result = client.create("ClientCorporation", resolved)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_contact(fields: dict, force: bool = False) -> str:
    """Create a new ClientContact record in Bullhorn CRM, linked to a company.

    Args:
        fields: Dictionary of field names (or display labels) and values.
                Required keys: clientCorporation (with an id). Optional: owner (auto-populated from authenticated user if absent).
                owner accepts either {"id": 12345} or a consultant name string
                such as "Maryrose Lyons" (resolved to a Bullhorn CorporateUser ID).
                clientCorporation must be {"id": <company_id>}.
                Example: {
                    "firstName": "Jane", "lastName": "Doe",
                    "email": "jane@acme.com", "occupation": "VP Engineering",
                    "clientCorporation": {"id": 98765},
                    "owner": "Maryrose Lyons"
                }
                'name' is computed by the MCP from firstName + lastName — do not send.
        force: If True, skip duplicate detection and create regardless. Default False.

    Returns:
        JSON object with changedEntityId, changeType, and full data of the created record.
        If owner resolves to multiple users, returns disambiguation JSON instead of creating.
        If a duplicate contact is found, returns duplicate_found JSON instead of creating
        (unless force=True).

    Examples:
        - create_contact({"firstName": "Jane", "lastName": "Doe",
                          "clientCorporation": {"id": 98765}, "owner": {"id": 12345}})
        - create_contact({"firstName": "John", "lastName": "Smith",
                          "clientCorporation": {"id": 1}, "owner": "Maryrose Lyons"})
        - create_contact({"firstName": "John", "lastName": "Smith",
                          "clientCorporation": {"id": 1}, "owner": {"id": 99}}, force=True)
    """
    try:
        client = get_client()

        if "owner" not in fields:
            try:
                caller = resolve_caller(client)
                fields = dict(fields)  # don't mutate input
                fields["owner"] = {"id": caller["id"]}
            except IdentityResolutionError as e:
                return format_response({
                    "error": "identity_resolution_failed",
                    "message": str(e),
                    "hint": "Provide an explicit 'owner' field or check that your email matches a Bullhorn CorporateUser.",
                })

        if "clientCorporation" not in fields:
            return format_response({"error": "clientCorporation_required", "message": "clientCorporation is required to create a ClientContact."})

        owner_result = client.resolve_owner(fields["owner"])

        if isinstance(owner_result, list):
            return format_response({
                "error": "owner_ambiguous",
                "matches": owner_result,
                "message": "Multiple users found. Specify owner by ID.",
            })

        contact_fields = dict(fields)
        contact_fields["owner"] = owner_result

        resolved = get_metadata().resolve_fields("ClientContact", contact_fields)
        resolved, warnings = _strip_contact_title(resolved, "ClientContact")

        computed = _compute_person_name(resolved)
        if computed:
            resolved["name"] = computed

        if not force:
            corp_id = resolved.get("clientCorporation", {}).get("id")
            first_name = resolved.get("firstName", "")
            last_name = resolved.get("lastName", "")

            if corp_id and (first_name or last_name):
                try:
                    existing = client.search(
                        "ClientContact",
                        query=f"clientCorporation.id:{corp_id}",
                        fields="id,firstName,lastName,email,phone,clientCorporation",
                        count=100,
                    )
                    candidates = existing
                except (AuthenticationError, BullhornAPIError):
                    candidates = []  # dedup search failure is non-fatal; proceed with create

                best_score = 0.0
                best_match = None
                for candidate in candidates:
                    score = score_contact_match(first_name, last_name, candidate)
                    if score > best_score:
                        best_score = score
                        best_match = candidate

                if best_score >= 0.50 and best_match is not None:
                    category = categorize_score(best_score)
                    return format_response({
                        "duplicate_found": True,
                        "match": {
                            "confidence": round(best_score, 4),
                            "category": category,
                            "record": best_match,
                        },
                        "message": (
                            "A contact matching this name already exists at this company. "
                            "Use update_record to modify the existing record, or set force=True to create regardless."
                        ),
                    })

        result = client.create("ClientContact", resolved)
        response = format_response(result)
        if warnings:
            data = json.loads(response)
            data["warnings"] = warnings
            return format_response(data)
        return response

    except ValueError as e:
        return format_response({"error": "owner_not_found", "message": str(e)})
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_job(
    clientCorporation: dict,
    clientContact: dict,
    title: str,
    fields: dict | None = None,
) -> str:
    """Create a new JobOrder record in Bullhorn CRM.

    Args:
        clientCorporation: Bullhorn company reference, {"id": int}. Required.
        clientContact: Bullhorn client contact reference, {"id": int}. Required.
        title: Job title string. Required.
        fields: Optional dict of additional JobOrder field names or display labels
                to values. Accepts API names, metadata labels, and configured aliases
                (BULLHORN_JOBORDER_ALIASES). Owner defaults to the authenticated
                caller's Bullhorn CorporateUser when absent. Instance-specific
                defaults (BULLHORN_JOBORDER_DEFAULTS) are applied before caller
                values, so caller values always win. Pass startDate as
                "YYYY-MM-DD" (or a number of epoch milliseconds); when left
                out or empty it is the configured default, else today.

    Returns:
        JSON object with changedEntityId, changeType, and full created JobOrder data.

    Examples:
        - create_job(
              clientCorporation={"id": 12345},
              clientContact={"id": 67890},
              title="Senior Software Engineer",
              fields={
                  "source": "Email",
                  "salary": 90000,
                  "publicDescription": "Public-facing job description...",
              }
          )
    """
    if not isinstance(clientCorporation, dict) or "id" not in clientCorporation:
        return format_response({
            "error": "clientCorporation_required",
            "message": "clientCorporation must be an object containing an id.",
        })
    if not isinstance(clientContact, dict) or "id" not in clientContact:
        return format_response({
            "error": "clientContact_required",
            "message": "clientContact must be an object containing an id.",
        })
    if not isinstance(title, str) or not title.strip():
        return format_response({
            "error": "title_required",
            "message": "title must be a non-empty string.",
        })

    try:
        client = get_client()
        metadata = get_metadata()

        caller_fields = dict(fields) if fields else {}
        caller_fields["clientCorporation"] = clientCorporation
        caller_fields["clientContact"] = clientContact
        caller_fields["title"] = title

        # Owner fallback — identical pattern to create_contact
        if "owner" not in caller_fields:
            try:
                caller = resolve_caller(client)
                caller_fields["owner"] = {"id": caller["id"]}
            except IdentityResolutionError as e:
                return format_response({
                    "error": "identity_resolution_failed",
                    "message": str(e),
                    "hint": "Provide an explicit 'owner' field or check that your email matches a Bullhorn CorporateUser.",
                })
        else:
            owner_result = client.resolve_owner(caller_fields["owner"])
            if isinstance(owner_result, list):
                return format_response({
                    "error": "owner_ambiguous",
                    "matches": owner_result,
                    "message": "Multiple users found. Specify owner by ID.",
                })
            caller_fields["owner"] = owner_result

        resolved_caller = metadata.resolve_fields("JobOrder", caller_fields)
        resolved_defaults = metadata.resolve_fields("JobOrder", get_joborder_defaults())
        merged = {**resolved_defaults, **resolved_caller}

        # CR49: always send a start date, stored the way the UI stores it.
        # Runs on the resolved dicts (catches labels and aliases) and before
        # the required check. Precedence: caller > env default > today; an
        # empty caller value counts as not given. Its ValueError is caught here
        # so the outer handler cannot misreport it as owner_not_found.
        start = resolved_caller.get("startDate")
        from_default = start is None or start == ""
        if from_default:
            start = resolved_defaults.get("startDate")
        try:
            merged["startDate"] = _job_start_date_ms(start)
        except ValueError as e:
            return _invalid_start_date_error(e, _HINT_ENV_DEFAULT if from_default else _HINT_CREATE)

        # Validate env-defined required fields (beyond the hardcoded three above)
        env_required = get_joborder_required()
        if env_required:
            required_resolved = metadata.resolve_fields("JobOrder", {k: None for k in env_required})
            missing = [
                k for k in required_resolved
                if k not in merged or merged[k] is None or merged[k] == ""
            ]
            if missing:
                return format_response({
                    "error": "required_fields_missing",
                    "message": "Missing required JobOrder fields configured for this instance.",
                    "fields": missing,
                })

        result = client.create("JobOrder", merged)
        return format_response(result)

    except ValueError as e:
        return format_response({"error": "owner_not_found", "message": str(e)})
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def update_job(job_id: int, fields: dict) -> str:
    """Update fields on an existing JobOrder record.

    Args:
        job_id: Bullhorn JobOrder ID to update.
        fields: Dictionary of JobOrder field names or display labels to update.
                Pass startDate as "YYYY-MM-DD" (or a number of epoch
                milliseconds); an empty one sets today.

    Returns:
        JSON object with changedEntityId, changeType, and full updated JobOrder data.

    Examples:
        - update_job(12345, {"published description": "Updated public copy"})
        - update_job(12345, {"publish on website": 0, "title": "Senior Engineer"})
    """
    try:
        client = get_client()
        resolved = get_metadata().resolve_fields("JobOrder", fields)
        # CR49: normalise only a start date the caller mentioned; an update
        # without one leaves the job's existing date alone (owner, Q1).
        if "startDate" in resolved:
            try:
                resolved["startDate"] = _job_start_date_ms(resolved["startDate"])
            except ValueError as e:
                return _invalid_start_date_error(e, _HINT_UPDATE)
        result = client.update("JobOrder", job_id, resolved)
        amplify_log.record_fields("update_job", len(resolved))
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def update_record(entity: str, entity_id: int, fields: dict) -> str:
    """Update fields on an existing record of any Bullhorn entity type.
    For JobOrder, use update_job.

    Args:
        entity: Entity type (ClientContact, ClientCorporation, Candidate, etc.)
        entity_id: Bullhorn ID of the record to update
        fields: Dictionary of field names (or display labels) and new values.
                Field labels are resolved to API names automatically.
                Company reassignment (changing clientCorporation on a ClientContact) is not supported.
                For ClientContact and Candidate: 'title' is stripped with a warning — use
                'occupation' for job title. Candidate has no 'title' field at all.

    Returns:
        JSON object with changedEntityId, changeType, and full updated record.

    Examples:
        - update_record("ClientContact", 54321, {"occupation": "CTO"})
        - update_record("ClientCorporation", 98765, {"status": "Active Account"})
        - update_record("ClientContact", 54321, {"Consultant": {"id": 99}})
        - update_record("Candidate", 11234, {"occupation": "Head of Engineering", "dateAvailable": 1735689600000})

    For the full field list of any entity, call get_entity_fields(entity="<Entity>").
    """
    if (name_error := _entity_name_error(entity)) is not None:
        return name_error
    try:
        # CR10 owner stamping intentionally does not apply here — update_record modifies existing records only.
        client = get_client()
        title_dropped: list[str] = []
        if entity == "Candidate":
            fields, title_dropped = _drop_title_to_salutation(get_metadata(), fields)
        resolved = get_metadata().resolve_fields(entity, fields)

        # Guard: reject company reassignment (check after resolution so label bypass is blocked)
        if entity == "ClientContact" and "clientCorporation" in resolved:
            return format_response({
                "error": "company_reassignment_not_supported",
                "message": "Company reassignment is not supported. Changing a ClientContact's associated ClientCorporation is not allowed.",
            })

        resolved, warnings = _strip_contact_title(resolved, entity)
        warnings[:0] = [_title_dropped_warning(get_metadata(), k) for k in title_dropped]

        # Recompute name when firstName or lastName changes on person entities
        if entity in ("Candidate", "ClientContact") and ("firstName" in resolved or "lastName" in resolved):
            if "firstName" in resolved and "lastName" in resolved:
                computed = _compute_person_name(resolved)
            else:
                current = client.get(entity, entity_id, fields="firstName,lastName")
                computed = _compute_person_name({**current, **resolved})
            if computed:
                resolved["name"] = computed

        result = client.update(entity, entity_id, resolved)
        amplify_log.record_fields("update_record", len(resolved))
        response = format_response(result)
        if warnings:
            data = json.loads(response)
            data["warnings"] = warnings
            return format_response(data)
        return response

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


_NOTE_TARGET_ENTITIES = {
    "Candidate",
    "ClientContact",
    "ClientCorporation",
    "JobOrder",
    "Placement",
    "Lead",
    "Opportunity",
}

# Bullhorn phone-integration click-to-call tag: [cc:<uuid>,<number>,<number>,inbound|outbound]
_CC_TAG_RE = re.compile(
    r"\[cc:[a-f0-9-]+,[^,\]]*,[^,\]]*(,inbound|,outbound)?\]",
    re.IGNORECASE,
)

_NOTE_DEFAULT_FIELDS = (
    "id,action,comments,dateAdded,"
    "commentingPerson(id,firstName,lastName),"
    "personReference(id,firstName,lastName),"
    "jobOrder(id,title),"
    "placements(id),"
    "leads(id),"
    "opportunities(id),"
    "isDeleted"
)

# /search/Note and the /entity/{Entity}/{id}/notes association endpoint both
# reject clientCorporation (CR25), so both tools share one field list. Alias,
# not a separate literal, so search_notes and get_notes_for_entity can never
# drift apart and always return the same note shape.
_NOTE_SEARCH_DEFAULT_FIELDS = _NOTE_DEFAULT_FIELDS

# Attached to search_notes results when the match-all probe confirms the Lucene
# /search/Note route returns nothing on this account, so that an empty result is
# never mistaken for a factual answer about the caller's data. States observed
# behaviour and names the working routes; it does not diagnose Bullhorn.
_NOTE_INDEX_EMPTY_WARNING = (
    "The Lucene /search/Note route returns no documents for any query on this "
    "account, so this empty result does not mean no matching notes exist. Routes "
    "that do return note data: (1) list_contacts / list_candidates / list_jobs "
    'with note_action="<action>", to find the parent records carrying a given '
    'note action; (2) a nested query such as notes.action:"BD Call" via '
    "search_entities on the parent entity; (3) search_notes with entity_filter, "
    "or get_notes_for_entity(entity, entity_id), for a single record's notes."
)


def _note_association(entity: str) -> str:
    """Return the note association name to read for an entity.

    On ClientCorporation, "notes" is the scalar "Company Comments" text field,
    not an association, so the association endpoint 500s with "Unknown entity:
    String" (CR40). Company notes are the notes of the company's contacts,
    read via "clientContactNotes" instead.
    """
    return "clientContactNotes" if entity == "ClientCorporation" else "notes"


_RECORD_ID = re.compile(r"[1-9][0-9]{0,9}")


def _positive_record_id(value: object) -> int | None:
    """Return value as an int if it is a record id (1 to 10 ASCII digits, no leading zero), else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if 0 < value < 10**10 else None  # no str(): it raises past 4,300 digits
    if isinstance(value, str) and _RECORD_ID.fullmatch(value):
        return int(value)
    return None


_NOTE_FILTER_HINT = 'Pass entity_filter={"type": "Candidate", "id": 169020} to search one record\'s notes.'


def _note_filter_error(message: str) -> str:
    return format_response({"error": "invalid_argument", "message": message, "hint": _NOTE_FILTER_HINT})


def _check_note_filter(entity_filter: dict | None) -> tuple[str | None, str | None, int | None]:
    """Return (error_response, type, id). All three None means no filter."""
    if not entity_filter:  # left out, None or {}
        return None, None, None
    ftype = entity_filter.get("type")
    if not (isinstance(ftype, str) and ftype in _NOTE_TARGET_ENTITIES):
        return _note_filter_error(
            "entity_filter type must be one of: " + ", ".join(sorted(_NOTE_TARGET_ENTITIES)) + "."
        ), None, None
    record_id = _positive_record_id(entity_filter.get("id"))
    if record_id is None:
        return _note_filter_error("entity_filter id must be a positive whole number, e.g. 169020."), None, None
    return None, ftype, record_id


def _strip_cc_telemetry(comments: str) -> tuple[str, list[str]]:
    """Remove click-to-call tags from a note comments string.

    Returns (cleaned_comments, list_of_removed_tags).
    """
    full_matches = [m.group(0) for m in _CC_TAG_RE.finditer(comments)]
    cleaned = _CC_TAG_RE.sub("", comments).strip()
    return cleaned, full_matches


@mcp.tool()
def add_note(entity: str, entity_id: int, action: str, comments: str, person_id: int | None = None) -> str:
    """Add a Note to a Bullhorn record.

    Candidate, ClientContact and Lead notes attach to the record itself.
    JobOrder, Placement and Opportunity notes attach to the logged-in
    consultant, not the record's client contact or candidate, so job notes do
    not pile up on a contact's timeline. Pass person_id to attach one of those
    notes to a specific person instead. ClientCorporation is not a note
    target: Bullhorn has no company-level note, so calling this with
    entity="ClientCorporation" writes nothing and instead returns the
    company's non-archived contacts (up to 50, contacts_truncated is true if
    there are more). Add the note to one of those contacts, or use
    update_record to set the company's "Company Comments" field.

    Args:
        entity: One of "Candidate", "ClientContact", "JobOrder", "Placement",
            "Lead", or "Opportunity"
        entity_id: Bullhorn ID of the record to attach the note to
        action: Note action type, must match a valid action in your Bullhorn instance (e.g. "General Note")
        comments: Note body text
        person_id: Optional Bullhorn person ID. For JobOrder, Placement and
            Opportunity, attaches the note to this person instead of the
            logged-in consultant. Ignored for Candidate, ClientContact and Lead.

    Returns:
        JSON object with changedEntityId, changeType, and full Note record data.

    Examples:
        - add_note("Candidate", 11111, "General Note", "Strong fit for senior roles")
        - add_note("ClientContact", 54321, "General Note", "Discovered via weekly scan")
        - add_note("JobOrder", 22222, "General Note", "Role put on hold pending budget approval")
        - add_note("Placement", 33333, "General Note", "Candidate started, all good")
    """
    try:
        client = get_client()

        if entity not in _NOTE_TARGET_ENTITIES:
            return format_response({
                "error": "invalid_entity",
                "message": (
                    f"add_note does not support entity '{entity}'. "
                    f"Supported: {', '.join(sorted(_NOTE_TARGET_ENTITIES))}."
                ),
            })

        if entity == "ClientCorporation":
            contacts = client.query(
                "ClientContact",
                f"clientCorporation.id={entity_id} AND status<>'Archive'",
                fields="id,firstName,lastName,occupation,email",
                count=51,
                order_by="lastName",
            )
            contacts_truncated = len(contacts) > 50
            contacts = contacts[:50]
            return format_response({
                "error": "company_notes_live_on_contacts",
                "message": (
                    "Bullhorn has no company-level note. Add the note to one of "
                    'the company\'s contacts with add_note(entity="ClientContact", '
                    'entity_id=<contact id>, ...) instead, or use update_record to '
                    'set the company\'s "Company Comments" field.'
                ),
                "contacts": contacts,
                "contacts_truncated": contacts_truncated,
            })

        valid_actions = _load_valid_note_actions(get_metadata())
        if valid_actions is not None and action not in valid_actions:
            return format_response({
                "error": "invalid_action",
                "message": f"'{action}' is not a valid Note action for this Bullhorn instance.",
                "valid_actions": sorted(valid_actions),
            })

        commenting_person_id = None
        try:
            caller = resolve_caller(client)
            commenting_person_id = caller["id"]
        except IdentityResolutionError:
            pass

        person_reference_id = None
        if entity in {"JobOrder", "Placement", "Opportunity"}:
            if person_id is not None:
                person_reference_id = person_id
            elif commenting_person_id is not None:
                person_reference_id = commenting_person_id
            else:
                record = client.get(entity, entity_id, fields="id,owner(id)")
                owner_id = (record.get("owner") or {}).get("id")
                if owner_id is None:
                    return format_response({
                        "error": "no_linked_person",
                        "message": (
                            f"Could not resolve a person for this {entity} note: "
                            "the caller's identity did not resolve and the record "
                            "has no owner. Pass person_id explicitly."
                        ),
                    })
                person_reference_id = owner_id

        result = client.add_note(
            entity, entity_id, action, comments,
            commenting_person_id=commenting_person_id,
            person_reference_id=person_reference_id,
        )
        return format_response(result)

    except (AuthenticationError, BullhornAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def find_duplicate_companies(
    name: str,
    website: str | None = None,
    phone: str | None = None,
) -> str:
    """Check whether a company already exists in Bullhorn using fuzzy name matching.

    Args:
        name: Company name to search for
        website: Optional website for additional context (not used in matching currently)
        phone: Optional phone for additional context (not used in matching currently)

    Returns:
        JSON object: {"query": name, "matches": [...], "exact_match": bool}
        Each match includes confidence score, category (exact/likely/possible), and record fields.

    Examples:
        - find_duplicate_companies(name="BNY") - Returns "Bank of New York Mellon" as likely match
        - find_duplicate_companies(name="Acme Holdings Ltd") - Returns exact match if exists
    """
    try:
        client = get_client()
        results = client.search(
            "ClientCorporation",
            query=_company_broad_query(name),
            fields="id,name,status,phone",
            count=50,
        )

        matches = []
        for record in results:
            score = score_company_match(name, record.get("name", ""))
            if score >= 0.50:
                matches.append({
                    "confidence": round(score, 4),
                    "category": categorize_score(score),
                    "record": record,
                })

        matches.sort(key=lambda m: m["confidence"], reverse=True)
        exact_match = bool(matches and matches[0]["category"] == "exact")

        return format_response({"query": name, "matches": matches, "exact_match": exact_match})

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def find_duplicate_contacts(
    first_name: str,
    last_name: str,
    client_corporation_id: int | None = None,
    company_name: str | None = None,
    email: str | None = None,
) -> str:
    """Check whether a contact already exists at a given company in Bullhorn.

    Args:
        first_name: Contact's first name
        last_name: Contact's last name
        client_corporation_id: Bullhorn ClientCorporation ID to scope the search
        company_name: Company name to resolve when client_corporation_id is not provided
        email: Optional input email; same-name contacts with different emails are partial matches

    Returns:
        JSON object: {"query": {...}, "matches": [...], "exact_match": bool}
        Partial matches (same name, different email) are flagged with "partial_match": true.

    Examples:
        - find_duplicate_contacts("John", "Smith", 123)
        - find_duplicate_contacts("John", "Smith", company_name="Acme Ltd")
    """
    try:
        client = get_client()
        resolved_company_id = client_corporation_id
        resolved_company: dict | None = None

        if resolved_company_id is None:
            if not company_name:
                return format_response({
                    "error": "company_reference_required",
                    "message": "Provide either client_corporation_id or company_name.",
                })

            companies = client.search(
                "ClientCorporation",
                query=_company_broad_query(company_name),
                fields="id,name,status,phone",
                count=50,
            )

            company_matches = []
            for company in companies:
                score = score_company_match(company_name, company.get("name", ""))
                if score >= 0.75:
                    company_matches.append((score, company))

            company_matches.sort(key=lambda match: match[0], reverse=True)
            if not company_matches:
                return format_response({
                    "error": "company_not_found",
                    "message": f"No likely ClientCorporation match found for '{company_name}'.",
                    "company_name": company_name,
                })

            best_company_score, resolved_company = company_matches[0]
            resolved_company_id = resolved_company.get("id")
            if resolved_company_id is None:
                return format_response({
                    "error": "company_missing_id",
                    "message": f"Resolved ClientCorporation for '{company_name}' did not include an id.",
                    "company": resolved_company,
                })
            resolved_company = {
                **resolved_company,
                "confidence": round(best_company_score, 4),
                "category": categorize_score(best_company_score),
            }

        results = client.search(
            "ClientContact",
            query=f"clientCorporation.id:{resolved_company_id}",
            fields="id,firstName,lastName,email,phone,clientCorporation",
            count=100,
        )

        matches = []
        query_email = email.lower().strip() if email else None
        for record in results:
            score = score_contact_match(first_name, last_name, record)
            if score >= 0.50:
                match_entry: dict = {
                    "confidence": round(score, 4),
                    "category": categorize_score(score),
                    "record": record,
                }
                # Flag as partial if same name but email is present and differs
                query_full = f"{first_name} {last_name}".lower().strip()
                cand_full = f"{record.get('firstName', '')} {record.get('lastName', '')}".lower().strip()
                candidate_email = (record.get("email") or "").lower().strip()
                if (
                    query_full == cand_full
                    and query_email
                    and candidate_email
                    and candidate_email != query_email
                ):
                    match_entry["partial_match"] = True
                matches.append(match_entry)

        matches.sort(key=lambda m: m["confidence"], reverse=True)
        exact_match = bool(matches and matches[0]["category"] == "exact")

        return format_response({
            "query": {
                "firstName": first_name,
                "lastName": last_name,
                "email": email,
                "clientCorporation": {"id": resolved_company_id},
                "company_name": company_name,
            },
            "resolved_company": resolved_company,
            "matches": matches,
            "exact_match": exact_match,
        })

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_candidate(
    fields: dict,
    force: bool = False,
    work_history: list | None = None,
    education: list | None = None,
    skills: list | None = None,
    primary_skills: list | None = None,
    match_check_id: str | None = None,
) -> str:
    """Create a new Candidate record in Bullhorn CRM.

    For a candidate found on LinkedIn or through people_search_perplexity, also pass
    their work_history, education and skills; they are written after the Candidate and
    the response lists what was written. For a CV file use create_candidate_from_cv.
    Runs a duplicate check first. A likely or possible duplicate stops the create
    (duplicate_found / possible_duplicates): show the consultant who, the percentage
    and the reasons, and only create anyway (force=True) if they say so.

    Args:
        fields: Dictionary of field names (or display labels) and values.
                Required keys: firstName, lastName.
                Optional: occupation (job title), companyName (free text, NOT clientCorporation),
                email, mobile, phone, skillSet, source, status, owner.
                owner accepts {"id": int} or a consultant name string.
                'title' is not a valid Candidate field — use 'occupation' for job title.
                'clientCorporation' is not valid — use 'companyName' (free text).
                'name' is auto-computed from firstName + lastName — do not send.
                Example: {
                    "firstName": "Jane", "lastName": "Doe",
                    "occupation": "Senior Engineer", "companyName": "Acme Corp",
                    "email": "jane@example.com", "mobile": "555-0001",
                    "source": "LinkedIn"
                }
        force: If True, skip duplicate detection and create regardless. Default False.
        work_history: Optional CandidateWorkHistory entries, e.g.
                [{"companyName": "Acme", "title": "Engineer", "startDate": <epoch ms>, "endDate": null}]
        education: Optional CandidateEducation entries, e.g.
                [{"school": "UCD", "major": "Accounting", "graduationDate": <epoch ms>}]
        skills: Optional free-text skill names, added to skillSet.
        primary_skills: Optional Bullhorn Skill ids to link as primarySkills.
        match_check_id: The match_check_id of the find_duplicate_candidates call this create follows;
                with force=True it records the outcome under that check.

    Returns:
        JSON object with changedEntityId, changeType, and full data of the created record,
        plus "written" (child records with their new ids, skills) when any list was passed.
        If a duplicate is found, returns duplicate_found JSON instead (unless force=True).
        If owner resolves to multiple users, returns disambiguation JSON instead of creating.

    Examples:
        - create_candidate({"firstName": "Jane", "lastName": "Doe", "occupation": "Engineer"})
        - create_candidate({"firstName": "John", "lastName": "Smith", "email": "j@x.com"}, force=True)
    """
    try:
        client = get_client()

        if "clientCorporation" in fields:
            return format_response({
                "error": "clientCorporation_not_valid",
                "message": "Candidate does not have a clientCorporation field. Use 'companyName' (free text) for the current employer.",
            })

        fields = dict(fields)

        if "owner" not in fields:
            try:
                caller = resolve_caller(client)
                fields["owner"] = {"id": caller["id"]}
            except IdentityResolutionError as e:
                return format_response({
                    "error": "identity_resolution_failed",
                    "message": str(e),
                    "hint": "Provide an explicit 'owner' field or check that your email matches a Bullhorn CorporateUser.",
                })

        if not fields.get("firstName") or not str(fields["firstName"]).strip():
            return format_response({"error": "firstName_required", "message": "firstName is required to create a Candidate."})
        if not fields.get("lastName") or not str(fields["lastName"]).strip():
            return format_response({"error": "lastName_required", "message": "lastName is required to create a Candidate."})

        metadata = get_metadata()
        defaults, defaults_title = _drop_title_to_salutation(metadata, get_candidate_defaults())
        fields, title_dropped = _drop_title_to_salutation(metadata, fields)
        resolved_input = metadata.resolve_fields("Candidate", fields)
        merged = {**metadata.resolve_fields("Candidate", defaults), **resolved_input}

        owner_result = client.resolve_owner(merged["owner"])
        if isinstance(owner_result, list):
            return format_response({
                "error": "owner_ambiguous",
                "matches": owner_result,
                "message": "Multiple users found. Specify owner by ID.",
            })
        merged["owner"] = owner_result

        # Stamp source with configured MCP value if not already set
        if not merged.get("source"):
            merged["source"] = get_mcp_source()

        # Validate tenant-configured required fields
        env_required = get_candidate_required()
        if env_required:
            required_resolved = metadata.resolve_fields("Candidate", {k: None for k in env_required})
            missing = [k for k in required_resolved if k not in merged or merged[k] is None or merged[k] == ""]
            if missing:
                return _required_fields_missing_response(missing, "fields", from_cv=False)

        resolved = metadata.resolve_fields("Candidate", merged)

        # Guard after resolution so label bypass is blocked (mirrors update_record pattern)
        if "clientCorporation" in resolved:
            return format_response({
                "error": "clientCorporation_not_valid",
                "message": "Candidate does not have a clientCorporation field. Use 'companyName' (free text) for the current employer.",
            })

        resolved, warnings = _strip_contact_title(resolved, "Candidate")
        warnings[:0] = [_title_dropped_warning(metadata, k) for k in title_dropped] + [
            _title_dropped_warning(metadata, k, _DEFAULTS_SOURCE) for k in defaults_title
        ]

        computed = _compute_person_name(resolved)
        if computed:
            resolved["name"] = computed

        check = None
        if not force:
            check_errors: list[str] = []
            check = _run_match_check(client, profile_from_fields(resolved, work_history, education), check_errors)
            if check is None:
                warnings.append(f"Duplicate check could not run: {check_errors[0] if check_errors else 'unknown error'}")
            stop = _duplicate_policy(check, (
                "Use update_record on Candidate {candidate_id} to change the existing record. To create a new "
                "Candidate anyway, call create_candidate again with force=True and match_check_id='{match_check_id}'."
            ))
            if stop is not None:
                return format_response(stop)

        has_children = any(x is not None for x in (work_history, education, skills, primary_skills))
        skill_names, primary_ids = _normalize_skills(skills, primary_skills)
        skill_set_written: list[str] = []
        if isinstance(resolved.get("skillSet"), list):
            resolved["skillSet"] = _skill_set_text(resolved["skillSet"])
        if skill_names:
            # Names go in the create payload (CR43 P4), merged with any skillSet given.
            resolved["skillSet"], skill_set_written = _merge_skill_set(resolved.get("skillSet"), skill_names)

        result = client.create("Candidate", resolved)
        _log_create_outcome(client, check, match_check_id, force, result.get("changedEntityId"))
        # duplicate_check is always present (null with force), as on the CV path (P2).
        data = json.loads(format_response(result))
        data["duplicate_check"] = _public_check(check)
        if match_check_id:
            data["passed_match_check_id"] = match_check_id
        if not has_children:
            if warnings:
                data["warnings"] = warnings
            return format_response(data)

        # The Candidate exists from here on: nothing below may hide its id (CR43 goal 5).
        candidate_id = result["changedEntityId"]
        written: dict = {"work_history": [], "education": [], "skill_set": skill_set_written, "primary_skills": []}
        try:
            children, child_warnings = _write_candidate_children(
                client, metadata, candidate_id, work_history or [], education or [], [], primary_ids, "", [],
            )
            written.update({k: v for k, v in children.items() if k != "skill_set"})
            warnings.extend(child_warnings)
        except Exception as exc:
            _logger.exception("create_candidate: failure after Candidate %s was created", candidate_id)
            data["error"] = f"Candidate {candidate_id} was created, but writing its child records failed: {exc}"
        data["written"] = written
        if warnings:
            data["warnings"] = warnings
        return format_response(data)

    except ValueError as e:
        return format_response({"error": "owner_not_found", "message": str(e)})
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def find_duplicate_candidates(
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    phones: list | None = None,
    linkedin_url: str | None = None,
    current_company: str | None = None,
    work_history: list | None = None,
    education: list | None = None,
    upload_id: str | None = None,
) -> str:
    """Check whether a Candidate is already in Bullhorn, weighing every signal given.

    Give as much as you know: name, email, phones, LinkedIn URL, current employer,
    work history, education. Or give upload_id to use the stored parse of a CV and
    pass only corrections. Show the consultant EVERY match: who (name and id), the
    percentage, the band and the reasons from its breakdown. Matches are ranked;
    deleted_matches are removed records, shown for information only. Pass the
    returned match_check_id to create_candidate, create_candidate_from_cv or
    attach_cv so the outcome is recorded. Nothing is written to Bullhorn.

    Args:
        first_name: First name
        last_name: Last name
        email: Email address
        phones: Phone numbers (list of strings)
        linkedin_url: LinkedIn profile URL
        current_company: Current employer name
        work_history: Entries with companyName, title, startDate, endDate (epoch ms)
        education: Entries with school, degree, graduationDate (epoch ms)
        upload_id: A received CV upload whose stored parse is the base profile; the other arguments override it
    """
    try:
        client = get_client()
        profile = CandidateProfile()
        if upload_id is not None:
            upload, error = _load_received_upload(upload_id)
            if error:
                return error
            profile = profile_from_parse(_parse_upload(client, upload))
        if first_name is not None:
            profile.first_name = first_name.strip() or None
        if last_name is not None:
            profile.last_name = last_name.strip() or None
        if email is not None:
            profile.emails = [email.strip()] if email.strip() else []
        if phones is not None:
            profile.phones = [str(p).strip() for p in phones if str(p).strip()]
        if linkedin_url is not None:
            profile.linkedin_url = linkedin_url.strip() or None
        if current_company is not None:
            profile.current_company = current_company.strip() or None
        if work_history is not None or education is not None:
            given = profile_from_fields({}, work_history, education)
            if work_history is not None:
                profile.work_history = given.work_history
            if education is not None:
                profile.education = given.education

        if not (
            profile.first_name or profile.last_name or profile.emails or profile.phones
            or profile.linkedin_url or profile.current_company or profile.work_history
        ):
            return format_response({
                "error": "query_required",
                "message": (
                    "Provide at least one of: a name, email, phones, linkedin_url, current_company, "
                    "work_history, or an upload_id."
                ),
            })

        return format_response(_public_check(match_candidates(client, profile, caller=_match_caller(client))))

    except (AuthenticationError, BullhornAPIError, httpx.HTTPError) as e:
        return f"ERROR: {e}"


# --- CR41: CV upload tickets --------------------------------------------------
# File bytes never travel in a tool argument. request_file_upload mints a single-use
# URL, the file is POSTed there out of band (curl in Cowork, or the in-chat upload
# box), and the CV tools and attach_file take the resulting upload_id. Uploads are bound to the
# Entra `sub`, so they need HTTP mode (stdio has no token and no upload listener).

# CR50 F7: renamed from the CV-era ui://bullhorn/cv-upload-box.html (kept through CR45 P5
# while the box was new in Cowork) once it had rendered in Cowork and on the web (T44.8).
_UPLOAD_BOX_URI = "ui://bullhorn/upload-box.html"

# Entities Bullhorn accepts files on (CR45 D1). Lead is refused with its own message.
ATTACHABLE_ENTITIES = (
    "Candidate", "ClientContact", "ClientCorporation", "JobOrder", "Placement", "Opportunity",
)


def _unsupported_entity_error(entity: str) -> str | None:
    """Return the ``unsupported_entity`` error JSON for an entity files cannot go on, else None."""
    if entity in ATTACHABLE_ENTITIES:
        return None
    if entity == "Lead":
        message = "Bullhorn does not allow files on leads; use the person's contact or candidate record."
    else:
        message = f"Files can be attached to: {', '.join(ATTACHABLE_ENTITIES)}. '{entity}' is not one of them."
    return format_response({"error": "unsupported_entity", "message": message})


def _uploads_unavailable() -> str | None:
    """Return the stdio-mode error JSON, or None when uploads are available."""
    if _transport_mode != "http":
        return format_response({
            "error": "uploads_require_http_mode",
            "message": (
                "File uploads need the hosted (HTTP) server. This server runs in "
                "stdio mode, which has no upload endpoint. For a CV, use parse_cv_text or "
                "create_candidate_from_cv(content=...) with pasted CV text instead."
            ),
        })
    return None


def _upload_url(token: str) -> str:
    return f"{os.environ.get('MCP_BASE_URL', '').rstrip('/')}/upload/{token}"


def _client_supports_ui() -> bool:
    """True when the connected client advertised MCP Apps support at initialize."""
    try:
        return bool(get_context().client_supports_extension(UI_EXTENSION_ID))
    except Exception:
        return False


_UI_LOGGED_SESSIONS: set[str] = set()
_UI_LOGGED_MAX = 1000


def _log_ui_support_once() -> None:
    """Log at INFO, once per session, whether the client advertised MCP Apps (boolean only)."""
    try:
        key = get_context().session_id
    except Exception:
        key = "no-session"
    if key in _UI_LOGGED_SESSIONS:
        return
    if len(_UI_LOGGED_SESSIONS) >= _UI_LOGGED_MAX:
        _UI_LOGGED_SESSIONS.clear()
    _UI_LOGGED_SESSIONS.add(key)
    _logger.info("client advertises MCP Apps: %s", _client_supports_ui())


def _upload_next_step(
    upload_id: str, filename: str, entity: str | None, entity_id: int | None, received: bool = False
) -> str:
    """The follow-on step after the file arrives: the CV path only for a CV file going on a Candidate.

    ``received=True`` (show_upload_box on an upload that already has its file) drops the
    get_file_upload status check, which would tell Claude to confirm what it was just told.
    """
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    check = "" if received else f"Then call get_file_upload(upload_id='{upload_id}') and check status is 'received'. "
    target = f"entity='{entity}', entity_id={entity_id}" if entity and entity_id is not None else "entity, entity_id"
    if ext in CV_EXTENSIONS and entity in (None, "Candidate"):
        # Review m6: name a hinted Candidate, as the non-CV branch names its record.
        candidate = entity_id if entity == "Candidate" and entity_id is not None else "..."
        return (
            check
            + f"For a CV going on a Candidate, call parse_cv(upload_id='{upload_id}') and review the parse against the CV itself: "
            "fix names, the current employer (companyName), job titles with the employer merged in, "
            "dates (an ongoing role has no endDate) and skills that are not in the CV. "
            f"Then call create_candidate_from_cv(upload_id='{upload_id}', <your corrections>) for a new "
            f"candidate, or attach_cv(candidate_id={candidate}, upload_id='{upload_id}', <your corrections>) for an "
            "existing one, and tell the user exactly what was written. "
            f"For anything else, call attach_file({target}, upload_id='{upload_id}', type?, description?)."
        )
    return check + f"{'Then call' if check else 'Call'} attach_file({target}, upload_id='{upload_id}', type?, description?)."


def _upload_error(e: UploadError) -> str:
    hints = {
        "upload_not_found": "Call request_file_upload to start a new upload.",
        "upload_expired": "The upload expired. Call request_file_upload again and resend the file.",
        "upload_already_used": "This upload has already been used. Call request_file_upload for a new one.",
        "unsupported_file_type": "Use one of the allowed types listed above, or convert the file (for example a .md file to .txt).",
        "invalid_entity_hint": "Pass both entity and entity_id, or neither.",
        "too_many_uploads": "Use or finish the uploads already started; unused ones expire after 15 minutes.",
        "upload_in_use": "Wait for the other call on this upload to finish, then check get_file_upload(upload_id).",
    }
    body = {"error": e.code, "message": str(e)}
    if e.code in hints:
        body["hint"] = hints[e.code]
    return format_response(body)


def _not_a_cv_file(upload_id: str, rec: dict) -> str:
    return format_response({
        "error": "not_a_cv_file",
        "message": (
            f"Upload '{upload_id}' is a .{rec['extension']} file ('{rec['filename']}'), not a CV. "
            "CV tools take only CV files (" + ", ".join(sorted(CV_EXTENSIONS)) + "). Nothing was changed."
        ),
        "hint": (
            f"Use attach_file(entity, entity_id, upload_id='{upload_id}', type?) to attach it "
            "without parsing."
        ),
    })


def _load_received_upload(
    upload_id: str, claim: bool = False, attached_ok_for: int | None = None, cv_only: bool = False
) -> tuple[dict | None, str | None]:
    """Fetch a received upload for the caller. Returns ``(record, None)`` or ``(None, error_json)``.

    The record keeps its bytes; the caller must call ``upload_store.mark_attached``
    after a successful Bullhorn attach so the bytes are dropped (NFR-9). The record
    also carries ``owner_sub`` so ``_parse_upload`` can store the parse on it.

    With ``claim=True`` (calls that write) the upload is reserved before its status is
    read, so an overlapping call on the same upload gets ``upload_in_use`` and a
    call that waited for another's attach sees ``attached``. On success the caller
    must ``upload_store.release(upload_id)`` in a ``finally``; on error it is
    already released.

    ``attached_ok_for=<candidate_id>`` (attach_cv, CR43 P2): an upload already
    attached to that same Candidate is returned (without bytes) while its stored
    parse lives, so an attach_cv overwrite call can follow the call that attached the
    file. Attached to any other Candidate it is still ``upload_already_attached``.

    ``cv_only=True`` (the CV tools, CR45 P7): a file that is not a CV type is refused
    with ``not_a_cv_file`` before anything else; any claim taken is released, so the
    upload stays ``received`` and ``attach_file`` can still use it.
    """
    unavailable = _uploads_unavailable()
    if unavailable:
        return None, unavailable
    try:
        sub = resolve_caller_sub()
    except IdentityResolutionError as e:
        return None, format_response({"error": "identity_resolution_failed", "message": str(e)})
    try:
        if claim:
            # A failed claim holds nothing, so there is nothing to release; releasing
            # here would free a claim another call holds on the same upload_id.
            upload_store.claim(upload_id, sub)
    except UploadError as e:
        return None, _upload_error(e)
    try:
        rec = upload_store.get(upload_id, sub)
    except UploadError as e:
        if claim:
            upload_store.release(upload_id)
        return None, _upload_error(e)
    rec["owner_sub"] = sub
    if cv_only and rec["extension"] not in CV_EXTENSIONS:
        if claim:
            upload_store.release(upload_id)
        return None, _not_a_cv_file(upload_id, rec)
    status = rec["status"]
    if status == "received":
        return rec, None
    if (
        status == "attached"
        and attached_ok_for is not None
        and rec.get("attached_candidate_id") == attached_ok_for
        and rec.get("parsed") is not None
    ):
        return rec, None
    if claim:
        upload_store.release(upload_id)
    if status == "pending":
        return None, format_response({
            "error": "upload_pending",
            "message": f"No file has been received for upload '{upload_id}' yet.",
            "hint": (
                "Send the file to the upload_url from request_file_upload (or the upload box), "
                "then check get_file_upload(upload_id) shows status 'received'."
            ),
        })
    if status == "attached":
        return None, format_response({
            "error": "upload_already_attached",
            "message": f"Upload '{upload_id}' is already attached in Bullhorn and its file was deleted here.",
            "hint": "Call request_file_upload and resend the file to use it again.",
        })
    return None, format_response({
        "error": "upload_expired",
        "message": f"Upload '{upload_id}' has expired and its file was deleted.",
        "hint": "Call request_file_upload again and resend the file.",
    })


# --- CR43: reviewed CV flow helpers --------------------------------------------
# The parser drafts, Claude checks the draft against the CV and corrects it, and
# the server writes Claude's version (FR-15 Amendment 2). These helpers are shared
# by create_candidate_from_cv, attach_cv and create_candidate so all three write
# child records and skills the same way.

# Keys shown back to Claude for each written child record.
_WORK_HISTORY_KEYS = ("companyName", "title", "startDate", "endDate")
# A row already on the record is the same role when these match. endDate is left
# out: the parser fills it inconsistently for the current role (the parse date on
# one run, null on the next), so re-attaching the same CV duplicated that role
# (T43.13 live, 2026-11-13, row 477375 on 173063). Same reasoning as P3.
_WORK_HISTORY_MATCH_KEYS = ("companyName", "title", "startDate")
_EDUCATION_KEYS = ("school", "degree", "major", "certification", "graduationDate", "startDate", "endDate")


def _parse_upload(client: BullhornClient, upload: dict) -> dict:
    """Return the upload's stored parse, or parse its bytes once and store the result.

    One parser call per upload whatever runs after it (parse_cv, create, attach), so
    the write uses exactly the parse Claude reviewed (CR43 goal 1, A1).
    """
    if upload.get("parsed") is not None:
        return upload["parsed"]
    parsed = client.parse_resume_file(upload["data"], upload["filename"], upload["format"])
    try:
        upload_store.set_parsed(upload["upload_id"], upload["owner_sub"], parsed)
    except UploadError:
        # The record went (expired or purged) mid-call; this call can still use the parse.
        _logger.warning("Could not store the parse on upload %s", upload["upload_id"])
    upload["parsed"] = parsed
    return parsed


def _split_parsed_skills(parsed: dict) -> tuple[list[str], list[int]]:
    """Split a parse into ``(free-text skill names, primary skill ids)``.

    Live shape (CR43): ``skillList`` is a list of strings and ``primarySkills`` is
    ``[{name, id}]``. A dict in ``skillList`` gives its ``name`` and a bare id in
    ``primarySkills`` is accepted, so an unexpected shape cannot crash the write
    (CR19 assumed ``skillList`` was ``[{id, name}]`` and crashed on strings).
    Names are de-duplicated case-insensitively, ids exactly; order is kept.
    """
    names: list[str] = []
    seen: set[str] = set()
    for skill in parsed.get("skillList") or []:
        name = skill.get("name") if isinstance(skill, dict) else skill
        if not isinstance(name, str) or not name.strip():
            continue
        name = name.strip()
        if name.lower() not in seen:
            seen.add(name.lower())
            names.append(name)
    ids: list[int] = []
    for entry in parsed.get("primarySkills") or []:
        sid = entry.get("id") if isinstance(entry, dict) else entry
        if isinstance(sid, str) and sid.strip().isdigit():
            sid = int(sid.strip())
        if isinstance(sid, int) and not isinstance(sid, bool) and sid not in ids:
            ids.append(sid)
    return names, ids


def _normalize_skills(skills: list | None, primary_skills: list | None) -> tuple[list[str], list[int]]:
    """Normalize Claude's ``skills`` / ``primary_skills`` arguments like a parse."""
    return _split_parsed_skills({"skillList": skills or [], "primarySkills": primary_skills or []})


def _skill_set_text(skill_set: object) -> str:
    """A ``skillSet`` as comma-separated text.

    Bullhorn returns Candidate.skillSet as a JSON list on GET and /search but takes
    text on a write (CR46 B8). A helper that only understood text read the list as
    "no skills", so attach_cv would have overwritten the existing ones.
    """
    if isinstance(skill_set, str):
        return skill_set.strip()
    if isinstance(skill_set, list):
        return ", ".join(s.strip() for s in skill_set if isinstance(s, str) and s.strip())
    return ""


def _skill_set_names(skill_set: object) -> set[str]:
    """Lower-cased names already in a ``skillSet`` (comma-separated text or a list)."""
    return {part.strip().lower() for part in _skill_set_text(skill_set).split(",") if part.strip()}


def _merge_skill_set(existing: object, names: list[str]) -> tuple[str, list[str]]:
    """Append the names not already in ``existing``. Returns ``(new skillSet, names added)``."""
    present = _skill_set_names(existing)
    added = [n for n in names if n.lower() not in present]
    base = _skill_set_text(existing)
    return ", ".join(filter(None, [base] + added)), added


def _cv_response_view(parsed: dict) -> dict:
    """The parse as Claude sees it: everything it reviews, without the HTML description.

    The description can be ~48k characters (CR42) and is always written from the
    stored parse, so only its length is shown.
    """
    candidate = dict(parsed.get("candidate") or {})
    description = candidate.pop("description", None)
    return {
        "confidenceScore": parsed.get("confidenceScore"),
        "candidate": candidate,
        "description_length": len(description) if isinstance(description, str) else 0,
        "candidateWorkHistory": parsed.get("candidateWorkHistory") or [],
        "candidateEducation": parsed.get("candidateEducation") or [],
        "skillList": parsed.get("skillList") or [],
        "primarySkills": parsed.get("primarySkills") or [],
    }


def _write_candidate_children(
    client: BullhornClient,
    metadata: BullhornMetadata,
    candidate_id: int,
    work_history: list,
    education: list,
    skill_names: list[str],
    primary_skill_ids: list[int],
    existing_skillset: object,
    existing_primary_ids: list[int],
) -> tuple[dict, list[str]]:
    """Write work history, education and skills to an existing Candidate.

    Every item is best-effort: a failure becomes a warning and the rest carry on.
    Skill names not already in ``existing_skillset`` are appended in one skillSet
    update. Ids not in ``existing_primary_ids`` are linked with one association PUT:
    a ``primarySkills`` value in an entity update returns 200 with an
    ATTEMPT_TO_SET_TO_MANY warning and writes nothing (CR43 A2, live 2026-10-02),
    so an association response with ``messages`` or without ``changeType:
    ASSOCIATE`` is reported as a failure, never as linked.

    Returns ``(written, warnings)``; ``written`` lists each child with its new id,
    the names appended and the ids linked, plus what was skipped as already present.
    """
    warnings: list[str] = []
    written: dict = {"work_history": [], "education": [], "skill_set": [], "primary_skills": []}

    for entity, entries, key, keys in (
        ("CandidateWorkHistory", work_history, "work_history", _WORK_HISTORY_KEYS),
        ("CandidateEducation", education, "education", _EDUCATION_KEYS),
    ):
        label = "Work history" if key == "work_history" else "Education"
        for entry in entries:
            try:
                if not isinstance(entry, dict):
                    raise ValueError(f"expected an object, got {type(entry).__name__}")
                payload = {k: v for k, v in entry.items() if k != "id"}
                payload["candidate"] = {"id": candidate_id}
                payload = _truncate_against_meta(metadata, entity, payload)
                r = client.create(entity, payload)
                written[key].append(
                    {"id": r["changedEntityId"], **{k: payload[k] for k in keys if payload.get(k) is not None}}
                )
            except Exception as exc:
                warnings.append(f"{label} entry failed: {exc}")

    present = _skill_set_names(existing_skillset)
    new_names = [n for n in skill_names if n.lower() not in present]
    skipped_names = [n for n in skill_names if n.lower() in present]
    if new_names:
        try:
            combined, _ = _merge_skill_set(existing_skillset, new_names)
            client.update("Candidate", candidate_id, {"skillSet": combined})
            written["skill_set"] = new_names
        except Exception as exc:
            warnings.append(f"skillSet update failed: {exc}")

    to_link = [i for i in primary_skill_ids if i not in existing_primary_ids]
    skipped_ids = [i for i in primary_skill_ids if i in existing_primary_ids]
    if to_link:
        try:
            r = client.add_association("Candidate", candidate_id, "primarySkills", to_link)
            if (r or {}).get("messages") or (r or {}).get("changeType") != "ASSOCIATE":
                warnings.append(f"primarySkills link not confirmed by Bullhorn, nothing linked: {r}")
            else:
                written["primary_skills"] = to_link
        except Exception as exc:
            warnings.append(f"primarySkills link failed: {exc}")

    if skipped_names or skipped_ids:
        written["already_present"] = {"skill_set": skipped_names, "primary_skills": skipped_ids}
    return written, warnings


def _required_fields_missing_response(missing: list, retry_arg: str, from_cv: bool) -> str:
    """``required_fields_missing`` with a hint on how to retry (CR43 goal 8)."""
    hint = f"Call again with the missing fields added to {retry_arg}."
    if "companyName" in missing:
        source = "from the CV (the most recent work history entry)" if from_cv else "you were given"
        hint += f" For companyName use the candidate's current employer {source}."
    return format_response({
        "error": "required_fields_missing",
        "message": "Missing required Candidate fields configured for this instance.",
        "fields": missing,
        "hint": hint,
    })


def _text_key(*parts: object) -> tuple:
    """De-dup key: text trimmed and lower-cased, None and blank equal, other values as is."""
    return tuple(
        (p.strip().lower() if isinstance(p, str) else ("" if p is None else p)) for p in parts
    )


def _is_blank(value: object) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


# Fields that say which qualification an education entry is.
_EDUCATION_IDENTITY = ("school", "degree", "major", "certification")
# Two entries are only compared if they share one of these. A shared ``degree``
# alone does not count: on this tenant it is mostly a generic level or grade
# ("bachelors", "unspecified", "first class honours"), so it says little on its own.
_EDUCATION_MATCH_ON = frozenset({"school", "major", "certification", "credential"})
# Fields that name the qualification itself, as opposed to where it was taken.
_EDUCATION_QUALIFICATION = ("degree", "major", "certification", "credential")


def _education_view(entry: dict) -> dict:
    """Normalized filled fields of an education entry, for matching.

    A certification-only entry and a degree-only entry are both reduced to one
    ``credential`` field: before the parser used ``certification``, this tenant
    stored certifications as a bare ``degree`` ("ACCA", "PMP"; 550 of 1,000
    records sampled from 2024), so the same certification arrives in either field.
    """
    view = {
        k: (v.strip().lower() if isinstance(v, str) else v)
        for k in _EDUCATION_KEYS
        if not _is_blank(v := entry.get(k))
    }
    identity = [k for k in _EDUCATION_IDENTITY if k in view]
    if identity in (["degree"], ["certification"]):
        view["credential"] = view.pop(identity[0])
    return view


def _education_matches(a: dict, b: dict) -> bool:
    """True when two education entries describe the same qualification.

    Every field filled on both sides must agree, and at least one of school, major,
    certification or the credential must be filled on both (a shared generic
    degree alone matched "First Class Honours, Econometrics" to "University of
    Delhi, First Class Honours" in the live replay). A field filled on one side
    only does not block the match, because a record and a new CV often differ in
    detail (a major or graduationDate on one and not the other). But when both
    sides name a qualification (degree, major, certification), they must share
    one value: a BComm and a later diploma or MSc at the same school are two
    entries (CR43 review M1), while "ACA" as a degree on one side and as a
    certification on the other is one. Different certifications never match.
    Live sample (2026-10-02, 2,000 recent records): ``startDate``/``endDate`` are
    never filled and half the entries are certification-only, which is why exact
    matching on the old school/degree/startDate/endDate key wrongly merged them.
    """
    va, vb = _education_view(a), _education_view(b)
    shared = va.keys() & vb.keys()
    if not shared & _EDUCATION_MATCH_ON:
        return False
    if not all(va[k] == vb[k] for k in shared):
        return False
    qa = {va[k] for k in _EDUCATION_QUALIFICATION if k in va}
    qb = {vb[k] for k in _EDUCATION_QUALIFICATION if k in vb}
    return not (qa and qb) or bool(qa & qb)


def _new_cv_children(existing_wh: list, existing_edu: list, work_history: list, education: list) -> tuple[list, list]:
    """Work history and education entries not on the record and not repeated earlier in the same list.

    Work history matches on ``_WORK_HISTORY_MATCH_KEYS`` (not endDate), education on ``_education_matches``.
    Non-dict entries pass through so the write reports them as failed.
    """
    wh_keys = {_text_key(*(r.get(k) for k in _WORK_HISTORY_MATCH_KEYS)) for r in existing_wh}
    new_wh = []
    for e in work_history:
        if isinstance(e, dict):
            key = _text_key(*(e.get(k) for k in _WORK_HISTORY_MATCH_KEYS))
            if key in wh_keys:
                continue
            wh_keys.add(key)
        new_wh.append(e)
    seen_edu = [r for r in existing_edu if isinstance(r, dict)]
    new_edu = []
    for e in education:
        if isinstance(e, dict):
            if any(_education_matches(e, r) for r in seen_edu):
                continue
            seen_edu.append(e)
        new_edu.append(e)
    return new_wh, new_edu


def _plan_cv_update(
    existing: dict,
    proposed_fields: dict,
    fields_to_update: list | None,
    existing_wh: list,
    existing_edu: list,
    work_history: list,
    education: list,
    skill_names: list[str],
    primary_ids: list[int],
    existing_skillset: object,
    existing_primary_ids: list[int],
) -> dict:
    """Split a CV update into additions (written now) and overwrites (written only when the caller names them in overwrite).

    Pure. A field is an addition when the record holds None or blank, an overwrite
    when it holds a different value, and skipped when equal after trimming or when
    the proposed value is blank (a blank parse never clears a field).
    ``fields_to_update`` limits which fields are considered. A description
    overwrite shows only both lengths (CR43 A6). Work history and education are
    de-duplicated against the record (work history by its key fields, education by
    ``_education_matches``), so an overwrite call after the additions call adds nothing
    twice; skills already listed or linked are skipped.
    """
    if fields_to_update is not None:
        proposed_fields = {k: v for k, v in proposed_fields.items() if k in fields_to_update}

    add_fields: dict = {}
    overwrites: list[dict] = []
    for field, proposed in proposed_fields.items():
        if _is_blank(proposed):
            continue
        current = existing.get(field)
        if _is_blank(current):
            add_fields[field] = proposed
            continue
        same = (
            current.strip() == proposed.strip()
            if isinstance(current, str) and isinstance(proposed, str)
            else current == proposed
        )
        if same:
            continue
        if field == "description":
            overwrites.append({
                "field": field,
                "current_length": len(str(current)),
                "proposed_length": len(str(proposed)),
            })
        else:
            overwrites.append({"field": field, "current": current, "proposed": proposed})

    new_wh, new_edu = _new_cv_children(existing_wh, existing_edu, work_history, education)

    present = _skill_set_names(existing_skillset)
    return {
        "additions": {
            "fields": add_fields,
            "work_history": new_wh,
            "education": new_edu,
            "skill_names": [n for n in skill_names if n.lower() not in present],
            "primary_skill_ids": [i for i in primary_ids if i not in existing_primary_ids],
        },
        "overwrites": overwrites,
        "already_present": {
            "work_history": len(work_history) - len(new_wh),
            "education": len(education) - len(new_edu),
            "skill_set": [n for n in skill_names if n.lower() in present],
            "primary_skills": [i for i in primary_ids if i in existing_primary_ids],
        },
    }


@mcp.tool()
def request_file_upload(filename: str, entity: str | None = None, entity_id: int | None = None) -> str:
    """Start a file upload (a CV, document, image or email). Call this before parse_cv, create_candidate_from_cv, attach_cv or attach_file.

    Returns an upload_id, a single-use upload_url (15 minutes) and next_steps to follow.
    Never pass file contents in a tool argument. A CV for a Candidate goes to parse_cv,
    then create_candidate_from_cv or attach_cv; any other file goes to attach_file.

    Args:
        filename: The file's original name exactly as the user attached it (e.g. "Jane_Doe_CV.pdf").
        entity: Optional record the file is for: Candidate, ClientContact, ClientCorporation, JobOrder, Placement or Opportunity (spelled exactly so, case included). Give it with entity_id or not at all.
        entity_id: Optional id of that record.
    """
    unavailable = _uploads_unavailable()
    if unavailable:
        return unavailable
    try:
        sub = resolve_caller_sub()
    except IdentityResolutionError as e:
        return format_response({"error": "identity_resolution_failed", "message": str(e)})
    if entity is not None:
        refused = _unsupported_entity_error(entity)
        if refused:
            return refused
    try:
        upload_id, token, expires_at = upload_store.create(sub, filename, entity, entity_id)
    except UploadError as e:
        return _upload_error(e)

    upload_url = _upload_url(token)
    use_step = _upload_next_step(upload_id, filename, entity, entity_id)
    fallback = (
        f"If curl fails or you cannot run shell commands, call show_upload_box(upload_id='{upload_id}') "
        "so the user can drop the file into the chat. Showing the box replaces this upload URL, "
        "so do not curl the old one afterwards. If no box appears, tell the user the file could not "
        "be sent and stop. Do not paste, retype or base64-encode the file."
    )
    _log_ui_support_once()
    return format_response({
        "upload_id": upload_id,
        "upload_url": upload_url,
        "expires_at": expires_at.isoformat(timespec="seconds"),
        # expires_at is UTC; a tester once read it as local time and thought the link had lapsed.
        "expires_in_seconds": _seconds_until(expires_at),
        "max_bytes": MAX_UPLOAD_BYTES,
        "next_steps": [
            (
                "If the file is in your environment and you can run shell commands, send it "
                "(use its full path on disk, which may carry an extra prefix; the original name is kept): "
                f"curl -sS -X POST -F file=@\"<full path to the attached file>\" {upload_url}"
            ),
            use_step,
            fallback,
        ],
    })


@mcp.tool()
def get_file_upload(upload_id: str) -> str:
    """Check a file upload's status: pending, received, attached or expired.

    Once attached it also reports file_id, attached_entity and attached_entity_id.

    Args:
        upload_id: The id returned by request_file_upload.
    """
    unavailable = _uploads_unavailable()
    if unavailable:
        return unavailable
    try:
        sub = resolve_caller_sub()
    except IdentityResolutionError as e:
        return format_response({"error": "identity_resolution_failed", "message": str(e)})
    try:
        rec = upload_store.get(upload_id, sub)
    except UploadError as e:
        return _upload_error(e)
    result = {
        "upload_id": rec["upload_id"],
        "status": rec["status"],
        "filename": rec["filename"],
        "size": rec["size"],
        "entity": rec["entity"],
        "entity_id": rec["entity_id"],
    }
    if rec["status"] == "attached":
        result["file_id"] = rec["file_id"]
        result["attached_entity"] = rec["attached_entity"]
        result["attached_entity_id"] = rec["attached_entity_id"]
    return format_response(result)


@mcp.tool()
def attach_file(
    entity: str,
    entity_id: int,
    upload_id: str,
    type: str | None = None,
    description: str | None = None,
) -> str:
    """Attach an uploaded file to a record without parsing it (FR-24).

    Entities: Candidate, ClientContact, ClientCorporation, JobOrder, Placement, Opportunity.
    Leads cannot hold files. Set `type` only when a label from that record's list fits
    the document (the error lists the allowed labels, which differ for companies);
    leave it blank rather than force a wrong one. A job description goes on a JobOrder
    with no label. A CV to be parsed uses parse_cv and the CV tools instead.

    Args:
        entity: The record type to attach to, spelled exactly as listed above (case included).
        entity_id: The record's id.
        upload_id: The id from request_file_upload; its status must be 'received'.
        type: Optional file type label (matched ignoring case).
        description: Optional note shown against the file in Bullhorn.
    """
    # The claim is taken up front, for the whole call, as attach_cv does: the status
    # is read under the claim, so an overlapping call gets upload_in_use (or
    # upload_already_attached once this one finishes) and can never double-write.
    # The cost is that a call refused on entity, label or record briefly holds the
    # claim; every path below releases it in the finally.
    upload, error = _load_received_upload(upload_id, claim=True)
    if error:
        return error
    try:
        refused = _unsupported_entity_error(entity)
        if refused:
            return refused
        # P3: Bullhorn does not validate the label itself, so it is checked here.
        label = (type or "").strip() or None
        client = get_client()
        if label is not None:
            try:
                allowed = client.get_file_types(entity)
            except (AuthenticationError, BullhornAPIError, httpx.HTTPError) as e:
                _logger.warning("attach_file: file type list unavailable for %s: %s", entity, e)
                return format_response({
                    "error": "file_types_unavailable",
                    "message": (
                        f"Could not read the allowed file types for {entity}, so the label "
                        f"'{label}' cannot be checked. Nothing was attached."
                    ),
                    "hint": "Retry, or call attach_file again without type.",
                })
            match = next((a for a in allowed if a.lower() == label.lower()), None)
            if match is None:
                return format_response({
                    "error": "invalid_file_type_label",
                    "message": (
                        f"'{label}' is not a file type for {entity}. Nothing was attached."
                    ),
                    "allowed": allowed,
                    "hint": "Pick one of the allowed labels, or leave type blank.",
                })
            label = match
        # P1: a soft-deleted record still answers 200 on /entityFiles, so read the record.
        try:
            record = client.get(
                entity, entity_id,
                fields="id,isDeleted" if client._entity_has_isdeleted(entity) else "id",
            )
        except BullhornAPIError as e:
            # Match the status only: the message also carries the response body,
            # which can contain "404" on a 400/403/500.
            if str(e).startswith("API request failed: 404 "):
                record = None
            else:
                return f"ERROR: {e}"
        if not record or record.get("isDeleted"):
            return format_response({
                "error": "record_not_found",
                "message": f"{entity} {entity_id} was not found (or is deleted). Nothing was attached.",
            })
        # P2 (D7): warn about a file with the same name, but still attach.
        warnings: list[str] = []
        filename = upload["filename"]
        try:
            existing = client.get_entity_files(entity, entity_id)
            same = [
                str(row.get("id")) for row in existing
                if not row.get("isDeleted")
                and (row.get("name") or "").strip().lower() == filename.strip().lower()
            ]
            if same:
                id_word = "file id" if len(same) == 1 else "file ids"
                warnings.append(
                    f"A file named '{filename}' is already on {entity} {entity_id} "
                    f"({id_word} {', '.join(same)}). The new file was added alongside it."
                )
        except (AuthenticationError, BullhornAPIError, httpx.HTTPError) as e:
            # Best effort: no filename or personal data in the log, so the
            # Bullhorn response body (after " - ") is left out.
            _logger.warning(
                "attach_file: could not read existing files of %s %s: %s",
                entity, entity_id, str(e).split(" - ", 1)[0],
            )
        sent_description = (description or "").strip() or None
        result = client.attach_file(
            entity, entity_id, upload["data"], filename,
            client._guess_content_type(upload["extension"]),
            external_id=_FILE_EXTERNAL_ID, file_type=label,
            description=sent_description,
        )
        file_id = (result or {}).get("fileId")
        upload_store.mark_attached(upload_id, file_id, entity, entity_id, label)
        return format_response({
            "attached": True,
            "entity": entity,
            "entity_id": entity_id,
            "file_id": file_id,
            "filename": filename,
            "type": label,
            "description": sent_description,
            "warnings": warnings,
        })
    except (AuthenticationError, BullhornAPIError, httpx.HTTPError) as e:
        return f"ERROR: {e}"
    finally:
        upload_store.release(upload_id)


def _seconds_until(expires_at: datetime) -> int:
    """Whole seconds from now until a UTC deadline (never negative)."""
    return max(0, int((expires_at - datetime.now(timezone.utc)).total_seconds()))


def _upload_box_app_config(base_url: str | None) -> AppConfig:
    """MCP Apps metadata for the upload box resource.

    ``connectDomains`` lets the sandboxed iframe fetch our upload route. Claude
    serves each server's apps from ``{sha256(server url)[:32]}.claudemcpcontent.com``;
    the server url is the MCP endpoint, ``{MCP_BASE_URL}/mcp``. Both are derived
    from MCP_BASE_URL so a different deployment needs no code change. With no
    base URL (stdio) nothing is declared, and the box cannot upload anyway.
    """
    if not base_url:
        return AppConfig(prefers_border=True)
    parsed = urlparse(base_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    server_url = f"{base_url.rstrip('/')}/mcp"
    domain = hashlib.sha256(server_url.encode("utf-8")).hexdigest()[:32] + ".claudemcpcontent.com"
    return AppConfig(csp=ResourceCSP(connect_domains=[origin]), domain=domain, prefers_border=True)


@mcp.resource(
    _UPLOAD_BOX_URI,
    name="upload_box",
    description="In-chat file upload box (MCP App).",
    app=_upload_box_app_config(os.environ.get("MCP_BASE_URL")),
)
def upload_box_resource() -> str:
    """Serve the upload box HTML (packaged beside this module)."""
    # INFO so the next "box stayed blank" report can be checked against the server logs.
    _logger.info("MCP App resource read: %s", _UPLOAD_BOX_URI)
    return _pkg_resources.files("bullhorn_mcp").joinpath("upload_box.html").read_text(encoding="utf-8")


@mcp.tool(app=AppConfig(resource_uri=_UPLOAD_BOX_URI))
def show_upload_box(upload_id: str) -> str | ToolResult:
    """Show an upload box in the chat for a pending file upload, when curl could not send the file.

    Afterwards wait for the user to say the file is uploaded, then call get_file_upload.
    This replaces the earlier upload URL, which stops working.

    Args:
        upload_id: The id returned by request_file_upload.
    """
    unavailable = _uploads_unavailable()
    if unavailable:
        return unavailable
    try:
        sub = resolve_caller_sub()
    except IdentityResolutionError as e:
        return format_response({"error": "identity_resolution_failed", "message": str(e)})
    try:
        rec = upload_store.get(upload_id, sub)
        if rec["status"] == "received":
            # The file is already here; starting over would mean resending it.
            return format_response({
                "error": "upload_already_received",
                "message": f"Upload '{upload_id}' has already received its file, so no upload box is needed.",
                "hint": "Carry on: " + _upload_next_step(
                    upload_id, rec["filename"], rec.get("entity"), rec.get("entity_id"), received=True
                ),
            })
        # The store keeps only token hashes, so the box gets a fresh token for the
        # same ticket; the old URL stops working.
        token, expires_at = upload_store.reissue_token(upload_id, sub)
    except UploadError as e:
        return _upload_error(e)
    payload = format_response({
        "upload_id": upload_id,
        "upload_url": _upload_url(token),
        "filename": rec["filename"],
        "expires_at": expires_at.isoformat(timespec="seconds"),
        "expires_in_seconds": _seconds_until(expires_at),
        "max_bytes": MAX_UPLOAD_BYTES,
        "allowed_extensions": [rec["extension"]],
        "message": (
            "An upload box is now shown in the chat. Wait for the user to drop the file, "
            f"then call get_file_upload(upload_id='{upload_id}'). This box replaces the earlier upload "
            "URL (it no longer works), so do not curl the old one."
        ),
    })
    # One MCP Apps host needed _meta.ui.resourceUri on the call result as well as on the
    # tool definition (ext-apps issue 671), so the result carries it too.
    return ToolResult(content=payload, meta={"ui": {"resourceUri": _UPLOAD_BOX_URI}})


@mcp.tool()
def parse_cv(upload_id: str) -> str:
    """Parse an uploaded CV for you to review before anything is written. Step 1 of the CV flow.

    Bullhorn's parser makes mistakes. Check what it returns against the CV itself and
    note your corrections: names, the current employer (companyName, often left empty),
    job titles with the employer merged in, dates (an ongoing role has no endDate),
    education, and skills that are not in the CV. Then call create_candidate_from_cv
    (new candidate) or attach_cv (existing candidate) with the same upload_id and your
    corrections. The parse is kept with the upload, so the write uses exactly this
    parse and the file is not parsed again. Nothing is written to Bullhorn here.
    Also runs the duplicate check (duplicate_check, with a match_check_id): show the
    consultant every match with who, the percentage and the reasons.

    Args:
        upload_id: The id from request_file_upload, once get_file_upload shows 'received'.

    Returns:
        JSON {"parsed": {confidenceScore, candidate, description_length,
        candidateWorkHistory, candidateEducation, skillList, primarySkills},
        "duplicate_check": null | {match_check_id, matches, ...}}. The HTML
        description is left out (only its length is shown); it is always written
        from the stored parse.
    """
    upload, error = _load_received_upload(upload_id, cv_only=True)
    if error:
        return error
    try:
        client = get_client()
        # The upload keeps its file and now its parse: create or attach needs both.
        parsed = _parse_upload(client, upload)

        dup = _run_match_check(client, profile_from_parse(parsed))
        return format_response({"parsed": _cv_response_view(parsed), "duplicate_check": _public_check(dup)})

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def parse_cv_text(
    content: str,
    content_type: str = "text/plain",
) -> str:
    """Parse pasted CV text for you to review. Nothing is written to Bullhorn.

    Check the result against the CV text and pass your corrections to
    create_candidate_from_cv(content=..., ...). Pasted text is not stored, so that
    call parses it again. Also runs the duplicate check (duplicate_check, with a match_check_id):
    show the consultant every match with who, the percentage and the reasons.

    Args:
        content: Plain text or HTML CV content
        content_type: MIME type: "text/plain" (default) or "text/html"

    Returns:
        JSON {"parsed": {...same view as parse_cv...}, "duplicate_check": null | {match_check_id, matches, ...}}.
    """
    try:
        client = get_client()
        parsed = client.parse_resume_text(content, content_type)

        dup = _run_match_check(client, profile_from_parse(parsed))
        return format_response({"parsed": _cv_response_view(parsed), "duplicate_check": _public_check(dup)})

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_candidate_from_cv(
    upload_id: str | None = None,
    content: str | None = None,
    content_type: str = "text/plain",
    force: bool = False,
    fields_override: dict | None = None,
    work_history: list | None = None,
    education: list | None = None,
    skills: list | None = None,
    primary_skills: list | None = None,
    match_check_id: str | None = None,
) -> str:
    """Create a new Candidate from a CV, written with your corrections to the parse.

    Call parse_cv first and check the parse against the CV. Pass what you corrected:
    fields_override for Candidate fields, and work_history, education, skills or
    primary_skills to replace that whole parsed list (an omitted list uses the parse,
    an empty list writes none). In one call this writes the Candidate, its work
    history, education, skillSet and primarySkills, and attaches the CV file (file
    mode). Nothing is shown for confirmation first: tell the user exactly what the
    response says was written. Stops on a likely or possible duplicate unless force=True:
    show the consultant who, the percentage and the reasons, and offer attach_cv.
    Exactly one of upload_id (file, from request_file_upload) or content (text) is needed.

    Args:
        upload_id: The id from request_file_upload, once get_file_upload shows 'received' (file mode)
        content: Plain text or HTML CV content (text mode)
        content_type: MIME type for text mode. Default: text/plain
        force: Skip duplicate check and create regardless. Default False.
        fields_override: Corrected or extra Candidate fields; they win over the parse.
                         The description always comes from the parse.
        work_history: Corrected CandidateWorkHistory entries (replaces the parsed list).
        education: Corrected CandidateEducation entries (replaces the parsed list).
        skills: Corrected free-text skill names for skillSet (replaces parsed skillList).
        primary_skills: Corrected Bullhorn Skill ids to link (replaces parsed primarySkills).
        match_check_id: The match_check_id from parse_cv or find_duplicate_candidates; with force=True
                        it records the outcome under that check.

    Returns:
        {"created": true, "candidate_id", "written": {fields, description_length,
        work_history, education, skill_set, primary_skills, file}, "warnings",
        "duplicate_check", and "cv_attach_retry" when the file was not attached}.
        If a duplicate is found: {"duplicate_found" or "possible_duplicates": true, "matches", "parsed", "hint"}.
    """
    is_binary = upload_id is not None
    is_text = content is not None

    if not is_binary and not is_text:
        return format_response({
            "error": "input_required",
            "message": "Provide either upload_id (from request_file_upload) for a CV file or content for CV text.",
        })
    if is_binary and is_text:
        return format_response({
            "error": "ambiguous_input",
            "message": "Provide either upload_id or content, not both.",
        })

    corrections = (fields_override, work_history, education, skills, primary_skills, match_check_id)
    if not is_binary:
        return _create_candidate_from_cv(None, None, content, content_type, force, *corrections)
    upload, error = _load_received_upload(upload_id, claim=True, cv_only=True)
    if error:
        return error
    try:
        return _create_candidate_from_cv(upload, upload_id, None, content_type, force, *corrections)
    finally:
        upload_store.release(upload_id)


# Live T43.1 (2026-10-06): PUT /file/Candidate/{id}/raw without externalID gives
# 500 DUPLICATE_VALUE, and fileType is ignored. These two values attach exactly
# like a consultant's upload (type "Original CV", externalID "Portfolio").
_CV_FILE_EXTERNAL_ID = "Portfolio"
# attach_file sends the same externalID for every file; named apart so it does
# not read as CV-only.
_FILE_EXTERNAL_ID = _CV_FILE_EXTERNAL_ID
_CV_FILE_TYPE = "Original CV"

# Keys the parser emits that are never Candidate fields; dropped by name when /meta
# cannot be read, so the two known offenders never reach a GET or a write.
_PARSER_NOISE_FIELDS = ("editHistoryValue", "onboardingReceivedSent")


def _drop_title_to_salutation(metadata: BullhornMetadata, fields: dict) -> tuple[dict, list[str]]:
    """Drop a title key that would resolve to anything but occupation (failure pattern 1).

    Candidate has no title field and on the live tenant the label "Title" is
    namePrefix (the salutation), so a job title sent as title would be resolved into
    namePrefix before _strip_contact_title could see it. Only a tenant alias that maps
    title to occupation is kept. Used by every Candidate write path, so they share one
    rule and one warning. Returns (fields without the dropped keys, the dropped key names).
    """
    dropped = [k for k in fields if _is_title_not_occupation(metadata, k)]
    return {k: v for k, v in fields.items() if k not in dropped}, dropped


def _is_title_not_occupation(metadata: BullhornMetadata, key: object) -> bool:
    """True for a key spelled title that does not resolve to occupation on Candidate."""
    return (
        isinstance(key, str) and key.strip().lower() == "title"
        and next(iter(metadata.resolve_fields("Candidate", {key: None}))) != "occupation"
    )


def _title_dropped_warning(metadata: BullhornMetadata, key: str, source: str = "the Candidate payload") -> str:
    """The one warning for a dropped title key, used by every caller.

    Names the resolved field only when the key resolved somewhere: namePrefix is the
    salutation, any other target (a tenant alias) is named without that gloss. An
    unresolved key comes back from the resolver in whatever spelling it was sent.
    """
    target = next(iter(metadata.resolve_fields("Candidate", {key: None})))
    reason = "Candidate has no title field"
    if target.strip().lower() != "title":
        reason += f" and '{key}' resolves to {target}"
        if target == "namePrefix":
            reason += " (the salutation)"
    return (
        f"Field '{key}' was stripped from {source}: {reason}. "
        "Use 'occupation' for job title or 'namePrefix' for salutation."
    )


_DEFAULTS_SOURCE = "the tenant Candidate defaults (BULLHORN_CANDIDATE_DEFAULTS)"


def _title_name_not_selected_warning(param: str, names: list) -> str:
    """attach_cv: a name spelled title selects no field; point the caller at occupation."""
    return (
        f"{param} {names} selected nothing: Candidate has no title field. "
        "Use 'occupation' for the job title, or 'namePrefix' for the salutation."
    )


def _writable_candidate_fields(metadata: BullhornMetadata, fields: dict) -> tuple[dict, list[str]]:
    """Split ``fields`` into what may be sent to Candidate and the dropped key names.

    Drops keys that are not in /meta/Candidate (the parser's editHistoryValue gives a
    400 on a GET) and keys that are readOnly AND dataSpecialization SYSTEM (system
    managed, not Claude's to set). readOnly alone is too broad: it is set on most
    Candidate fields, including skillSet, which is written in practice (CR46 B1).
    If /meta cannot be read, only the two known parser keys are dropped.
    """
    try:
        meta = {f["name"]: f for f in metadata.get_fields("Candidate")}
    except (AuthenticationError, BullhornAPIError, httpx.HTTPError, ValueError) as exc:
        # ValueError: a /meta body that is not JSON.
        _logger.warning("Candidate /meta unavailable, CV fields filtered by name only: %s", exc)
        meta = {}
    kept: dict = {}
    dropped: list[str] = []
    for key, value in fields.items():
        if meta:
            info = meta.get(key)
            drop = info is None or (info.get("readOnly") is True and info.get("dataSpecialization") == "SYSTEM")
        else:
            drop = key in _PARSER_NOISE_FIELDS
        if drop:
            dropped.append(key)
        else:
            kept[key] = value
    return kept, dropped


def _parse_candidate_block(metadata: BullhornMetadata, parsed: dict) -> dict:
    """The parse's candidate block as writable fields.

    The parse's ``name`` goes first and silently: the MCP computes its own, and a
    warning about the parser's name would only confuse. Other dropped parser keys are
    noise Claude never sent, so they are silent too.
    """
    block = dict(parsed.get("candidate") or {})
    block.pop("name", None)
    kept, _ = _writable_candidate_fields(metadata, block)
    return kept


def _filtered_cv_override(metadata: BullhornMetadata, fields_override: dict, warnings: list[str]) -> dict:
    """Resolve and filter Claude's ``fields_override``; warn about what is not used.

    Unlike the parser's keys, these were asked for, so a dropped one is reported.
    ``description`` and ``name`` never come from Claude (CR43, CR26) and are handled
    before the filter so each gets exactly one message.
    """
    raw, title_dropped = _drop_title_to_salutation(metadata, dict(fields_override))
    warnings.extend(_title_dropped_warning(metadata, k) for k in title_dropped)
    override = metadata.resolve_fields("Candidate", raw)
    if "description" in override:
        # CR43 goal 2: the description is the parser's rendering of the CV itself.
        override.pop("description")
        warnings.append("fields_override 'description' was ignored: the description always comes from the parsed CV.")
    if "name" in override:
        override.pop("name")
        warnings.append(_name_replaced_warning("Candidate"))
    if isinstance(override.get("skillSet"), list):
        override["skillSet"] = _skill_set_text(override["skillSet"])
    kept, dropped = _writable_candidate_fields(metadata, override)
    if dropped:
        warnings.append(f"fields_override keys not writable on Candidate, ignored: {dropped}")
    return kept


def _current_company_name(work_history: list | None) -> str | None:
    """The companyName of the current work history entry, if it has one.

    Current = the latest startDate. endDate is ignored: the parser sets it to the
    parse date on ongoing roles (CR46 D1, P3). None when the entry has no
    companyName, so a company is only proposed when the CV states it.
    """
    best: dict | None = None
    best_start = None
    for entry in work_history or []:
        if not isinstance(entry, dict):
            continue
        start = entry.get("startDate")
        if isinstance(start, bool) or not isinstance(start, (int, float)):
            continue
        if best_start is None or start > best_start:
            best, best_start = entry, start
    name = (best or {}).get("companyName")
    return name.strip() if isinstance(name, str) and name.strip() else None


def _company_not_proposed_warning(work_history: list | None) -> str | None:
    """A warning when no current company could be picked because no startDate is a number."""
    entries = [e for e in work_history or [] if isinstance(e, dict)]
    if not entries or _current_company_name(entries) is not None:
        return None
    if any(isinstance(e.get("startDate"), (int, float)) and not isinstance(e.get("startDate"), bool) for e in entries):
        return None
    # Roles with no dates at all are a CV fact, not a format mistake: no warning.
    if all(e.get("startDate") is None for e in entries):
        return None
    return (
        "companyName was not proposed from work_history: no entry has a numeric startDate "
        "(epoch milliseconds), so the current employer could not be picked. Pass companyName "
        "in fields_override, or give startDate as epoch milliseconds."
    )


def _create_candidate_from_cv(
    upload: dict | None,
    upload_id: str | None,
    content: str | None,
    content_type: str,
    force: bool,
    fields_override: dict | None,
    work_history: list | None,
    education: list | None,
    skills: list | None,
    primary_skills: list | None,
    match_check_id: str | None = None,
) -> str:
    """Body of create_candidate_from_cv once the input is checked and any upload claimed."""
    try:
        client = get_client()
        metadata = get_metadata()

        if upload is not None:
            parsed = _parse_upload(client, upload)
        else:
            parsed = client.parse_resume_text(content, content_type)

        warnings: list[str] = []
        candidate_data = _parse_candidate_block(metadata, parsed)
        if fields_override:
            candidate_data.update(_filtered_cv_override(metadata, fields_override, warnings))

        # Claude's lists replace the parsed ones; an omitted list uses the parse.
        if work_history is None:
            work_history = parsed.get("candidateWorkHistory") or []
        if education is None:
            education = parsed.get("candidateEducation") or []
        if _is_blank(candidate_data.get("companyName")):
            # D1: the current employer, so the Candidate has one (and the tenant's
            # required companyName is met) without Claude retyping it.
            company = _current_company_name(work_history)
            if company:
                candidate_data["companyName"] = company
            elif (msg := _company_not_proposed_warning(work_history)):
                warnings.append(msg)
        parsed_names, parsed_ids = _split_parsed_skills(parsed)
        given_names, given_ids = _normalize_skills(skills, primary_skills)
        skill_names = given_names if skills is not None else parsed_names
        primary_ids = given_ids if primary_skills is not None else parsed_ids
        # An entry repeated in one list is written once, as in attach_cv.
        given_wh, given_edu = len(work_history), len(education)
        work_history, education = _new_cv_children([], [], work_history, education)
        if len(work_history) < given_wh or len(education) < given_edu:
            warnings.append(
                f"Repeated entries written once: work history {given_wh} entries, {len(work_history)} written; "
                f"education {given_edu} entries, {len(education)} written. Work history entries repeat when "
                "companyName, title and startDate are all the same; education entries when they share a "
                "school, major, certification or credential and nothing they both have differs."
            )

        # The check runs on the corrected names and email (CR43 P5).
        dup = None
        if not force:
            check_errors: list[str] = []
            dup = _run_match_check(client, profile_from_fields(candidate_data, work_history, education), check_errors)
            if dup is None:
                warnings.append(f"Duplicate check could not run: {check_errors[0] if check_errors else 'unknown error'}")
            # attach_cv needs an upload; a CV given as content can only update the record.
            existing_step = (
                f"To add this CV to the existing record call attach_cv(candidate_id={{candidate_id}}, "
                f"upload_id='{upload_id}', match_check_id='{{match_check_id}}')."
                if upload_id else
                "To change the existing record use update_record on Candidate {candidate_id}."
            )
            stop = _duplicate_policy(dup, (
                existing_step + " To create a new Candidate anyway, call "
                "create_candidate_from_cv again with force=True and match_check_id='{match_check_id}'."
            ))
            if stop is not None:
                stop["parsed"] = _cv_response_view(parsed)
                return format_response(stop)

        # Owner stamping
        if "owner" not in candidate_data:
            try:
                caller = resolve_caller(client)
                candidate_data["owner"] = {"id": caller["id"]}
            except IdentityResolutionError as e:
                return format_response({
                    "error": "identity_resolution_failed",
                    "message": str(e),
                    "hint": "Provide an explicit owner in fields_override or check that your email matches a Bullhorn CorporateUser.",
                })

        # Apply tenant defaults
        defaults, defaults_title = _drop_title_to_salutation(metadata, get_candidate_defaults())
        warnings.extend(_title_dropped_warning(metadata, k, _DEFAULTS_SOURCE) for k in defaults_title)
        candidate_data = {**metadata.resolve_fields("Candidate", defaults), **candidate_data}

        # Stamp source with configured MCP value if not already set
        if not candidate_data.get("source"):
            candidate_data["source"] = get_mcp_source()

        resolved = metadata.resolve_fields("Candidate", candidate_data)
        resolved, strip_warnings = _strip_contact_title(resolved, "Candidate")
        warnings.extend(strip_warnings)
        skill_set_written: list[str] = []
        if isinstance(resolved.get("skillSet"), list):
            resolved["skillSet"] = _skill_set_text(resolved["skillSet"])
        if skill_names:
            # Names go in the create payload, one write fewer (CR43 P4).
            resolved["skillSet"], skill_set_written = _merge_skill_set(resolved.get("skillSet"), skill_names)
        resolved = _truncate_against_meta(metadata, "Candidate", resolved)
        if skill_set_written:
            # Report only the names that survived the skillSet maxLength clip.
            kept = _skill_set_names(resolved.get("skillSet"))
            skill_set_written = [n for n in skill_set_written if n.lower() in kept]

        env_required = get_candidate_required()
        if env_required:
            required_resolved = metadata.resolve_fields("Candidate", {k: None for k in env_required})
            missing = [k for k in required_resolved if k not in resolved or resolved[k] is None or resolved[k] == ""]
            if missing:
                return _required_fields_missing_response(missing, "fields_override", from_cv=True)

        computed = _compute_person_name(resolved)
        if computed:
            resolved["name"] = computed

        create_result = client.create("Candidate", resolved)
        candidate_id = create_result["changedEntityId"]

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"

    # The Candidate exists from here on. No failure below, of any type, may hide its
    # id (CR43 goal 5): T40.8 lost Candidate 173063's id to an AttributeError here.
    description = resolved.get("description")
    written: dict = {
        "fields": {k: v for k, v in resolved.items() if k != "description"},
        "description_length": len(description) if isinstance(description, str) else 0,
        "work_history": [],
        "education": [],
        "skill_set": skill_set_written,
        "primary_skills": [],
        "file": None,
    }
    result: dict = {"created": True, "candidate_id": candidate_id, "written": written}
    _log_create_outcome(client, dup, match_check_id, force, candidate_id)
    if upload is not None:
        # Everything from this CV is written below with Claude's corrections; a later
        # attach_cv for this Candidate must only attach the file, never replay the
        # raw parse over those corrections.
        upload_store.mark_created(upload_id, candidate_id)
    try:
        children, child_warnings = _write_candidate_children(
            client, metadata, candidate_id, work_history, education, [], primary_ids, "", [],
        )
        written.update({k: v for k, v in children.items() if k != "skill_set"})
        warnings.extend(child_warnings)

        # Attach CV file (file mode only). On success the upload's bytes are dropped
        # at once (NFR-9); on failure they are kept so the user can retry.
        if upload is not None:
            try:
                content_mime = client._guess_content_type(upload["format"])
                file_attachment = client.attach_file(
                    "Candidate", candidate_id, upload["data"], upload["filename"], content_mime,
                    external_id=_CV_FILE_EXTERNAL_ID, file_type=_CV_FILE_TYPE
                )
                written["file"] = {"file_id": (file_attachment or {}).get("fileId"), "name": upload["filename"], "type": _CV_FILE_TYPE}
                upload_store.mark_attached(upload_id, written["file"]["file_id"], "Candidate", candidate_id, _CV_FILE_TYPE)
            except Exception as exc:
                warnings.append(f"CV file attachment failed: {exc}")
    except Exception as exc:
        _logger.exception("create_candidate_from_cv: failure after Candidate %s was created", candidate_id)
        result["error"] = f"Candidate {candidate_id} was created, but a later step failed: {exc}"

    if warnings:
        result["warnings"] = warnings
    result["duplicate_check"] = _public_check(dup)
    if match_check_id:
        result["passed_match_check_id"] = match_check_id
    if upload is not None and written["file"] is None:
        # The Candidate exists now. Calling this tool again would flag it as a
        # duplicate, and force=True would create a second one, so point the
        # retry at attach_cv on the new record instead.
        result["cv_attach_retry"] = {
            "message": (
                f"Candidate {candidate_id} was created but the CV file was not attached. "
                "Do not call create_candidate_from_cv again for this CV. To retry the "
                "attachment, make the call below (the upload is kept until it expires). "
                "It only attaches the file: everything else was written above."
            ),
            "next_call": f"attach_cv(candidate_id={candidate_id}, upload_id='{upload_id}')",
        }
    return format_response(result)


@mcp.tool()
def attach_cv(
    candidate_id: int,
    upload_id: str,
    fields_to_update: list | None = None,
    fields_override: dict | None = None,
    work_history: list | None = None,
    education: list | None = None,
    skills: list | None = None,
    primary_skills: list | None = None,
    overwrite: list | None = None,
    match_check_id: str | None = None,
) -> str:
    """Attach a CV to an existing Candidate and add what the CV has that the record lacks.

    Call parse_cv first and check the parse against the CV. Corrections work as in
    create_candidate_from_cv (an omitted list uses the parse, an empty list adds none).
    Additions are written straight away: the CV file, new work history and education,
    skill names not yet in skillSet, skill ids not yet linked, and fields that are
    empty on the record. A field that already holds a different value is NOT changed:
    it comes back in pending_overwrites. Show the consultant each one as current vs
    proposed value (description: the two lengths) and ask them to accept or reject
    EACH one, then call again with the same arguments plus overwrite=[the accepted
    fields]; that writes only those and repeats nothing. If they reject all, do not
    call again. With no consultant present (automation), pass overwrite=["all"] on
    the first call; "all" must be the only entry.
    Tell the user exactly what the response says was written.

    Args:
        candidate_id: Bullhorn Candidate ID of the existing record.
        upload_id: The id from request_file_upload, once get_file_upload shows 'received'.
        fields_to_update: Optional list of Candidate field names to consider. Omitted:
                          every parsed field (plus fields_override). Use occupation
                          for the job title: title selects nothing unless the tenant
                          aliases title to occupation.
        fields_override: Corrected or extra Candidate field values; they win over the parse.
                         The description always comes from the parse.
        work_history: Corrected CandidateWorkHistory entries (replaces the parsed list).
        education: Corrected CandidateEducation entries (replaces the parsed list).
        skills: Corrected free-text skill names (replaces parsed skillList).
        primary_skills: Corrected Bullhorn Skill ids (replaces parsed primarySkills).
        overwrite: Names (API name or display label) of the pending overwrites the
                   consultant accepted; only those are written, the rest come back
                   under kept. Use occupation for the job title: a name spelled
                   title selects nothing unless the tenant aliases title to
                   occupation. ["all"] writes every pending overwrite (automation
                   only). Omitted: nothing is overwritten.
        match_check_id: The match_check_id from the duplicate check that led here; the
                        outcome is recorded under it.

    Returns:
        {"committed": true, "candidate_id", "written": {fields, work_history, education,
        skill_set, primary_skills, file}, "already_present", "pending_overwrites"
        (without overwrite), "overwritten" and "kept" (with overwrite), "warnings"}. On a failure
        after the first write: also "partial": true and "error".
    """
    # Every call can write (additions apply at once), so every call claims (CR43 P1).
    upload, error = _load_received_upload(upload_id, claim=True, attached_ok_for=candidate_id, cv_only=True)
    if error:
        return error
    try:
        # Only a Candidate hint is enforced; a hint for another entity is not ours to check.
        hinted = upload["entity_id"] if upload["entity"] == "Candidate" else None
        if hinted is not None and hinted != candidate_id:
            return format_response({
                "error": "upload_candidate_mismatch",
                "message": (
                    f"Upload '{upload_id}' was started for Candidate {hinted}, "
                    f"not Candidate {candidate_id}. Nothing was changed."
                ),
                "hint": (
                    f"If the CV is for Candidate {hinted}, call attach_cv(candidate_id={hinted}, "
                    f"upload_id='{upload_id}'). Otherwise call request_file_upload with the right "
                    "entity='Candidate', entity_id=<id> (or neither) and resend the file."
                ),
            })
        return _attach_cv(
            candidate_id, upload, upload_id, fields_to_update, fields_override,
            work_history, education, skills, primary_skills, overwrite, match_check_id,
        )
    finally:
        upload_store.release(upload_id)


# Fields attach_cv never plans from the parse: identity, the computed name, the
# salutation, and skillSet (appended through the skills logic, never replaced).
_ATTACH_SKIP_FIELDS = frozenset({"id", "name", "title", "skillSet"})
_ATTACH_BASE_FIELDS = "id,firstName,lastName,email,phone,mobile,occupation,companyName,skillSet,status,dateAdded,description"


def _attach_cv(
    candidate_id: int,
    upload: dict,
    upload_id: str,
    fields_to_update: list | None,
    fields_override: dict | None,
    work_history: list | None,
    education: list | None,
    skills: list | None,
    primary_skills: list | None,
    overwrite: list | None,
    match_check_id: str | None = None,
) -> str:
    """Body of attach_cv once the upload is loaded and claimed."""
    if upload.get("created_candidate_id") == candidate_id:
        corrections = (fields_to_update, fields_override, work_history, education, skills, primary_skills)
        return _attach_created_cv_file(
            candidate_id, upload, upload_id, any(c is not None for c in corrections), match_check_id,
        )
    warnings: list[str] = []
    company_warning: str | None = None
    try:
        client = get_client()
        metadata = get_metadata()

        parsed = _parse_upload(client, upload)
        candidate_fields = _parse_candidate_block(metadata, parsed)
        if fields_override:
            candidate_fields.update(_filtered_cv_override(metadata, fields_override, warnings))
        if work_history is None:
            work_history = parsed.get("candidateWorkHistory") or []
        if education is None:
            education = parsed.get("candidateEducation") or []
        if _is_blank(candidate_fields.get("companyName")):
            # D1: a different current company on the record becomes a pending
            # overwrite like occupation; an empty one is an addition.
            company = _current_company_name(work_history)
            if company:
                candidate_fields["companyName"] = company
            else:
                company_warning = _company_not_proposed_warning(work_history)
        proposed_fields = {
            k: v for k, v in candidate_fields.items()
            if k not in _ATTACH_SKIP_FIELDS and isinstance(v, (str, int, float, bool))
        }
        # Clip before planning, so a value written clipped by the additions call is
        # equal on the overwrite call instead of coming back as an overwrite.
        proposed_fields = _truncate_against_meta(metadata, "Candidate", proposed_fields)
        if fields_to_update is not None:
            # Labels resolve as in fields_override ("Job Title" -> occupation).
            # A name spelled title never selects namePrefix (the salutation); it matches nothing.
            api_names = {
                f: "title" if _is_title_not_occupation(metadata, f)
                else next(iter(metadata.resolve_fields("Candidate", {f: None})))
                for f in fields_to_update
            }
            fields_to_update = list(dict.fromkeys(api_names.values()))
            # The warning names fields as the caller sent them.
            title_names = [f for f in api_names if _is_title_not_occupation(metadata, f)]
            unknown = [f for f, api in api_names.items() if api not in proposed_fields and f not in title_names]
            if unknown:
                warnings.append(f"fields_to_update not in the parse or fields_override, ignored: {unknown}")
            if title_names:
                warnings.append(_title_name_not_selected_warning("fields_to_update", title_names))

        parsed_names, parsed_ids = _split_parsed_skills(parsed)
        given_names, given_ids = _normalize_skills(skills, primary_skills)
        skill_names = given_names if skills is not None else parsed_names
        primary_ids = given_ids if primary_skills is not None else parsed_ids

        # Fetch every field the plan compares, or an unfetched filled field would
        # look empty and be written as an "addition" over the real value.
        fetch = list(dict.fromkeys(_ATTACH_BASE_FIELDS.split(",") + list(proposed_fields)))
        existing = client.get("Candidate", candidate_id, fields=",".join(fetch))
        if company_warning and _is_blank(existing.get("companyName")):
            # Only worth saying when the record has no company either.
            warnings.append(company_warning)

        try:
            existing_wh = client.query(
                "CandidateWorkHistory",
                where=f"candidate.id={candidate_id}",
                fields="id," + ",".join(_WORK_HISTORY_KEYS),
                count=500,
            )
        except Exception:
            existing_wh = []
        try:
            existing_edu = client.query(
                "CandidateEducation",
                where=f"candidate.id={candidate_id}",
                fields="id," + ",".join(_EDUCATION_KEYS),
                count=500,
            )
        except Exception:
            existing_edu = []
        existing_primary_ids: list[int] = []
        if primary_ids:
            try:
                linked = client.get_association("Candidate", candidate_id, "primarySkills", fields="id", count=500)
                existing_primary_ids = [r["id"] for r in linked if isinstance(r, dict) and "id" in r]
            except Exception:
                existing_primary_ids = []

        plan = _plan_cv_update(
            existing, proposed_fields, fields_to_update, existing_wh, existing_edu,
            work_history, education, skill_names, primary_ids,
            existing.get("skillSet"), existing_primary_ids,
        )
    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"

    additions = plan["additions"]
    overwrites = plan["overwrites"]
    # CR48: the caller names which pending overwrites the consultant accepted.
    chosen: set[str] = set()
    names = [str(n) for n in (overwrite or []) if not _is_blank(n)]
    if names:
        if all(n.strip().lower() == "all" for n in names):
            chosen = {c["field"] for c in overwrites}
        elif any(n.strip().lower() == "all" for n in names):
            # Fail safe: a mixed list may be a mistake, so nothing is overwritten.
            warnings.append(
                f"overwrite {names} mixes \"all\" with field names, so nothing was overwritten. "
                "Pass [\"all\"] on its own, or only the accepted field names."
            )
        else:
            pending = {c["field"] for c in overwrites}
            try:
                api_names = {
                    n: "title" if _is_title_not_occupation(metadata, n)
                    else next(iter(metadata.resolve_fields("Candidate", {n: None})))
                    for n in names
                }
            except (AuthenticationError, BullhornAPIError) as e:
                return f"ERROR: {e}"
            chosen = {api for api in api_names.values() if api in pending}
            # A name written as an addition (empty on the record) is not an ignored name.
            title_names = [n for n in api_names if _is_title_not_occupation(metadata, n)]
            not_pending = [
                n for n, api in api_names.items()
                if api not in pending and api not in additions["fields"] and n not in title_names
            ]
            if not_pending:
                warnings.append(f"overwrite names that are not pending overwrites, ignored: {not_pending}")
            if title_names:
                warnings.append(_title_name_not_selected_warning("overwrite", title_names))
    written: dict = {"fields": [], "work_history": [], "education": [], "skill_set": [], "primary_skills": [], "file": None}
    result: dict = {"committed": True, "candidate_id": candidate_id, "written": written}

    # From the first write on, no failure may lose what was already written.
    try:
        field_payload = dict(additions["fields"])
        if chosen:
            for change in overwrites:
                if change["field"] not in chosen:
                    continue
                field_payload[change["field"]] = proposed_fields[change["field"]]
        if field_payload:
            field_payload = _truncate_against_meta(metadata, "Candidate", field_payload)
            field_payload, strip_warns = _strip_contact_title(field_payload, "Candidate")
            warnings.extend(strip_warns)
            if "firstName" in field_payload or "lastName" in field_payload:
                computed = _compute_person_name({**existing, **field_payload})
                if computed:
                    field_payload["name"] = computed
            client.update("Candidate", candidate_id, field_payload)
            written["fields"] = list(field_payload.keys())

        children, child_warnings = _write_candidate_children(
            client, metadata, candidate_id,
            additions["work_history"], additions["education"],
            additions["skill_names"], additions["primary_skill_ids"],
            existing.get("skillSet"), existing_primary_ids,
        )
        written.update({k: v for k, v in children.items() if k != "already_present"})
        warnings.extend(child_warnings)

        if upload["status"] == "received":
            # Drop the bytes once Bullhorn has the file (NFR-9); the parse stays on
            # the tombstone so an overwrite call can follow. On failure the bytes are
            # kept and the same call can be repeated: nothing above is written twice.
            try:
                content_mime = client._guess_content_type(upload["format"])
                file_attachment = client.attach_file(
                    "Candidate", candidate_id, upload["data"], upload["filename"], content_mime,
                    external_id=_CV_FILE_EXTERNAL_ID, file_type=_CV_FILE_TYPE
                )
                written["file"] = {"file_id": (file_attachment or {}).get("fileId"), "name": upload["filename"], "type": _CV_FILE_TYPE}
                upload_store.mark_attached(upload_id, written["file"]["file_id"], "Candidate", candidate_id, _CV_FILE_TYPE)
            except Exception as exc:
                warnings.append(
                    f"CV file attachment failed: {exc}. Retry with attach_cv(candidate_id={candidate_id}, "
                    f"upload_id='{upload_id}'); the upload is kept until it expires."
                )
        else:
            written["file"] = {"file_id": upload.get("file_id"), "name": upload["filename"], "type": upload.get("file_type"), "already_attached": True}
    except Exception as exc:
        _logger.exception("attach_cv: failure part way through writing Candidate %s", candidate_id)
        result["partial"] = True
        result["error"] = f"Writing to Candidate {candidate_id} stopped part way: {exc}"

    _log_attached(match_check_id, candidate_id, written)
    already = plan["already_present"]
    if any(already.values()):
        result["already_present"] = already
    if names:
        result["overwritten"] = [c["field"] for c in overwrites if c["field"] in chosen and c["field"] in written["fields"]]
        kept = [
            {k: v for k, v in c.items() if k != "proposed" and k != "proposed_length"}
            for c in overwrites if c["field"] not in chosen
        ]
        if kept:
            result["kept"] = kept
    elif overwrites:
        result["pending_overwrites"] = overwrites
        result["hint"] = (
            "These fields already hold a different value and were NOT changed. Show the consultant "
            "each one as current vs proposed value (description: the two lengths) and ask them to "
            "accept or reject EACH one, then call attach_cv again with the same arguments plus "
            "overwrite=[the accepted fields]. If they reject all, do not call again. Nothing above "
            "will be added twice."
        )
    if warnings:
        result["warnings"] = warnings
    return format_response(result)


def _log_attached(match_check_id: str | None, candidate_id: int, written: dict) -> None:
    """D12: log ``attached_to`` under the given match_check_id after a call that wrote something."""
    file_info = written.get("file") or {}
    wrote = any(written.get(k) for k in ("fields", "work_history", "education", "skill_set", "primary_skills")) or (
        bool(file_info) and not file_info.get("already_attached")
    )
    if wrote:
        _log_match_outcome(get_client(), match_check_id, "attached_to", candidate_id)


def _attach_created_cv_file(
    candidate_id: int, upload: dict, upload_id: str, had_corrections: bool, match_check_id: str | None = None,
) -> str:
    """attach_cv for the Candidate create_candidate_from_cv made from this upload: the file only.

    The create already wrote the fields, work history, education and skills with
    Claude's corrections. Planning again from the stored parse would add the raw
    parser entries next to the corrected ones and offer to revert the corrected
    fields (CR43 review C1), so nothing but the file is written here.
    """
    warnings: list[str] = []
    if had_corrections:
        warnings.append(
            "Corrections were ignored: this Candidate was created from this CV and already holds "
            "what was written then. Use update_record to change it."
        )
    written: dict = {"fields": [], "work_history": [], "education": [], "skill_set": [], "primary_skills": [], "file": None}
    result: dict = {"committed": True, "candidate_id": candidate_id, "written": written}
    if upload["status"] != "received":
        written["file"] = {"file_id": upload.get("file_id"), "name": upload["filename"], "type": upload.get("file_type"), "already_attached": True}
    else:
        try:
            client = get_client()
            content_mime = client._guess_content_type(upload["format"])
            file_attachment = client.attach_file(
                "Candidate", candidate_id, upload["data"], upload["filename"], content_mime,
                external_id=_CV_FILE_EXTERNAL_ID, file_type=_CV_FILE_TYPE
            )
            written["file"] = {"file_id": (file_attachment or {}).get("fileId"), "name": upload["filename"], "type": _CV_FILE_TYPE}
            upload_store.mark_attached(upload_id, written["file"]["file_id"], "Candidate", candidate_id, _CV_FILE_TYPE)
        except Exception as exc:
            warnings.append(
                f"CV file attachment failed: {exc}. Retry with attach_cv(candidate_id={candidate_id}, "
                f"upload_id='{upload_id}'); the upload is kept until it expires."
            )
    _log_attached(match_check_id, candidate_id, written)
    if warnings:
        result["warnings"] = warnings
    return format_response(result)


@mcp.tool()
def get_entity_fields(
    entity: str,
    label: str | None = None,
    api_name: str | None = None,
) -> str:
    """Query field metadata for a Bullhorn entity type, with optional label resolution.

    Args:
        entity: Entity type (e.g. ClientContact, ClientCorporation, JobOrder)
        label: Display label to resolve to its API field name (e.g. "Consultant")
        api_name: API field name to resolve to its display label (e.g. "recruiterUserID")

    Returns:
        If neither label nor api_name: JSON array of all fields with name, label, type, required.
        If label provided: JSON object with the resolved api_name (null if not found).
        If api_name provided: JSON object with the resolved label (null if not found).

    Examples:
        - get_entity_fields(entity="ClientContact") - List all fields
        - get_entity_fields(entity="ClientContact", label="Consultant") - Resolve label -> API name
        - get_entity_fields(entity="ClientContact", api_name="recruiterUserID") - Resolve API name -> label

    Returns all fields for any supported entity — use to discover field names before calling update_record, search_entities, query_entities, or create tools.
    """
    if (name_error := _entity_name_error(entity)) is not None:
        return name_error
    try:
        metadata = get_metadata()

        if label is not None:
            resolved = metadata.resolve_label_to_api(entity, label)
            return format_response({"label": label, "api_name": resolved})

        if api_name is not None:
            resolved = metadata.resolve_api_to_label(entity, api_name)
            return format_response({"api_name": api_name, "label": resolved})

        # readOnly, dataSpecialization and maxLength are for server-side filtering and
        # clipping; leaving them out keeps this tool's output and token cost unchanged.
        hidden = ("readOnly", "dataSpecialization", "maxLength")
        fields = [{k: v for k, v in f.items() if k not in hidden} for f in metadata.get_fields(entity)]
        return format_response(fields)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def bulk_import(companies: list, contacts: list) -> str:
    """Import a batch of companies and contacts into Bullhorn CRM.

    Companies are processed first (with duplicate detection), then contacts
    (with company resolution, owner resolution, and duplicate detection).
    Halts after 3 consecutive create errors to surface systemic issues.

    Args:
        companies: List of company field dicts. Each must include "name".
                   Standard fields: name, status, phone, address, industry, etc.
                   Example: [{"name": "Acme Ltd", "status": "Prospect"}]
        contacts: List of contact field dicts. Required keys: owner.
                  Use "company_name" (str) to reference a company by name,
                  or "clientCorporation" ({"id": <int>}) to reference by ID.
                  owner accepts either {"id": int} or a consultant name string.
                  Example: [{"firstName": "Jane", "lastName": "Doe",
                             "company_name": "Acme Ltd", "owner": "Mary Lyons"}]

    Returns:
        JSON object: {
            "halted": bool,
            "summary": {
                "companies": {"created": int, "existing": int, "flagged": int, "failed": int},
                "contacts": {"created": int, "existing": int, "flagged": int, "failed": int}
            },
            "details": {"companies": [...], "contacts": [...]}
        }

    Examples:
        - bulk_import(
            companies=[{"name": "Acme", "status": "Prospect"}],
            contacts=[{"firstName": "Jane", "lastName": "Doe",
                       "company_name": "Acme", "owner": "Mary Lyons"}]
          )
    """
    try:
        # CR10 owner stamping intentionally does not apply here — bulk_import callers must supply owner explicitly per contact.
        importer = BulkImporter(get_client(), get_metadata())
        result = importer.process(companies, contacts)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


def _load_valid_note_actions(metadata: BullhornMetadata) -> set[str] | None:
    """Load and cache valid Note action picklist values from Bullhorn metadata.

    Returns the set of valid values, or None if metadata is unavailable.
    """
    global _valid_note_actions
    if _valid_note_actions is not None:
        return _valid_note_actions
    try:
        fields_meta = metadata.get_fields("Note")
        action_field = next((f for f in fields_meta if f.get("name") == "action"), None)
        if action_field:
            options = action_field.get("options", [])
            values = {o.get("value") for o in options if o.get("value")}
            if values:
                _valid_note_actions = values
                return _valid_note_actions
    except Exception:
        pass
    return None


def _validate_shortlist_status_once(metadata: BullhornMetadata, configured_status: str) -> None:
    """Warn once per process if the configured shortlist status is not in the picklist."""
    global _shortlist_status_validated
    if _shortlist_status_validated:
        return
    _shortlist_status_validated = True
    try:
        fields_meta = metadata.get_fields("JobSubmission")
        status_field = next(
            (f for f in fields_meta if f.get("name") == "status"), None
        )
        if status_field:
            valid = [o.get("value") for o in status_field.get("options", [])]
            if valid and configured_status not in valid:
                _logger.warning(
                    "BULLHORN_SHORTLIST_STATUS=%r is not in the JobSubmission status "
                    "picklist for this instance. Valid values: %s",
                    configured_status,
                    valid,
                )
    except Exception:
        pass


def _shortlist_one(
    job_id: int,
    candidate_id: int,
    resolved_status: str,
    resolved_fields: dict,
    resolved_sending_user: dict | None,
    client: BullhornClient,
) -> dict:
    """Create one JobSubmission, checking for an existing record first.

    Returns a plain dict (not JSON string). Callers wrap with format_response.
    """
    existing = client.query(
        "JobSubmission",
        where=f"candidate.id={candidate_id} AND jobOrder.id={job_id}",
        fields="id,status,dateAdded,sendingUser",
    )
    if existing:
        return {"duplicate": True, "existing": existing[0]}

    payload: dict[str, Any] = {
        "candidate": {"id": candidate_id},
        "jobOrder": {"id": job_id},
        "status": resolved_status,
    }
    payload.update({k: v for k, v in resolved_fields.items() if k != "status"})

    if "dateWebResponse" not in payload:
        payload["dateWebResponse"] = int(time.time() * 1000)

    if resolved_sending_user is not None and "sendingUser" not in payload:
        payload["sendingUser"] = resolved_sending_user

    result = client.create("JobSubmission", payload)
    return {"duplicate": False, **result}


@mcp.tool()
def shortlist_candidate(
    job_id: int,
    candidate_id: int,
    status: str | None = None,
    fields: dict | None = None,
) -> str:
    """Shortlist a candidate to a job by creating a JobSubmission record in Bullhorn.

    Performs a duplicate pre-check: if a JobSubmission already exists for this
    (candidate, job) pair, returns the existing record with duplicate=true and
    does not create a second submission.

    The 'Added By' (sendingUser) is auto-stamped to the authenticated MCP user.
    In stdio mode where identity resolution is unavailable, it falls back to the
    API service account.

    Args:
        job_id: Bullhorn JobOrder ID.
        candidate_id: Bullhorn Candidate ID.
        status: JobSubmission status string. Defaults to BULLHORN_SHORTLIST_STATUS
                env var (default "Shortlisted"). Must match a configured status
                in your Bullhorn instance.
        fields: Optional dict of additional JobSubmission field names or labels.
                Accepts API names and metadata labels. Caller values win on conflict
                with auto-stamped fields (sendingUser, dateWebResponse).

    Returns:
        JSON object with changedEntityId, changeType, data, and duplicate flag.
        If duplicate=true, the existing record is returned under "existing" and
        no new record is created.

    Examples:
        - shortlist_candidate(job_id=10, candidate_id=20)
        - shortlist_candidate(job_id=10, candidate_id=20, status="Internal Review")
        - shortlist_candidate(job_id=10, candidate_id=20, fields={"source": "Web"})
    """
    if not isinstance(job_id, int) or job_id <= 0:
        return format_response({
            "error": "invalid_argument",
            "message": "job_id must be a positive integer.",
        })
    if not isinstance(candidate_id, int) or candidate_id <= 0:
        return format_response({
            "error": "invalid_argument",
            "message": "candidate_id must be a positive integer.",
        })

    try:
        resolved_status = status or get_shortlist_status()
        client = get_client()
        metadata = get_metadata()

        _validate_shortlist_status_once(metadata, resolved_status)

        resolved_fields = metadata.resolve_fields("JobSubmission", fields or {})

        sending_user: dict | None = None
        try:
            caller = resolve_caller(client)
            sending_user = {"id": caller["id"]}
        except IdentityResolutionError:
            _logger.warning(
                "Identity resolution unavailable; sendingUser will default to API service account."
            )

        result = _shortlist_one(
            job_id, candidate_id, resolved_status, resolved_fields, sending_user, client
        )
        if not result.get("duplicate"):
            amplify_log.record_match("shortlist_candidate", job_id)
        return format_response(result)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def shortlist_candidates(
    job_id: int,
    candidate_ids: list[int],
    status: str | None = None,
    fields: dict | None = None,
) -> str:
    """Shortlist multiple candidates to the same job in one operation.

    Calls the same logic as shortlist_candidate for each candidate_id. Identity
    resolution runs once for the batch, not per candidate.

    Returns a structured response with per-candidate status ("created",
    "duplicate", or "error") and a summary count.

    Args:
        job_id: Bullhorn JobOrder ID.
        candidate_ids: List of Bullhorn Candidate IDs to shortlist.
        status: JobSubmission status string. Defaults to BULLHORN_SHORTLIST_STATUS
                env var (default "Shortlisted").
        fields: Optional dict of additional JobSubmission fields applied to
                every candidate in the batch.

    Returns:
        JSON object with job_id, results list, and summary counts.

    Examples:
        - shortlist_candidates(job_id=10, candidate_ids=[20, 21, 22])
        - shortlist_candidates(job_id=10, candidate_ids=[20, 21], status="Internal Review")
    """
    if not isinstance(job_id, int) or job_id <= 0:
        return format_response({
            "error": "invalid_argument",
            "message": "job_id must be a positive integer.",
        })

    try:
        resolved_status = status or get_shortlist_status()
        client = get_client()
        metadata = get_metadata()

        _validate_shortlist_status_once(metadata, resolved_status)

        resolved_fields = metadata.resolve_fields("JobSubmission", fields or {})

        sending_user: dict | None = None
        try:
            caller = resolve_caller(client)
            sending_user = {"id": caller["id"]}
        except IdentityResolutionError:
            _logger.warning(
                "Identity resolution unavailable; sendingUser will default to API service account."
            )

        results = []
        created = duplicates = errors = 0

        for cid in candidate_ids:
            try:
                if not isinstance(cid, int) or cid <= 0:
                    errors += 1
                    results.append({
                        "candidate_id": cid,
                        "status": "error",
                        "error": "candidate_id must be a positive integer.",
                    })
                    continue
                outcome = _shortlist_one(
                    job_id, cid, resolved_status, resolved_fields, sending_user, client
                )
                if outcome.get("duplicate"):
                    duplicates += 1
                    results.append({
                        "candidate_id": cid,
                        "status": "duplicate",
                        "submission_id": outcome["existing"]["id"],
                    })
                else:
                    created += 1
                    results.append({
                        "candidate_id": cid,
                        "status": "created",
                        "submission_id": outcome["changedEntityId"],
                    })
            except (AuthenticationError, BullhornAPIError) as e:
                errors += 1
                results.append({
                    "candidate_id": cid,
                    "status": "error",
                    "error": str(e),
                })

        if created > 0:
            amplify_log.record_match("shortlist_candidates", job_id)

        return format_response({
            "job_id": job_id,
            "results": results,
            "summary": {"created": created, "duplicates": duplicates, "errors": errors},
        })

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_notes_for_entity(
    entity: str,
    entity_id: int,
    limit: int = 50,
    start: int = 0,
    fields: str | None = None,
    order_by: str = "-dateAdded",
    include_deleted: bool = False,
) -> str:
    """Fetch all notes attached to a specific Bullhorn record.

    This is the correct tool for "what are the notes on candidate X / job Y / contact Z".
    Do NOT use query_entities(entity="Note") — Note does not support /query. Do NOT
    rely on search_entities(entity="Note") to filter by record ID — Lucene by subject-entity
    ID is unreliable on /search/Note. Use this tool instead.
    For entity="ClientCorporation", this returns the notes of the company's
    contacts (Bullhorn has no company-level note).

    Args:
        entity: One of "Candidate", "ClientContact", "ClientCorporation",
            "JobOrder", "Placement", "Lead", or "Opportunity"
        entity_id: Bullhorn ID of the record whose notes to fetch
        limit: Maximum number of notes (1-500, default 50)
        start: Pagination offset (default 0)
        fields: Comma-separated Note fields to return. Default includes id, action,
            comments, dateAdded, commentingPerson, personReference, jobOrder,
            clientCorporation, isDeleted.
        order_by: Sort field with optional leading "-" for descending (default "-dateAdded").
        include_deleted: If True, include soft-deleted notes. Default False.

    Returns:
        JSON object with ``data`` (array of note dicts) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        Click-to-call telemetry tags are stripped from the comments field and
        moved to a sibling ``call_metadata`` list. When ``has_more`` is true,
        call again with ``start=<next_start>`` for the next page.
        ``next_start`` is always the raw Bullhorn page offset; when
        ``include_deleted=False`` (the default), soft-deleted notes occupy
        Bullhorn offsets but are excluded from ``data``, so
        ``pagination.count`` may be less than ``next_start - start``.
        Always use ``next_start`` directly — do not compute it as
        ``start + count``.

    Examples:
        - get_notes_for_entity("Candidate", 169020) - All notes on a candidate
        - get_notes_for_entity("JobOrder", 12345, limit=10, order_by="dateAdded")
        - get_notes_for_entity("ClientContact", 54321, include_deleted=True)
    """
    try:
        client = get_client()

        if entity not in _NOTE_TARGET_ENTITIES:
            return format_response({
                "error": "invalid_entity",
                "message": (
                    f"get_notes_for_entity does not support entity '{entity}'. "
                    f"Supported: {', '.join(sorted(_NOTE_TARGET_ENTITIES))}."
                ),
            })

        resolved_fields = fields if fields is not None else _NOTE_DEFAULT_FIELDS
        meta = client.get_association_with_meta(
            entity,
            entity_id,
            _note_association(entity),
            fields=resolved_fields,
            count=limit,
            start=start,
            order_by=order_by,
        )

        raw_notes = meta["data"]
        # raw_page_count drives offset arithmetic so next_start always advances
        # past the current Bullhorn page (including any soft-deleted entries).
        raw_page_count = len(raw_notes)
        notes = raw_notes if include_deleted else [n for n in raw_notes if not n.get("isDeleted")]

        cleaned_notes = []
        for note in notes:
            note = dict(note)
            raw_comments = note.get("comments") or ""
            if raw_comments:
                cleaned, tags = _strip_cc_telemetry(raw_comments)
                note["comments"] = cleaned
                if tags:
                    note["call_metadata"] = tags
            cleaned_notes.append(note)

        total = meta.get("total")
        has_more = (start + raw_page_count) < total if total is not None else raw_page_count == limit
        next_start = start + raw_page_count if has_more else None
        return format_response({
            "data": cleaned_notes,
            "pagination": {
                "total": total,
                "start": start,
                "count": len(cleaned_notes),
                "has_more": has_more,
                "next_start": next_start,
            },
        })

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def search_notes(
    query: str,
    entity_filter: dict | None = None,
    limit: int = 20,
    start: int = 0,
    fields: str | None = None,
) -> str:
    """Search notes by content using Lucene full-text search.

    Use this tool when you want to find notes mentioning a phrase across the
    entire database (e.g. "visa sponsorship", "counter offer"). For fetching
    all notes on a specific record, use get_notes_for_entity instead — it is
    more reliable and efficient for that use case.

    When entity_filter is provided the search runs against that record's notes
    directly and is reliable. Without entity_filter it uses Bullhorn's Lucene
    /search/Note route, which on this account returns no documents for any query,
    including phrases present in thousands of notes. When that is detected the
    response carries a ``warnings`` key, and an empty ``data`` says nothing about
    whether matching notes exist. Routes that do return data:
      - list_contacts / list_candidates / list_jobs with note_action="<action>",
        to find the PARENT records carrying a given note action
      - a nested query such as notes.action:"BD Call" via search_entities on the
        parent entity (multi-word values must be double-quoted)
      - entity_filter below, or get_notes_for_entity, for one record's notes

    Args:
        query: Keyword to search for in note comments (case-insensitive substring
            when entity_filter is provided; Lucene syntax when searching globally)
        entity_filter: Optional dict to narrow results to notes attached to a
            specific record. Format: {"type": "Candidate", "id": 169020}. id is the record's numeric ID.
            Supported types: Candidate, ClientContact, ClientCorporation,
            JobOrder, Placement, Lead, Opportunity.
            When provided, fetches all notes for that record and keyword-filters
            them locally — reliable regardless of Lucene index configuration.
            For type="ClientCorporation" this searches the notes of the
            company's contacts (Bullhorn has no company-level note).
        limit: Maximum number of results (1-500, default 20)
        start: Pagination offset (default 0)
        fields: Comma-separated Note fields to return. Default includes id, action,
            comments, dateAdded, commentingPerson, personReference, jobOrder,
            placements, leads, opportunities, isDeleted. Note: clientCorporation
            is not available on /search/Note — use get_notes_for_entity if you
            need that field.

    Returns:
        JSON object with ``data`` (array of note dicts) and ``pagination``
        (``total``, ``start``, ``count``, ``has_more``, ``next_start``).
        Click-to-call telemetry tags are stripped from comments and moved to a
        ``call_metadata`` sibling field. When ``has_more`` is true, call again
        with ``start=<next_start>`` for the next page.

    Examples:
        - search_notes("visa sponsorship") - Find all notes mentioning visa sponsorship
        - search_notes("counter offer", entity_filter={"type": "Candidate", "id": 169020})
        - search_notes("references", limit=50)
    """
    stripped_query = (query or "").strip()
    if not stripped_query or stripped_query == "*":
        return format_response({
            "error": "invalid_query",
            "message": (
                "search_notes requires a non-empty keyword query. "
                "Bullhorn's /search/Note rejects bare '*'. "
                "To fetch all notes on a specific record use "
                "get_notes_for_entity(entity, entity_id) instead."
            ),
        })

    filter_error, filter_type, filter_id = _check_note_filter(entity_filter)
    if filter_error is not None:
        return filter_error

    try:
        client = get_client()
        warnings: list[str] = []

        if filter_type is not None and filter_id is not None:
            # Entity-scoped path: fetch all notes for the record via association
            # endpoint, then keyword-filter in Python. Reliable on all tenants
            # regardless of Lucene index configuration.
            resolved_fields = fields if fields is not None else _NOTE_DEFAULT_FIELDS
            all_notes = client.get_association(
                filter_type,
                filter_id,
                _note_association(filter_type),
                fields=resolved_fields,
                count=500,
            )
            all_notes = [n for n in all_notes if not n.get("isDeleted")]
            keyword = stripped_query.lower()
            matched = [
                n for n in all_notes
                if keyword in (n.get("comments") or "").lower()
            ]
            notes = matched[start: start + limit]
            total_matched = len(matched)
            has_more = (start + limit) < total_matched
            next_start = start + limit if has_more else None
            pagination: dict = {
                "total": total_matched,
                "start": start,
                "count": len(notes),
                "has_more": has_more,
                "next_start": next_start,
            }
        else:
            resolved_fields = fields if fields is not None else _NOTE_SEARCH_DEFAULT_FIELDS
            note_meta = client.search_with_meta(
                "Note",
                query=stripped_query,
                fields=resolved_fields,
                count=limit,
                start=start,
            )
            notes = note_meta["data"]
            envelope = _paginate_envelope(note_meta, start, limit)
            pagination = envelope["pagination"]

            # An empty result from this route is ambiguous: it means either "no
            # matches" or "this route does not return documents on this account".
            # Probe once to tell the two apart, so an unusable route is never
            # rendered as a factual answer about the caller's data.
            if not notes and not pagination["total"]:
                if client.note_search_returns_results() is False:
                    warnings.append(_NOTE_INDEX_EMPTY_WARNING)

        # Strip CC telemetry
        cleaned_notes = []
        for note in notes:
            note = dict(note)
            raw_comments = note.get("comments") or ""
            if raw_comments:
                cleaned, tags = _strip_cc_telemetry(raw_comments)
                note["comments"] = cleaned
                if tags:
                    note["call_metadata"] = tags
            cleaned_notes.append(note)

        response: dict = {"data": cleaned_notes, "pagination": pagination}
        if warnings:
            response["warnings"] = warnings
        return format_response(response)

    except (AuthenticationError, BullhornAPIError) as e:
        return f"ERROR: {e}"


_PERPLEXITY_MAX_QUERIES = 5
_PERPLEXITY_SNIPPET_CHARS = 300


@mcp.tool()
def people_search_perplexity(
    queries: list[str],
    max_results: int = 10,
) -> str:
    """Searches a dedicated index for individual profiles and employee data. Returns information including names, job titles, companies, and profile URLs. Use this tool ONLY when the user specifically wants individual employee lookups, career history, or people who match work-related criteria (e.g., listing employees at a company by location). This tool is strongest for sourcing or mapping multiple people who match criteria: population-shaped queries (role plus location or sector) return many precise matches. For a single specific named individual or a company's specific office-holder, prefer a general web search first and fall back to this tool if the results are unsatisfactory. Results are a snapshot and may not reflect a person's current role.

    There is no paging: to see more people, re-call with a higher max_results or vary the query.

    Args:
        queries: 1 to 5 search queries, e.g. ["financial controller Dublin"].
            Results across all queries come back as one merged, ranked list.
        max_results: Total results across all queries (1-50, default 10)
    """
    # CR38: external source, isolated from Bullhorn. Validate before any HTTP call.
    if not queries:
        return format_response({
            "error": "queries_required",
            "message": "Provide at least one query.",
        })
    if len(queries) > _PERPLEXITY_MAX_QUERIES:
        return format_response({
            "error": "too_many_queries",
            "message": f"At most {_PERPLEXITY_MAX_QUERIES} queries per call. Got: {len(queries)}",
        })
    if any(not isinstance(q, str) or not q.strip() for q in queries):
        return format_response({
            "error": "blank_query",
            "message": "Every query must be a non-empty string.",
        })
    max_results = max(1, min(50, max_results))

    # Read at call time, never at import: a missing key must not stop the server.
    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        return format_response({
            "error": "perplexity_key_not_configured",
            "message": "PERPLEXITY_API_KEY is not set on the server.",
        })

    try:
        raw = search_people(api_key, queries, max_results=max_results)
    except PerplexityError as e:
        return format_response({"error": "perplexity_error", "message": str(e)})

    results = []
    for item in raw:
        snippet = item.get("snippet")
        if not isinstance(snippet, str):
            snippet = ""
        if len(snippet) > _PERPLEXITY_SNIPPET_CHARS:
            snippet = snippet[:_PERPLEXITY_SNIPPET_CHARS].rstrip() + "..."
        row = {
            "title": item.get("title"),
            "url": item.get("url"),
            "snippet": snippet,
            "last_updated": item.get("last_updated"),
        }
        # People mode usually omits date; only surface it when present.
        if item.get("date"):
            row["date"] = item["date"]
        results.append(row)

    return format_response({
        "queries": queries,
        "count": len(results),
        "note": (
            "Results are a single merged, ranked list across all queries, capped at "
            "max_results total. Source: Perplexity people index (external, not Bullhorn)."
        ),
        "results": results,
    })


# CR50 F2: one page of a file's extracted text, in characters.
_FILE_TEXT_PAGE = 20000


@mcp.tool()
def get_file_text(
    entity: str,
    entity_id: int,
    file_id: int,
    offset: int = 0,
) -> str:
    """Read the full text of a file on a record, one page at a time. Use when a record's file preview says description_truncated and the task needs the full text.

    Args:
        entity: The record type the file is on (Candidate, ClientContact, ClientCorporation, JobOrder, Placement or Opportunity).
        entity_id: The record's id.
        file_id: The file's id, as shown in the record's file list.
        offset: Character to start from (default 0). Pass next_offset from the previous page to continue.
    """
    refused = _unsupported_entity_error(entity)
    if refused:
        return refused
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        return format_response({
            "error": "invalid_offset",
            "message": f"offset must be a whole number of 0 or more, got {offset!r}.",
        })
    try:
        rows = get_client().get_entity_files(entity, entity_id)
    except BullhornAPIError as e:
        # Match the status only: the message also carries the response body.
        if str(e).startswith("API request failed: 404 "):
            return format_response({
                "error": "record_not_found",
                "message": f"{entity} {entity_id} was not found.",
            })
        return f"ERROR: {e}"
    except AuthenticationError as e:
        return f"ERROR: {e}"
    row = next((r for r in rows if r.get("id") == file_id), None)
    if row is None:
        return format_response({
            "error": "file_not_found",
            "message": f"{entity} {entity_id} has no file with id {file_id}.",
            "files": [{"id": r.get("id"), "name": r.get("name"), "isDeleted": r.get("isDeleted")} for r in rows],
        })
    text = row.get("description")
    text = text if isinstance(text, str) else ""
    length = len(text)
    if offset > 0 and offset >= length:
        return format_response({
            "error": "invalid_offset",
            "message": f"offset {offset} is past the end of the text (length {length}).",
            "length": length,
        })
    end = offset + _FILE_TEXT_PAGE
    result = {
        "entity": entity,
        "entity_id": entity_id,
        "file_id": file_id,
        "name": row.get("name"),
        "type": row.get("type"),
        "isDeleted": row.get("isDeleted"),
        "length": length,
        "offset": offset,
        "text": text[offset:end],
        "next_offset": end if end < length else None,
    }
    if length == 0:
        result["note"] = "Bullhorn holds no text for this file (for example an image or an email)."
    return format_response(result)


def _usage_admin_error() -> str | None:
    """Return None when the caller may read the API usage log, else a not_authorized envelope (CR51).

    stdio is the operator's own machine, so it is allowed. Over HTTP the caller's
    email must be listed in BULLHORN_USAGE_ADMINS (comma-separated, read per call).
    A missing token is never an admin, whatever the list holds.
    """
    if _transport_mode == "stdio":
        return None
    user = call_context.current_user()
    if user != call_context.NONE:
        admins = {a.strip().lower() for a in os.environ.get("BULLHORN_USAGE_ADMINS", "").split(",")}
        admins.discard("")
        if user in admins:
            return None
    return format_response({
        "error": "not_authorized",
        "message": "This tool is limited to usage admins. Ask the server owner to add your email to BULLHORN_USAGE_ADMINS.",
    })


def _parse_report_args(
    start_date: str | None,
    end_date: str | None,
    group_by: list[str] | str | None,
    timezone: str,
    valid_keys: tuple[str, ...],
    default_keys: list[str],
) -> str | tuple[date, date, list[str]]:
    """Validate the date, timezone and group_by arguments shared by the report tools.

    Returns an invalid_argument envelope (a str) or the parsed (start, end, keys).
    """

    def invalid(message: str) -> str:
        return format_response({"error": "invalid_argument", "message": message})

    try:
        zone = ZoneInfo(timezone)
    except Exception:
        return invalid(f"timezone {timezone!r} is not a valid IANA zone name, for example Europe/Dublin.")

    parsed: dict[str, date] = {}
    for name, value in (("start_date", start_date), ("end_date", end_date)):
        if value is None:
            continue
        try:
            if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                raise ValueError
            parsed[name] = date.fromisoformat(value)
        except ValueError:
            return invalid(f"{name} {value!r} must be a real date in the form YYYY-MM-DD.")
        # Years at the edge of the calendar overflow the date arithmetic in the report.
        if not 2000 <= parsed[name].year <= 2100:
            return invalid(f"{name} {value!r} must be between 2000-01-01 and 2100-12-31.")
    end = parsed.get("end_date") or _now_utc().astimezone(zone).date()
    start = parsed.get("start_date") or end - timedelta(days=6)
    if start > end:
        return invalid(f"start_date {start.isoformat()} is after end_date {end.isoformat()}.")

    # A single string is taken as one key or a comma-separated list of keys.
    if isinstance(group_by, str):
        group_by = [k.strip() for k in group_by.split(",") if k.strip()]
    keys = list(default_keys) if not group_by else group_by
    bad = [k for k in keys if not isinstance(k, str) or k not in valid_keys]
    if bad:
        return invalid(f"Unknown group_by key(s): {', '.join(repr(k) for k in bad)}. Valid keys: {', '.join(valid_keys)}.")
    return start, end, keys


@mcp.tool()
def get_api_usage(
    start_date: str | None = None,
    end_date: str | None = None,
    group_by: list[str] | str | None = None,
    timezone: str = "Europe/Dublin",
) -> str:
    """Admin only. Count the HTTP requests this server sent to Bullhorn (not their cost), totalled over a date range and grouped by the keys you choose. The result's tracking_started is the hour counting began, in the chosen timezone; there is no data before it.

    Args:
        start_date: First day, YYYY-MM-DD, inclusive. Default: 6 days before end_date.
        end_date: Last day, YYYY-MM-DD, inclusive. Default: today.
        group_by: Keys to group by, as a list or one comma-separated string, any of hour, day, week, month, user, tool, kind, endpoint, status. Default: ["day"].
        timezone: IANA zone name that sets the day boundaries. Default: Europe/Dublin.
    """
    refused = _usage_admin_error()
    if refused:
        return refused

    parsed = _parse_report_args(start_date, end_date, group_by, timezone, usage_log.GROUP_KEYS, ["day"])
    if isinstance(parsed, str):
        return parsed
    start, end, keys = parsed

    try:
        report = usage_log.report(start, end, keys, timezone)
    except Exception as exc:
        _logger.warning("get_api_usage: report failed: %s", exc)
        return format_response({
            "error": "usage_log_unavailable",
            "message": "The API usage log could not be read. Check the server log.",
        })
    return format_response(report)


@mcp.tool()
def get_amplify_estimate(
    start_date: str | None = None,
    end_date: str | None = None,
    group_by: list[str] | str | None = None,
    timezone: str = "Europe/Dublin",
) -> str:
    """Admin only. Estimate the Bullhorn Amplify activities (Chat, Enrich Standard, Match, Transcribe, Present) our usage would equal over a date range. Transcribe and Present are read from Bullhorn for any period; Chat, Enrich and Match start at the result's mcp_tracking_started.

    Args:
        start_date: First day, YYYY-MM-DD, inclusive. Default: 6 days before end_date. The range is at most 366 days.
        end_date: Last day, YYYY-MM-DD, inclusive. Default: today.
        group_by: Keys to group by, as a list or one comma-separated string, any of day, week, month, user. Default: ["month"].
        timezone: IANA zone name that sets the day boundaries. Default: Europe/Dublin.
    """
    refused = _usage_admin_error()
    if refused:
        return refused

    parsed = _parse_report_args(
        start_date, end_date, group_by, timezone,
        amplify_estimate.GROUP_KEYS, amplify_estimate.DEFAULT_GROUP_BY,
    )
    if isinstance(parsed, str):
        return parsed
    start, end, keys = parsed
    days = (end - start).days + 1
    if days > amplify_estimate.MAX_RANGE_DAYS:
        return format_response({
            "error": "invalid_argument",
            "message": f"The range is {days} days; at most {amplify_estimate.MAX_RANGE_DAYS} days are allowed.",
        })

    try:
        report = amplify_estimate.estimate(get_client(), start, end, keys, timezone)
    except (AuthenticationError, BullhornAPIError, httpx.HTTPError, amplify_estimate.PartBTooLarge) as e:
        return format_response({"error": "bullhorn_error", "message": str(e)})
    except (sqlite3.Error, OSError) as exc:
        _logger.warning("get_amplify_estimate: reading the activity log failed: %s", exc)
        return format_response({
            "error": "amplify_log_unavailable",
            "message": "The Amplify activity log could not be read. Check the server log.",
        })
    return format_response(report)


# CR41: POST /upload/{token}. The token is the only authorisation (the route sits
# outside Entra, like the CR27 upload route it replaces). It stores bytes in the in-memory
# upload store and never calls Bullhorn: every Bullhorn write stays inside an MCP
# tool, where the caller's Entra identity is available. Never log the token.

# Multipart overhead allowance on top of the 10 MB file cap.
_UPLOAD_BODY_LIMIT = MAX_UPLOAD_BYTES + 64 * 1024


class _InMemoryMultiPartParser(MultiPartParser):
    """Starlette's parser spools file parts above 1 MB to a temp file on disk.

    NFR-9 says received files are held in memory only, so the spool threshold is
    raised above the capped body size and the file part never rolls to disk.
    """

    spool_max_size = _UPLOAD_BODY_LIMIT + 1


def _cors_origin(request: Request) -> str | None:
    """Return the Origin to echo back when it is the Claude MCP App sandbox, else None."""
    origin = request.headers.get("origin")
    if not origin:
        return None
    parsed = urlparse(origin)
    host = parsed.hostname or ""
    if parsed.scheme == "https" and host.endswith(".claudemcpcontent.com"):
        return origin
    return None


def _upload_json(request: Request, body: dict, status_code: int) -> JSONResponse:
    response = JSONResponse(body, status_code=status_code)
    origin = _cors_origin(request)
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
    return response


async def _read_capped_body(request: Request) -> bytes | None:
    """Read the request body, or return None as soon as it exceeds the limit."""
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > _UPLOAD_BODY_LIMIT:
        return None
    chunks: list[bytes] = []
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > _UPLOAD_BODY_LIMIT:
            return None
        chunks.append(chunk)
    return b"".join(chunks)


async def _upload_handler(request: Request) -> Response:
    """Handle POST /upload/{token}: receive one file (multipart field ``file``)."""
    if request.method == "OPTIONS":
        origin = _cors_origin(request)
        if not origin:
            return Response(status_code=403)
        return Response(
            status_code=204,
            headers={
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Methods": "POST, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Max-Age": "600",
                "Vary": "Origin",
            },
        )

    token = request.path_params.get("token", "")
    too_large = {
        "error": "file_too_large",
        "message": f"The file is larger than the {MAX_UPLOAD_BYTES} byte (10 MB) limit.",
    }
    try:
        # Refuse a dead ticket before reading up to 10 MB of body.
        upload_store.check_token(token)

        if not request.headers.get("content-type", "").startswith("multipart/form-data"):
            return _upload_json(request, {
                "error": "missing_file",
                "message": "Send the file as multipart/form-data in a field named 'file'.",
            }, 400)

        body = await _read_capped_body(request)
        if body is None:
            return _upload_json(request, too_large, 413)

        async def _body_stream():
            yield body

        try:
            form = await _InMemoryMultiPartParser(
                request.headers, _body_stream(), max_files=1, max_fields=10
            ).parse()
        except MultiPartException as exc:
            return _upload_json(request, {"error": "invalid_multipart", "message": str(exc)}, 400)

        upload = form.get("file")
        if upload is None or not hasattr(upload, "read"):
            return _upload_json(request, {
                "error": "missing_file",
                "message": "Send the file as multipart/form-data in a field named 'file'.",
            }, 400)
        data = await upload.read()
        result = upload_store.redeem(token, upload.filename, data)
    except UploadError as e:
        _logger.info("file upload rejected: %s", e.code)
        return _upload_json(request, {"error": e.code, "message": str(e)}, e.http_status)

    _logger.info("file upload received upload_id=%s size=%s", result["upload_id"], result["size"])
    return _upload_json(request, result, 200)


mcp.custom_route("/upload/{token}", methods=["POST", "OPTIONS"])(_upload_handler)


class _RedactUploadTokenFilter(logging.Filter):
    """Blank the token in uvicorn access-log lines for ``/upload/{token}``.

    A rejected file does not use up a ticket, so a token copied from a log would
    stay redeemable for up to 15 minutes. uvicorn logs the path as the third arg.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        args = record.args
        if isinstance(args, tuple) and len(args) >= 3 and isinstance(args[2], str) \
                and args[2].startswith("/upload/"):
            record.args = args[:2] + ("/upload/<redacted>",) + args[3:]
        return True


class _BullhornMcpStderrHandler(logging.StreamHandler):
    """Marker class so _configure_logging can tell its own handler from any other."""


def _configure_logging() -> None:
    """Send the bullhorn_mcp logger's INFO lines to stderr (idempotent).

    Nothing else configures logging, so without this every INFO line (resource reads,
    upload received/rejected, transport start) is dropped and never reaches the journal.
    stderr, never stdout: in stdio mode stdout carries the MCP protocol. propagate=False
    stops a root handler from printing each line twice. The root logger is left alone
    and httpx/httpcore stay at WARNING: their INFO request lines carry the Bullhorn
    auth URL (username and password in the query string) and upload URLs with tokens.
    Called from main() only, never at import.
    """
    logger = logging.getLogger("bullhorn_mcp")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if any(isinstance(h, _BullhornMcpStderrHandler) for h in logger.handlers):
        return
    handler = _BullhornMcpStderrHandler()  # StreamHandler defaults to stderr
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    logger.addHandler(handler)


def main():
    """Run the MCP server.

    Transport is controlled by the MCP_TRANSPORT environment variable:
    - "stdio" (default): stdio transport for local clients (Claude Desktop, Claude Code, etc.)
    - "http": streamable-http transport for hosted deployments accessible to web clients.
      Requires ENTRA_TENANT_ID, ENTRA_CLIENT_ID, ENTRA_CLIENT_SECRET, and MCP_BASE_URL
      to be set — the server will refuse to start in HTTP mode without them.

    HTTP port is controlled by PORT (default 8000).
    HTTP host is controlled by HOST (default 0.0.0.0 in http mode, 127.0.0.1 in stdio mode).
    All env vars are read at module import time — transport, host, and port are consistent.
    """
    global _metadata
    _configure_logging()
    # CR51: count this process's Bullhorn requests from here on, the startup
    # enrichment included. Not done at import, so a script that imports this
    # module (scripts/measure_descriptions.py) records nothing.
    usage_log.enable()
    # Same for the Amplify activity log (CR52, as CR51 O1): server-only, so scripts
    # that import this module record nothing.
    amplify_log.enable()
    try:
        _metadata = asyncio.run(enrich_tool_descriptions(mcp, get_client()))
    except Exception as exc:
        _logger.warning("Could not enrich tool descriptions at startup: %s", exc)

    if _transport_mode == "http":
        access_logger = logging.getLogger("uvicorn.access")
        if not any(isinstance(f, _RedactUploadTokenFilter) for f in access_logger.filters):
            access_logger.addFilter(_RedactUploadTokenFilter())
        _logger.info(
            "Starting Bullhorn MCP server in HTTP mode on %s:%s", _host, _port
        )
        mcp.run(transport="streamable-http", host=_host, port=_port)
    elif _transport_mode == "stdio":
        _logger.info("Starting Bullhorn MCP server in stdio mode")
        mcp.run()
    else:
        raise ValueError(
            f"Unknown MCP_TRANSPORT '{_transport_mode}'. Valid values: stdio, http"
        )


if __name__ == "__main__":
    main()
