"""Bullhorn REST API client."""

import threading
import httpx
from typing import Any

from . import usage_log
from .auth import BullhornAuth


def _escape_where_literal(value: str) -> str:
    """Escape a value for use inside a single-quoted /query WHERE literal.

    Bullhorn /query accepts the SQL doubled quote as an escape (CR39, verified
    live 2026-09-23: name='Tracey O''Neill' returns exactly that user), while a
    backslash escape or a raw quote both return 400 errors.badSearchQuery.
    Escaping instead of rejecting lets O'Brien-style names resolve, and the
    value still cannot close the literal, so injection stays impossible.
    """
    return value.replace("'", "''")


# Entities that do not expose an isDeleted field on /search or /query.
# The auto-exclude-deleted clause is silently skipped for these entities.
# Placement: /meta has no isDeleted and fields=isDeleted answers 400 (checked live
# 2026-11-20); listed so a /meta outage does not make attach_file ask for it.
_ENTITIES_WITHOUT_ISDELETED: frozenset[str] = frozenset({"ClientCorporation", "Placement", "UserMessage"})

# Default fields for common entities
DEFAULT_FIELDS = {
    "JobOrder": "id,title,status,employmentType,dateAdded,startDate,salary,clientCorporation,owner,description,numOpenings,isOpen",
    "Candidate": "id,firstName,lastName,email,phone,status,dateAdded,occupation,skillSet,owner",
    "Placement": (
        "id,status,employmentType,dateBegin,dateEnd,dateAdded,"
        "candidate(id,name),jobOrder(id,title),clientCorporation(id,name),customText41"
    ),
    "ClientCorporation": "id,name,status,phone,address,dateAdded",
    "ClientContact": "id,firstName,lastName,email,phone,status,dateAdded,clientCorporation,owner",
    "JobSubmission": (
        "id,status,dateAdded,"
        "candidate(id,firstName,lastName),"
        "jobOrder(id,title),"
        "sendingUser(id,firstName,lastName)"
    ),
    "UserMessage": (
        "id,subject,smtpSendDate,smtpReceiveDate,dateAdded,"
        "externalFrom,externalTo,externalCC,externalBCC,"
        "sender(id,firstName,lastName,email),"
        "toRecipients(id,firstName,lastName,email),"
        "ccRecipients(id,firstName,lastName,email),"
        "messageFiles(id,name,contentType,fileSize,fileExtension,isExternal),"
        "threadID"
    ),
    "Tearsheet": "id,name,description,owner,dateAdded",
    # Note and CorporateUser were absent until CR37, which left their startup
    # field reference rendering empty. Every name below is verified present on
    # /meta and returned by a live get() for the respective entity.
    # The "Note" entry is LOAD-BEARING for the add_note write path, not just for
    # enrichment: add_note() reads the new note back via get("Note", id), which
    # falls back to fields=* without this entry, and this tenant rejects that with
    # 400 errors.allFieldsNotAllowed — surfacing a failure for a note that was
    # already written. Do not remove or trim it without re-verifying add_note
    # live. Pinned by test_add_note_read_back_uses_curated_note_fields.
    "Note": (
        "id,action,comments,dateAdded,commentingPerson,"
        "candidates,clientContacts,jobOrders,placements"
    ),
    "CorporateUser": "id,firstName,lastName,name,email,phone,occupation,status,username",
    # CandidateWorkHistory and CandidateEducation are LOAD-BEARING for the CV
    # write path, like "Note" above: client.create() reads the new row back with
    # get(), and without an entry here that asks for fields=*, which this tenant
    # rejects (errors.allFieldsNotAllowed). A successful child write would then be
    # reported as a failure. Both lists verified live 2026-10-06 and 2026-11-11.
    # Pinned by test_default_fields_pin_candidate_children.
    "CandidateWorkHistory": "id,candidate,companyName,title,startDate,endDate,isLastJob",
    "CandidateEducation": (
        "id,candidate,school,degree,major,certification,graduationDate,startDate,endDate"
    ),
}


