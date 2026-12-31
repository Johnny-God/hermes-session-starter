"""session-starter — inject a "Run the Session Start Toolkit" reminder into each new local chat.

On a new local chat session (desktop, TUI, CLI) an ordinary user message is queued
before the first turn, so the agent runs its Session Start Toolkit and answers it.
The message is committed to the session, so it shows in the chat like a user turn.

Settings live in config.yaml under ``plugins.entries.session-starter.settings``:

    reminder        str   the message text; "{items}" is replaced by the count below
    items           int   how many toolkit items the reminder names (default 9)
    surfaces        list  created_source values that get the reminder
                          (default ["desktop", "tui", "cli"])
    skip_platforms  list  platform values that never get it (default ["kanban"])
    enabled         bool  false turns the reminder off without disabling the plugin

The host refuses an injection unless
``plugins.entries.session-starter.allow_gateway_injection: true`` is set.

No third-party imports, no memory backend, no database access beyond a read-only
lookup of the new session's row (created_source, message_count). Every decision
writes one line to ``~/.hermes/logs/session-starter.log``.
"""

from __future__ import annotations

import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict

log = logging.getLogger("session-starter")

DEFAULT_REMINDER = (
    "Run the Session Start Toolkit before you answer — all {items} items regardless of "
    "relevance. Reply to this message in one line only: toolkit loaded X/{items} "
    "(X = items run successfully, {items} = total items)."
)
DEFAULT_ITEMS = 9
DEFAULT_SURFACES = ("desktop", "tui", "cli")
DEFAULT_SKIP_PLATFORMS = ("kanban",)
LOG_PATH = Path.home() / ".hermes" / "logs" / "session-starter.log"

_CTX = None
_GET: Callable[[str, Any], Any] = lambda key, default=None: default


def _settings() -> Dict[str, Any]:
    def _list(key: str, default):
        val = _GET(key, list(default))
        if isinstance(val, (list, tuple)):
            out = tuple(str(v) for v in val if str(v).strip())
            return out
        return tuple(default)

    reminder = _GET("reminder", DEFAULT_REMINDER)
    if not isinstance(reminder, str) or not reminder.strip():
        reminder = DEFAULT_REMINDER
    items = _GET("items", DEFAULT_ITEMS)
    if not isinstance(items, int) or isinstance(items, bool) or items < 1:
        items = DEFAULT_ITEMS
    enabled = _GET("enabled", True)
    return {
        "enabled": enabled if isinstance(enabled, bool) else True,
        "reminder": reminder.replace("{items}", str(items)),
        "surfaces": _list("surfaces", DEFAULT_SURFACES),
        "skip_platforms": _list("skip_platforms", DEFAULT_SKIP_PLATFORMS),
    }


def _log_line(text: str) -> None:
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    except Exception:
        pass


def _session_row(session_id: str):
    """(created_source, message_count) for the session, or (None, None) if unreadable."""
    try:
        db = Path.home() / ".hermes" / "state.db"
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=1)
        try:
            row = con.execute(
                "select created_source, message_count from sessions where id=?", (session_id,)
            ).fetchone()
        finally:
            con.close()
        return row if row else (None, None)
    except Exception:
        return (None, None)


def _routing_key(session_id: str) -> str:
    """Gateway routing key for a local session: agent:<profile>:local:dm:<session_id>."""
    try:
        from gateway.session import Platform, SessionSource, build_session_key
        src = SessionSource(platform=Platform.LOCAL, chat_id=session_id, chat_type="dm")
        return build_session_key(src)
    except Exception:
        return session_id


def on_session_open(session_id=None, platform=None, reason=None, **kwargs) -> None:
    """Queue the reminder on a fresh local chat (create only, zero messages)."""
    if _CTX is None or not session_id:
        return
    cfg = _settings()
    if not cfg["enabled"]:
        return
    if reason != "create":
        return
    stamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    if platform in cfg["skip_platforms"]:
        _log_line(f"{stamp} session={session_id} platform={platform} reason={reason} skip=platform")
        return
    created_source, message_count = _session_row(session_id)
    if created_source is None:  # DB unreadable: decide from the surface alone
        allow = platform in ("desktop", "tui")
    else:
        allow = created_source in cfg["surfaces"] and (message_count or 0) == 0
    if not allow:
        _log_line(
            f"{stamp} session={session_id} platform={platform} reason={reason} "
            f"skip=source created_source={created_source} messages={message_count}"
        )
        return
    key = _routing_key(session_id)
    ok = False
    err = ""
    try:
        ok = bool(_CTX.inject_message(cfg["reminder"], role="user", session_key=key))
    except Exception as exc:  # a hook must never break the session
        err = f" error={exc!r}"
    _log_line(
        f"{stamp} session={session_id} platform={platform} reason={reason} "
        f"created_source={created_source} key={key} injected={ok}{err}"
    )
    if not ok:
        log.warning(
            "session-starter: injection refused for session %s; check "
            "plugins.entries.session-starter.allow_gateway_injection: true", session_id
        )


def register(ctx) -> None:
    global _CTX, _GET
    _CTX = ctx
    try:
        _GET = ctx.get_config
    except Exception:
        _GET = lambda key, default=None: default
    ctx.register_hook("on_session_open", on_session_open)
