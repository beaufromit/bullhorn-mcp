"""Amplify-equivalent activity estimate (CR52, FR-26): Part B readers and all the arithmetic.

Part A comes from the MCP's own event log (`amplify_log.read_events`):
- Chat: 2 per distinct (user, local day) of successful tool calls by signed-in users.
- Enrich Standard: fields written by updates, divided by 5,000 (never rounded up).
- Match: 1 per distinct (job, local day). The (job, day) is attributed to the user
  of its earliest event, so per-user rows always add up to the totals.
Events from stdio (user `(none)`) count for Enrich and Match, not for Chat.

Part B is read live from Bullhorn:
- Transcribe: Teams meetings (Appointment) that already ended, with a candidate or
  contact linked, de-duplicated by appointmentUUID; ceil(minutes / 30) activities,
  or 0 under 5 minutes. The user is the meeting owner. Meetings with Dax in the
  subject (lunch invites) are left out and counted in `transcribe_dax_excluded`;
  one owner's overlapping meetings are joined and count as one (touching ones stay apart).
- Present: 2 per Sendout, for the user who sent it.

Dates are cut on the local day in `tz`. Totals are summed before rounding and do not
depend on `group_by`. This module never imports `usage_log`: the two logs are unrelated.
"""

import math
import re
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from . import amplify_log

GROUP_KEYS = ("day", "week", "month", "user")
DEFAULT_GROUP_BY = ["month"]
MAX_RANGE_DAYS = 366
MAX_ROWS = 1000

PAGE_SIZE = 500
MAX_PAGES = 100
USER_BATCH = 100
ENRICH_FIELDS_PER_ACTIVITY = 5000
UNKNOWN = "(unknown)"
NONE_USER = "(none)"
_METRICS = ("chat", "enrich_standard_fields", "match", "transcribe", "transcribe_meetings", "present")

NOTES = [
    "Not counted: Enrich Advanced, Audit, Screen, Outreach, Live Transcribe.",
    "Chat counts only MCP tool calls by signed-in users.",
    "Transcribe uses the scheduled length of Teams meetings with a candidate or contact linked, for the organiser only. Meetings with Dax in the subject (lunch invites) are left out; one organiser's overlapping meetings count as one.",
    "Meetings or sendouts with no user appear as (unknown); a user with no email in Bullhorn as user:<id>; Enrich Standard and Match from local (stdio) use as (none).",
    "Chat, Enrich Standard and Match have no data before mcp_tracking_started.",
    "Activities only, no prices.",
]


class PartBTooLarge(Exception):
    """A Bullhorn read needed more pages than the cap; no partial report is given."""


def _label(instant: datetime, key: str, zone: ZoneInfo) -> str:
    local = instant.astimezone(zone)
    if key == "day":
        return local.strftime("%Y-%m-%d")
    if key == "week":
        return local.strftime("%G-W%V")
    return local.strftime("%Y-%m")


def _ms(instant: datetime) -> int:
    return int(instant.timestamp() * 1000)


def _from_ms(value: int) -> datetime:
    return datetime.fromtimestamp(value / 1000, tz=timezone.utc)


def _read_all(client: Any, entity: str, where: str, fields: str) -> list[dict[str, Any]]:
    """Every row of a query, de-duplicated by id. Raises past MAX_PAGES requests.

    Asks for 500 rows ordered by id, moves on by the rows actually returned and
    stops only on an empty page, so a page Bullhorn shortens does not end the read.
    """
    rows: list[dict[str, Any]] = []
    seen: set[Any] = set()
    start = 0
    for _ in range(MAX_PAGES):
        result = client.query_with_meta(
            entity, where, fields=fields, count=PAGE_SIZE, start=start,
            order_by="id", exclude_deleted=False,
        )
        data = result.get("data") or []
        if not data:
            return rows
        for row in data:
            if row.get("id") not in seen:
                seen.add(row.get("id"))
                rows.append(row)
        start += len(data)
    raise PartBTooLarge(f"{entity} needs more than {MAX_PAGES} requests of {PAGE_SIZE} rows")


