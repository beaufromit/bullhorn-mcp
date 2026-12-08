"""Who and what is behind the current work: the MCP tool and the signed-in user.

Shared by the usage logs (CR51 `usage_log`, CR52's activity log). Each log imports
this module; the logs never import each other, so they share attribution, not data.

- The tool name lives in a ContextVar that the server middleware sets for the
  duration of each tool call.
- The user is read lazily from the request's access token, so nothing has to be
  stored per call and no Bullhorn lookup is made.
- Worker threads do not inherit contextvars. Pool work that makes Bullhorn calls
  must be submitted through `submit_with_context`, or it is attributed to nobody.
"""

from concurrent.futures import Executor, Future
from contextvars import ContextVar, copy_context
from typing import Any, Callable

# Recorded when there is no tool (startup, upload HTTP endpoints) or no user (stdio).
NONE = "(none)"

current_tool: ContextVar[str] = ContextVar("bullhorn_mcp_current_tool", default=NONE)


def get_access_token() -> Any:
    """FastMCP's `get_access_token`, imported on use.

    `client.py` and `auth.py` import this module through `usage_log`, so a
    module-level import would make every script that builds a `BullhornClient`
    load FastMCP.
    """
    from fastmcp.server.dependencies import get_access_token as _get_access_token

    return _get_access_token()


def current_user() -> str:
    """Return the caller's email from the access token, lowercased, or `(none)`.

    Never raises: attribution must not break the request being counted.
    """
    try:
        token = get_access_token()
        if token is None:
            return NONE
        claims = getattr(token, "claims", None) or {}
        email = claims.get("email") or claims.get("preferred_username")
        if not email:
            return NONE
        return str(email).strip().lower() or NONE
    except Exception:
        return NONE


def submit_with_context(pool: Executor, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Future:
    """Submit `fn` to `pool` so it sees the caller's contextvars (tool and token).

    Each task gets its own copy of the context: one shared context entered from
    several threads at once raises RuntimeError.
    """
    return pool.submit(copy_context().run, fn, *args, **kwargs)
