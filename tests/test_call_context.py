"""Tests for call_context (CR51 T47.1): tool and user attribution shared by the usage logs."""

import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

from bullhorn_mcp import call_context

# call_context imports get_access_token at module level, so patch the use site.
TOKEN = "bullhorn_mcp.call_context.get_access_token"


def _token(**claims):
    return SimpleNamespace(claims=claims)


def test_tool_default_none():
    assert call_context.current_tool.get() == "(none)"
    assert call_context.NONE == "(none)"


def test_current_user_from_email_claim_lowercased():
    with patch(TOKEN, return_value=_token(sub="s1", email="Jane.Doe@Example.COM", preferred_username="other@example.com")):
        assert call_context.current_user() == "jane.doe@example.com"


def test_current_user_falls_back_to_preferred_username():
    with patch(TOKEN, return_value=_token(sub="s1", preferred_username="Fallback@Example.com")):
        assert call_context.current_user() == "fallback@example.com"


def test_current_user_none_without_token():
    with patch(TOKEN, return_value=None):
        assert call_context.current_user() == "(none)"
    with patch(TOKEN, return_value=_token(sub="s1")):
        assert call_context.current_user() == "(none)"


def test_current_user_never_raises():
    with patch(TOKEN, side_effect=RuntimeError("no request context")):
        assert call_context.current_user() == "(none)"


def test_plain_pool_loses_tool():
    """The gap submit_with_context closes: a plain submit sees the default."""
    reset = call_context.current_tool.set("find_duplicate_candidates")
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            assert pool.submit(call_context.current_tool.get).result() == "(none)"
    finally:
        call_context.current_tool.reset(reset)


def test_submit_with_context_keeps_tool_in_every_worker():
    barrier = threading.Barrier(4, timeout=10)

    def task(n):
        # The first four tasks wait for each other, so all 4 workers are in use.
        if n < 4:
            barrier.wait()
        return threading.get_ident(), call_context.current_tool.get()

    reset = call_context.current_tool.set("find_duplicate_candidates")
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [call_context.submit_with_context(pool, task, n) for n in range(8)]
            results = [f.result(timeout=10) for f in futures]
    finally:
        call_context.current_tool.reset(reset)

    assert [tool for _, tool in results] == ["find_duplicate_candidates"] * 8
    assert len({ident for ident, _ in results}) == 4


def test_submit_with_context_new_context_per_task():
    """Tasks overlap in time; one shared context would raise RuntimeError on entry."""
    barrier = threading.Barrier(4, timeout=10)

    def task(n):
        barrier.wait()
        call_context.current_tool.set(f"task-{n}")
        return call_context.current_tool.get()

    reset = call_context.current_tool.set("caller")
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [call_context.submit_with_context(pool, task, n) for n in range(4)]
            results = [f.result(timeout=10) for f in futures]
        # A task's own set() stays in its copy and never reaches the caller.
        assert call_context.current_tool.get() == "caller"
    finally:
        call_context.current_tool.reset(reset)

    assert results == [f"task-{n}" for n in range(4)]


def test_submit_with_context_passes_kwargs_and_propagates_errors():
    def task(a, b=0):
        if b < 0:
            raise ValueError("negative")
        return a + b

    with ThreadPoolExecutor(max_workers=1) as pool:
        assert call_context.submit_with_context(pool, task, 1, b=2).result() == 3
        failed = call_context.submit_with_context(pool, task, 1, b=-1)
        assert isinstance(failed.exception(), ValueError)