class BullhornClient:
    """Client for interacting with Bullhorn REST API."""

    def __init__(self, auth: BullhornAuth):
        self.auth = auth
        # Per-entity cache of whether that entity exposes an isDeleted field.
        # Populated lazily by _entity_has_isdeleted().
        self._isdeleted_cache: dict[str, bool] = {}
        # Cached verdict of note_search_returns_results(); None until probed.
        self._note_search_probe: bool | None = None
        # Serialises the 401 refresh, so parallel calls refresh an expired session once.
        self._refresh_lock = threading.Lock()
        # Both file type label lists from /settings, read once per client.
        # None until a read succeeds; a failed read leaves it None (retried).
        self._file_type_lists: dict[str, list[str]] | None = None
        self._file_type_lock = threading.Lock()

    def prepare_for_parallel(self, entity: str) -> None:
        """Settle the session and the isDeleted gate for ``entity`` before parallel calls.

        Without it, concurrent first calls would each refresh the session and each
        fetch /meta. A failed /meta is left to the gate's own safe default.
        """
        self.auth.session
        try:
            self._entity_has_isdeleted(entity)
        except Exception:
            pass

    def note_search_returns_results(self) -> bool | None:
        """Return whether the Lucene /search/Note route returns any documents.

        A capability probe, not a health check: it reads the account's current
        behaviour rather than encoding a belief about it, so a change in either
        direction is picked up without a code edit. Issues one match-all query
        (deliberately without the soft-delete clause, since the question is
        whether the route returns anything at all) and caches the verdict for the
        process lifetime.

        Returns:
            True if the route returned a non-zero total, False if it returned
            zero, or None if the probe itself failed (verdict unknown, not
            cached, so a later call can retry).
        """
        if self._note_search_probe is not None:
            return self._note_search_probe
        try:
            result = self._request(
                "GET",
                "/search/Note",
                {"query": "id:[0 TO 99999999]", "fields": "id", "count": 1},
            )
        except Exception:
            return None
        self._note_search_probe = bool(result.get("total"))
        return self._note_search_probe

    def _entity_has_isdeleted(self, entity: str) -> bool:
        """Return True if the entity exposes an isDeleted field on /meta.

        Uses the static denylist as a fast path, then falls back to a
        /meta lookup (cached per entity per process lifetime). If /meta is
        unavailable the method returns True (safe default: keep appending the
        soft-delete clause rather than silently omitting it).
        """
        if entity in _ENTITIES_WITHOUT_ISDELETED:
            return False
        if entity in self._isdeleted_cache:
            return self._isdeleted_cache[entity]
        try:
            meta = self.get_meta(entity)
            has = any(f.get("name") == "isDeleted" for f in meta.get("fields", []))
        except Exception:
            # /meta unavailable or entity unknown — not cached so a later call
            # can re-detect; fall back to appending the clause (prior behaviour).
            return True
        self._isdeleted_cache[entity] = has
        return has

    def _refresh_after_401(self, failed_token: str):
        """Refresh the session after a 401 and return it.

        A call that waited on the lock while another refreshed sees a new token
        and reuses it instead of logging in again.
        """
        with self._refresh_lock:
            if self.auth.session.bh_rest_token == failed_token:
                self.auth._refresh_session()
            return self.auth.session

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make authenticated request to Bullhorn API."""
        session = self.auth.session

        url = f"{session.rest_url}{endpoint}"
        headers = {"BhRestToken": session.bh_rest_token}

        with httpx.Client() as client:
            try:
                response = client.request(method, url, params=params, json=json, headers=headers)
            except httpx.HTTPError:
                usage_log.record("rest", method, endpoint, "error")
                raise
            usage_log.record("rest", method, endpoint, response.status_code, response)

            if response.status_code == 401:
                # Session expired, force refresh and retry
                session = self._refresh_after_401(headers["BhRestToken"])
                headers = {"BhRestToken": session.bh_rest_token}
                try:
                    response = client.request(method, url, params=params, json=json, headers=headers)
                except httpx.HTTPError:
                    usage_log.record("rest_retry", method, endpoint, "error")
                    raise
                usage_log.record("rest_retry", method, endpoint, response.status_code, response)

            if response.status_code not in (200, 201):
                raise BullhornAPIError(
                    f"API request failed: {response.status_code} - {response.text}"
                )

            return response.json()

    def _guess_content_type(self, format: str) -> str:
        """Return a MIME type for a known CV file format."""
        return {
            "pdf": "application/pdf",
            "doc": "application/msword",
            "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "html": "text/html",
            "htm": "text/html",
            "text": "text/plain",
            "txt": "text/plain",
            "rtf": "application/rtf",
            "odt": "application/vnd.oasis.opendocument.text",
            "png": "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "msg": "application/vnd.ms-outlook",
            "eml": "message/rfc822",
        }.get(format.lower(), "application/octet-stream")

    def _request_multipart(
        self,
        method: str,
        endpoint: str,
        files: dict,
        params: dict[str, Any] | None = None,
        timeout: float = 60.0,
    ) -> dict[str, Any]:
        """Make an authenticated multipart request to Bullhorn API."""
        session = self.auth.session

        url = f"{session.rest_url}{endpoint}"
        headers = {"BhRestToken": session.bh_rest_token}

        with httpx.Client(timeout=httpx.Timeout(timeout)) as client:
            try:
                response = client.request(method, url, files=files, params=params, headers=headers)
            except httpx.HTTPError:
                usage_log.record("rest", method, endpoint, "error")
                raise
            usage_log.record("rest", method, endpoint, response.status_code, response)

            if response.status_code == 401:
                session = self._refresh_after_401(headers["BhRestToken"])
                headers = {"BhRestToken": session.bh_rest_token}
                try:
                    response = client.request(method, url, files=files, params=params, headers=headers)
                except httpx.HTTPError:
                    usage_log.record("rest_retry", method, endpoint, "error")
                    raise
                usage_log.record("rest_retry", method, endpoint, response.status_code, response)

            if response.status_code not in (200, 201):
                raise BullhornAPIError(
                    f"API request failed: {response.status_code} - {response.text}"
                )

            return response.json()

    def parse_resume_file(
        self, file_bytes: bytes, filename: str, format: str = "pdf"
    ) -> dict[str, Any]:
        """Parse a binary CV file via Bullhorn's resume parser.

        Args:
            file_bytes: Raw file bytes (PDF, DOC, DOCX, HTML, text)
            filename: Original filename (used in the multipart upload)
            format: Input file type (pdf, doc, docx, html, text)

        On this endpoint ``format`` is the input file type, while
        ``populateDescription`` must be ``text`` or ``html`` (not ``true``).
        Bullhorn's 400 "Invalid format: Must be 'text' or 'html'." names the
        wrong parameter: it is about ``populateDescription`` (CR42 live
        evidence). ``html`` keeps the CV layout in the Candidate's
        description / Resume tab (owner choice, CR42).

        Returns:
            Parsed resume data: candidate, candidateEducation, candidateWorkHistory, skillList
        """
        content_type = self._guess_content_type(format)
        files = {"resume": (filename, file_bytes, content_type)}
        params = {"format": format, "populateDescription": "html"}
        return self._request_multipart("POST", "/resume/parseToCandidate", files=files, params=params)

    def parse_resume_text(
        self, content: str, content_type: str = "text/plain"
    ) -> dict[str, Any]:
        """Parse pasted CV text via Bullhorn's JSON resume parser.

        Args:
            content: Plain text or HTML CV content
            content_type: MIME type of the content (text/plain or text/html)

        On this endpoint ``format`` (``text`` or ``html``) is a required
        **query** parameter; a copy in the JSON body is ignored and Bullhorn
        returns 400 "Missing parameter format." (CR42 live evidence). The
        description is populated in the input's own form, since pasted plain
        text has no HTML layout to keep.

        Returns:
            Parsed resume data: candidate, candidateEducation, candidateWorkHistory, skillList
        """
        fmt = "html" if content_type.strip().lower().startswith("text/html") else "text"
        body = {"resume": content, "type": content_type}
        params = {"format": fmt, "populateDescription": fmt}
        return self._request(
            "POST", "/resume/parseToCandidateViaJson", params=params, json=body
        )

    def attach_file(
        self,
        entity: str,
        entity_id: int,
        file_bytes: bytes,
        filename: str,
        content_type: str,
        external_id: str | None = None,
        file_type: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Attach a file to an entity record via Bullhorn's raw file upload.

        Args:
            entity: Entity type (e.g. Candidate)
            entity_id: Entity ID
            file_bytes: Raw file bytes
            filename: Filename used in Bullhorn
            content_type: MIME type of the file
            external_id: externalID query param. Effectively required: live
                (2026-10-06) Bullhorn returns 500 DUPLICATE_VALUE without it.
                "Portfolio" attaches exactly like a consultant upload.
            file_type: The type query param, shown as "File Type" in the UI (e.g.
                "Original CV"). Replaces the old fileType param, which Bullhorn
                ignores. Bullhorn does not validate this label itself (any string
                is stored), so callers must check it against get_file_types().
            description: description query param, shown against the file in
                Bullhorn. Sent only when given.

        Returns:
            File attachment metadata from Bullhorn
        """
        files = {"file": (filename, file_bytes, content_type)}
        params: dict[str, Any] = {}
        if external_id is not None:
            params["externalID"] = external_id
        if file_type is not None:
            params["type"] = file_type
        if description is not None:
            params["description"] = description
        return self._request_multipart(
            "PUT",
            f"/file/{entity}/{entity_id}/raw",
            files=files,
            params=params or None,
        )

    def get_file_types(self, entity: str) -> list[str]:
        """Return the allowed file type labels for an entity's file attachments.

        Bullhorn does not validate the ``type`` label on upload, so the server
        must. The labels live in tenant settings: one list for
        ClientCorporation (``clientCorporationFileTypeList``) and one shared by
        Candidate, JobOrder, ClientContact, Placement and Opportunity
        (``fileTypeList``). Both are read in one call and cached per client. A
        failed read raises BullhornAPIError and is not cached, so the next call
        retries.

        Returns:
            A copy of the label list (so callers cannot mutate the cache).
        """
        # The lock guards only the cache write, never the HTTP read: two cold
        # calls may both read /settings (harmless), but none waits on another's
        # request, 401 refresh and retry.
        lists = self._file_type_lists
        if lists is None:
            result = self._request(
                "GET", "/settings/fileTypeList,clientCorporationFileTypeList"
            )
            lists = {}
            for name in ("fileTypeList", "clientCorporationFileTypeList"):
                value = result.get(name)
                # A missing or malformed list would make every label look
                # invalid for the life of the process, so it is treated as a
                # failed read (raised, not cached) rather than an empty list.
                if not isinstance(value, list):
                    raise BullhornAPIError(f"Settings response has no {name} list")
                lists[name] = [str(v) for v in value]
            with self._file_type_lock:
                if self._file_type_lists is None:
                    self._file_type_lists = lists
                lists = self._file_type_lists
        key = (
            "clientCorporationFileTypeList"
            if entity == "ClientCorporation"
            else "fileTypeList"
        )
        return list(lists[key])

    def get_entity_files(self, entity: str, entity_id: int) -> list[dict[str, Any]]:
        """List the files attached to a record via ``GET /entityFiles/{entity}/{id}``.

        Returns the ``EntityFiles`` list (empty if the key is missing). A missing
        record (404 "Entity not found.") raises BullhornAPIError like any other
        non-200 response.
        """
        result = self._request("GET", f"/entityFiles/{entity}/{entity_id}")
        return result.get("EntityFiles") or []

    def create(self, entity: str, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new entity in Bullhorn.

        Args:
            entity: Entity type (ClientCorporation, ClientContact, etc.)
            data: Field values for the new entity

        Returns:
            Dict with changedEntityId, changeType, and full data of created record
        """
        result = self._request("PUT", f"/entity/{entity}", json=data)
        entity_id = result["changedEntityId"]
        record = self.get(entity, entity_id)
        return {"changedEntityId": entity_id, "changeType": "INSERT", "data": record}

    def search_with_meta(
        self,
        entity: str,
        query: str,
        fields: str | None = None,
        count: int = 20,
        start: int = 0,
        sort: str | None = None,
        extra_params: dict[str, Any] | None = None,
        exclude_deleted: bool = True,
    ) -> dict[str, Any]:
        """Search entities and return the full Bullhorn response envelope.

        Returns:
            Dict with keys ``data`` (list), ``total``, ``start``, ``count``.
        """
        if exclude_deleted and self._entity_has_isdeleted(entity):
            query = f"({query}) AND isDeleted:0" if query else "isDeleted:0"

        if fields is None:
            fields = DEFAULT_FIELDS.get(entity, "id")

        params: dict[str, Any] = {
            "query": query,
            "fields": fields,
            "count": min(count, 500),
            "start": start,
        }

        if sort:
            params["sort"] = sort

        if extra_params:
            params.update(extra_params)

        result = self._request("GET", f"/search/{entity}", params)
        data = result.get("data", [])
        return {
            "data": data,
            "total": result.get("total"),
            "start": result.get("start", start),
            "count": result.get("count", len(data)),
        }

    def search(
        self,
        entity: str,
        query: str,
        fields: str | None = None,
        count: int = 20,
        start: int = 0,
        sort: str | None = None,
        extra_params: dict[str, Any] | None = None,
        exclude_deleted: bool = True,
    ) -> list[dict[str, Any]]:
        """Search entities using Lucene query syntax.

        Args:
            entity: Entity type (JobOrder, Candidate, etc.)
            query: Lucene query string (e.g., "isOpen:1 AND title:Engineer")
            fields: Comma-separated fields to return (default: entity-specific)
            count: Max results (1-500)
            start: Starting offset for pagination
            sort: Sort field with direction (e.g., "-dateAdded" for descending)
            extra_params: Additional query-string params to merge in.
            exclude_deleted: When True (default), appends ``AND isDeleted:0`` to
                filter out soft-deleted records. Pass False only when deleted
                records are explicitly needed.

        Returns:
            List of matching entities
        """
        return self.search_with_meta(
            entity, query, fields, count, start, sort, extra_params, exclude_deleted
        )["data"]

    def query_with_meta(
        self,
        entity: str,
        where: str,
        fields: str | None = None,
        count: int = 20,
        start: int = 0,
        order_by: str | None = None,
        exclude_deleted: bool = True,
    ) -> dict[str, Any]:
        """Query entities and return the full Bullhorn response envelope.

        Returns:
            Dict with keys ``data`` (list), ``total``, ``start``, ``count``.
        """
        if exclude_deleted and self._entity_has_isdeleted(entity):
            where = f"({where}) AND isDeleted=false" if where else "isDeleted=false"

        if fields is None:
            fields = DEFAULT_FIELDS.get(entity, "id")

        params = {
            "where": where,
            "fields": fields,
            "count": min(count, 500),
            "start": start,
        }

        if order_by:
            params["orderBy"] = order_by

        result = self._request("GET", f"/query/{entity}", params)
        data = result.get("data", [])
        return {
            "data": data,
            "total": result.get("total"),
            "start": result.get("start", start),
            "count": result.get("count", len(data)),
        }

    def query(
        self,
        entity: str,
        where: str,
        fields: str | None = None,
        count: int = 20,
        start: int = 0,
        order_by: str | None = None,
        exclude_deleted: bool = True,
    ) -> list[dict[str, Any]]:
        """Query entities using JPQL-like syntax.

        Args:
            entity: Entity type (JobOrder, Candidate, etc.)
            where: WHERE clause (e.g., "status='Active' AND salary > 50000")
            fields: Comma-separated fields to return
            count: Max results (1-500)
            start: Starting offset for pagination
            order_by: Order by clause (e.g., "-dateAdded")
            exclude_deleted: When True (default), appends ``AND isDeleted=false``
                to filter out soft-deleted records. Pass False only when deleted
                records are explicitly needed.

        Returns:
            List of matching entities
        """
        return self.query_with_meta(
            entity, where, fields, count, start, order_by, exclude_deleted
        )["data"]

    def get(
        self, entity: str, entity_id: int, fields: str | None = None
    ) -> dict[str, Any]:
        """Get a single entity by ID.

        Args:
            entity: Entity type (JobOrder, Candidate, etc.)
            entity_id: Entity ID
            fields: Comma-separated fields to return

        Returns:
            Entity data
        """
        if fields is None:
            fields = DEFAULT_FIELDS.get(entity, "*")

        params = {"fields": fields}
        result = self._request("GET", f"/entity/{entity}/{entity_id}", params)
        return result.get("data", {})

    def update(self, entity: str, entity_id: int, data: dict[str, Any]) -> dict[str, Any]:
        """Update an existing entity in Bullhorn.

        Args:
            entity: Entity type (ClientCorporation, ClientContact, etc.)
            entity_id: ID of the entity to update
            data: Fields to update

        Returns:
            Dict with changedEntityId, changeType, and full updated record data
        """
        self._request("POST", f"/entity/{entity}/{entity_id}", json=data)
        record = self.get(entity, entity_id)
        return {"changedEntityId": entity_id, "changeType": "UPDATE", "data": record}

    def add_note(
        self,
        entity: str,
        entity_id: int,
        action: str,
        comments: str,
        commenting_person_id: int | None = None,
        person_reference_id: int | None = None,
    ) -> dict[str, Any]:
        """Add a Note entity linked to a Bullhorn record.

        WHY: Bullhorn rejects any Note without a personReference (a Person:
        Candidate, ClientContact, Lead or CorporateUser) with a 400 "missing
        required property: personReference" raised at persist time. /meta/Note
        does not mark the field as required, so this cannot be detected in
        advance. For Candidate, ClientContact and Lead the record itself is the
        person, and person_reference_id is ignored. For JobOrder, Placement and
        Opportunity there is no person on the record itself, so the caller must
        supply person_reference_id (typically the logged-in consultant); the
        record is linked through its TO_MANY field (jobOrders/placements/
        opportunities) rather than a TO_ONE, matching how notes created in the
        Bullhorn UI link these records. Bullhorn's ATTEMPT_TO_SET_TO_MANY
        WARNING message on this PUT is expected and is ignored; only
        changedEntityId is read. ClientCorporation has no Note field at all
        (company notes live on its contacts) and is not supported here.

        Args:
            entity: One of "Candidate", "ClientContact", "JobOrder",
                "Placement", "Lead", or "Opportunity"
            entity_id: ID of the entity to attach the note to
            action: Note action type (e.g. "General Note")
            comments: Note body text
            commenting_person_id: CorporateUser ID of the note author.
                When provided, sets commentingPerson on the Note.
            person_reference_id: Person ID to use as personReference. Required
                for JobOrder, Placement and Opportunity; ignored for
                Candidate, ClientContact and Lead, which reference themselves.

        Returns:
            Dict with changedEntityId, changeType, and full Note record data

        Raises:
            ValueError: If entity is not one of the supported types, or if
                person_reference_id is missing for JobOrder, Placement or
                Opportunity
        """
        _SELF_REFERENCE_ENTITIES = ("Candidate", "ClientContact", "Lead")
        _TO_MANY_FIELD: dict[str, str] = {
            "JobOrder": "jobOrders",
            "Placement": "placements",
            "Opportunity": "opportunities",
        }

        payload: dict[str, Any] = {"action": action, "comments": comments}

        if entity in _SELF_REFERENCE_ENTITIES:
            payload["personReference"] = {"id": entity_id}
            if entity == "Lead":
                payload["leads"] = [{"id": entity_id}]
        elif entity in _TO_MANY_FIELD:
            if person_reference_id is None:
                raise ValueError(f"add_note requires person_reference_id for entity '{entity}'")
            payload["personReference"] = {"id": person_reference_id}
            payload[_TO_MANY_FIELD[entity]] = [{"id": entity_id}]
        else:
            supported = ", ".join(sorted(set(_SELF_REFERENCE_ENTITIES) | set(_TO_MANY_FIELD)))
            raise ValueError(f"add_note does not support entity '{entity}'. Supported: {supported}")

        if commenting_person_id is not None:
            payload["commentingPerson"] = {"id": commenting_person_id}

        result = self._request("PUT", "/entity/Note", json=payload)
        note_id = result["changedEntityId"]
        record = self.get("Note", note_id)
        return {"changedEntityId": note_id, "changeType": "INSERT", "data": record}

    def resolve_owner(self, owner: str | dict) -> dict | list:
        """Resolve an owner to a Bullhorn CorporateUser ID.

        Args:
            owner: Either {"id": int} (passed through) or a name string to search.

        Returns:
            {"id": int} if resolved to a single user, or a list of matching user
            dicts if multiple users match (caller must disambiguate).

        Raises:
            ValueError: If no CorporateUser matches the given name.
        """
        if isinstance(owner, dict):
            return owner

        results = self.query(
            entity="CorporateUser",
            where=f"name='{_escape_where_literal(owner)}'",
            fields="id,firstName,lastName,email",
        )

        if len(results) == 0:
            raise ValueError(f"No CorporateUser found matching '{owner}'")
        if len(results) == 1:
            return {"id": results[0]["id"]}
        return results

    def get_association_with_meta(
        self,
        entity: str,
        entity_id: int,
        association: str,
        fields: str | None = None,
        count: int = 20,
        start: int = 0,
        order_by: str | None = None,
    ) -> dict[str, Any]:
        """Fetch a TO_MANY association and return the full Bullhorn response envelope.

        Returns:
            Dict with keys ``data`` (list), ``total``, ``start``, ``count``.
        """
        params: dict[str, Any] = {
            "fields": fields or "id",
            "count": min(count, 500),
            "start": start,
        }
        if order_by:
            params["orderBy"] = order_by
        result = self._request(
            "GET", f"/entity/{entity}/{entity_id}/{association}", params
        )
        data = result.get("data", [])
        return {
            "data": data,
            "total": result.get("total"),
            "start": result.get("start", start),
            "count": result.get("count", len(data)),
        }

    def get_association(
        self,
        entity: str,
        entity_id: int,
        association: str,
        fields: str | None = None,
        count: int = 20,
        start: int = 0,
        order_by: str | None = None,
    ) -> list[dict[str, Any]]:
        """Fetch a TO_MANY association via /entity/{entity}/{id}/{association}.

        Args:
            entity: Entity type (e.g. "Candidate")
            entity_id: Entity ID
            association: Association name (e.g. "notes")
            fields: Comma-separated fields to return
            count: Max results (1-500)
            start: Pagination offset
            order_by: Sort field with optional leading "-" for descending

        Returns:
            List of association records
        """
        return self.get_association_with_meta(
            entity, entity_id, association, fields, count, start, order_by
        )["data"]

    def add_association(
        self,
        entity: str,
        entity_id: int,
        association: str,
        ids: list[int],
    ) -> dict[str, Any]:
        """Add records to a TO_MANY association via PUT.

        e.g. PUT /entity/Tearsheet/{id}/candidates/1,2,3
        """
        id_str = ",".join(str(i) for i in ids)
        return self._request("PUT", f"/entity/{entity}/{entity_id}/{association}/{id_str}")

    def remove_association(
        self,
        entity: str,
        entity_id: int,
        association: str,
        ids: list[int],
    ) -> dict[str, Any]:
        """Remove records from a TO_MANY association via DELETE.

        e.g. DELETE /entity/Tearsheet/{id}/candidates/1,2,3
        """
        id_str = ",".join(str(i) for i in ids)
        return self._request("DELETE", f"/entity/{entity}/{entity_id}/{association}/{id_str}")

    def get_meta(self, entity: str) -> dict[str, Any]:
        """Get metadata/schema for an entity type.

        Args:
            entity: Entity type (JobOrder, Candidate, etc.)

        Returns:
            Entity metadata including available fields
        """
        # meta=full is required for Bullhorn to include the property-metadata keys
        # (required, optional, readOnly, inputType). The default is meta=off, which
        # omits them entirely — see CR37 Part 5 bug A.
        params = {"fields": "*", "meta": "full"}
        return self._request("GET", f"/meta/{entity}", params)


class BullhornAPIError(Exception):
    """Raised when Bullhorn API request fails."""

    pass