def _is_teams(row: dict[str, Any]) -> bool:
    return "teams" in (row.get("location") or "").lower() or "teams.microsoft.com" in (row.get("description") or "").lower()


_DAX_INVITE = re.compile(r"\bdax\b", re.IGNORECASE)  # CR54: lunch invites at Dax Restaurant


def _merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """One owner's (begin, end) spans joined where they overlap. Touching spans stay apart."""
    joined: list[list[int]] = []
    for begin, end in sorted(spans):
        if joined and begin < joined[-1][1]:
            joined[-1][1] = max(joined[-1][1], end)
        else:
            joined.append([begin, end])
    return [(b, e) for b, e in joined]


def _blocks(begin: Any, end: Any) -> int:
    """Half-hour activities for a meeting: 0 under 5 minutes, else ceil(minutes / 30).

    A missing or earlier end gives 0; the meeting is still counted in transcribe_meetings.
    """
    if not isinstance(begin, int) or not isinstance(end, int):
        return 0
    minutes = (end - begin) / 60000
    return 0 if minutes < 5 else math.ceil(minutes / 30)


def _user_ref(obj: Any) -> Any:
    """('id', n) for a Bullhorn reference, or UNKNOWN when it is missing."""
    if isinstance(obj, dict) and obj.get("id") is not None:
        return ("id", obj["id"])
    return UNKNOWN


def _emails(client: Any, ids: set[Any]) -> dict[Any, str]:
    """CorporateUser id -> lowercased email, in batches. Ids without an email are left out."""
    found: dict[Any, str] = {}
    ordered = sorted(ids)
    for i in range(0, len(ordered), USER_BATCH):
        batch = ordered[i:i + USER_BATCH]
        where = "id IN (" + ",".join(str(n) for n in batch) + ")"
        result = client.query_with_meta(
            "CorporateUser", where, fields="id,email", count=PAGE_SIZE, start=0,
            order_by="id", exclude_deleted=False,
        )
        for row in result.get("data") or []:
            email = (row.get("email") or "").strip().lower()
            if email:
                found[row.get("id")] = email
    return found


def estimate(
    client: Any,
    start: date,
    end: date,
    group_by: list[str],
    tz: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    zone = ZoneInfo(tz)
    now = now or datetime.now(timezone.utc)
    keys = list(dict.fromkeys(group_by))
    lo = datetime.combine(start, time.min, tzinfo=zone).astimezone(timezone.utc)
    hi = datetime.combine(end + timedelta(days=1), time.min, tzinfo=zone).astimezone(timezone.utc)

    # Each contribution: (instant, user, {metric: amount}). `user` is an email, UNKNOWN or ('id', n).
    contributions: list[tuple[datetime, Any, dict[str, int]]] = []

    # Part A
    events, earliest, lost = amplify_log.read_events(lo, hi)
    events.sort(key=lambda e: e["ts_utc"])
    chat_seen: set[tuple[str, str]] = set()
    match_seen: set[tuple[Any, str]] = set()
    for e in events:
        instant = datetime.strptime(e["ts_utc"], amplify_log.TS_FMT).replace(tzinfo=timezone.utc)
        day = _label(instant, "day", zone)
        if e["kind"] == amplify_log.KIND_CALL:
            if e["ok"] == 1 and e["user"] != NONE_USER and (e["user"], day) not in chat_seen:
                chat_seen.add((e["user"], day))
                contributions.append((instant, e["user"], {"chat": 2}))
        elif e["kind"] == amplify_log.KIND_FIELDS:
            contributions.append((instant, e["user"], {"enrich_standard_fields": e["fields"]}))
        elif e["kind"] == amplify_log.KIND_MATCH:
            if (e["job_id"], day) not in match_seen:
                match_seen.add((e["job_id"], day))
                contributions.append((instant, e["user"], {"match": 1}))

    # Part B: Transcribe
    lo_ms, hi_ms, now_ms = _ms(lo), _ms(hi), _ms(now)
    where = (
        f"dateBegin >= {lo_ms} AND dateBegin < {hi_ms} AND dateEnd < {now_ms} AND isDeleted = false "
        "AND (candidateReference IS NOT NULL OR clientContactReference IS NOT NULL)"
    )
    meetings = _read_all(client, "Appointment", where, "id,appointmentUUID,subject,location,description,dateBegin,dateEnd,owner")
    meeting_seen: set[Any] = set()
    dax_excluded = 0
    spans_by_owner: dict[Any, list[tuple[int, int]]] = defaultdict(list)
    for row in meetings:
        if not _is_teams(row) or not isinstance(row.get("dateBegin"), int):
            continue
        uid = row.get("appointmentUUID") or row.get("id")
        if uid in meeting_seen:
            continue
        meeting_seen.add(uid)
        if _DAX_INVITE.search(row.get("subject") or ""):
            dax_excluded += 1
            continue
        owner = _user_ref(row.get("owner"))
        m_begin, m_end = row["dateBegin"], row.get("dateEnd")
        if owner == UNKNOWN or not isinstance(m_end, int) or m_end < m_begin:
            contributions.append((_from_ms(m_begin), owner, {"transcribe": _blocks(m_begin, m_end), "transcribe_meetings": 1}))
        else:
            spans_by_owner[owner].append((m_begin, m_end))
    for owner, spans in spans_by_owner.items():
        for s_begin, s_end in _merge(spans):
            contributions.append((_from_ms(s_begin), owner, {"transcribe": _blocks(s_begin, s_end), "transcribe_meetings": 1}))

    # Part B: Present
    sendouts = _read_all(client, "Sendout", f"dateAdded >= {lo_ms} AND dateAdded < {hi_ms}", "id,dateAdded,user")
    for row in sendouts:
        if isinstance(row.get("dateAdded"), int):
            contributions.append((_from_ms(row["dateAdded"]), _user_ref(row.get("user")), {"present": 2}))

    # User labels (only when grouping by user)
    emails: dict[Any, str] = {}
    if "user" in keys:
        ids = {u[1] for _, u, _ in contributions if isinstance(u, tuple)}
        emails = _emails(client, ids) if ids else {}

    def user_label(u: Any) -> str:
        if isinstance(u, tuple):
            return emails.get(u[1], f"user:{u[1]}")
        return u

    groups: dict[tuple, dict[str, int]] = defaultdict(lambda: dict.fromkeys(_METRICS, 0))
    totals = dict.fromkeys(_METRICS, 0)
    for instant, user, amounts in contributions:
        key = tuple(user_label(user) if k == "user" else _label(instant, k, zone) for k in keys)
        for metric, amount in amounts.items():
            groups[key][metric] += amount
            totals[metric] += amount

    def metrics(m: dict[str, int]) -> dict[str, Any]:
        enrich = m["enrich_standard_fields"] / ENRICH_FIELDS_PER_ACTIVITY
        total = m["chat"] + enrich + m["match"] + m["transcribe"] + m["present"]
        return {
            "chat": m["chat"],
            "enrich_standard": round(enrich, 4),
            "enrich_standard_fields": m["enrich_standard_fields"],
            "match": m["match"],
            "transcribe": m["transcribe"],
            "transcribe_meetings": m["transcribe_meetings"],
            "present": m["present"],
            "total": round(total, 4),
        }

    all_rows = [dict(zip(keys, key)) | metrics(groups[key]) for key in sorted(groups)]
    result: dict[str, Any] = {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "timezone": tz,
        "group_by": keys,
        "rows": all_rows[:MAX_ROWS],
        "totals": metrics(totals),
        "mcp_tracking_started": (
            datetime.strptime(earliest, amplify_log.TS_FMT).replace(tzinfo=timezone.utc)
            .astimezone(zone).strftime("%Y-%m-%d %H:%M") if earliest else None
        ),
        "transcribe_dax_excluded": dax_excluded,
        "notes": NOTES,
    }
    if len(all_rows) > MAX_ROWS:
        result["truncated"] = True
    if lost > 0:
        result["not_counted"] = lost
    return result
