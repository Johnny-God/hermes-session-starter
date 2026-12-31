#!/usr/bin/env python3
"""Assert-based self-check for the session-starter plugin (no framework).

    python3 tests/test_plugin.py     (exit 0 = all pass)

Covers: fresh-session injection, re-used session skip, non-create skip, source
filter (oneshot/cron skip, desktop/tui/cli pass), kanban platform skip, custom
reminder + item count, surfaces setting, enabled=false, refused injection warning.
"""
import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin" / "session-starter" / "__init__.py"


def load_plugin(row=("desktop", 0)):
    spec = importlib.util.spec_from_file_location("session_starter_under_test", PLUGIN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod._session_row = lambda sid: row
    mod._routing_key = lambda sid: f"key:{sid}"
    mod._log_line = lambda text: None
    mod._default_toolkit_file = lambda: Path("/nonexistent/SOUL.md")
    return mod


class Ctx:
    def __init__(self, accept=True, settings=None):
        self.calls = []
        self.accept = accept
        self.settings = settings or {}

    def register_hook(self, name, fn):
        self.calls.append(("register", name))

    def get_config(self, key, default=None):
        return self.settings.get(key, default)

    def inject_message(self, content, role=None, session_key=None):
        self.calls.append(("inject", role, content, session_key))
        return self.accept


def test_injects_on_fresh_desktop_session():
    m = load_plugin()
    ctx = Ctx()
    m.register(ctx)
    m.on_session_open(session_id="s1", platform="desktop", reason="create")
    sent = [c for c in ctx.calls if c[0] == "inject"]
    assert len(sent) == 1, ctx.calls
    role, content, key = sent[0][1], sent[0][2], sent[0][3]
    assert role == "user" and key == "key:s1", sent
    assert "Session Start Toolkit" in content and "9" in content, content
    print("ok  injects_on_fresh_desktop_session")


def test_skips_reused_and_non_create():
    m = load_plugin(row=("desktop", 2))
    ctx = Ctx()
    m.register(ctx)
    m.on_session_open(session_id="s1", platform="desktop", reason="create")
    m2 = load_plugin()
    m2.register(ctx)
    m2.on_session_open(session_id="s2", platform="desktop", reason="resume")
    assert not [c for c in ctx.calls if c[0] == "inject"], ctx.calls
    print("ok  skips_reused_and_non_create")


def test_source_and_platform_filters():
    ctx = Ctx()
    for source in ("oneshot", "cron", "tool", "api_server"):
        m = load_plugin(row=(source, 0))
        m.register(ctx)
        m.on_session_open(session_id=f"s-{source}", platform="cli", reason="create")
    assert not [c for c in ctx.calls if c[0] == "inject"], ctx.calls
    for source in ("desktop", "tui", "cli"):
        m = load_plugin(row=(source, 0))
        m.register(ctx)
        m.on_session_open(session_id=f"s-{source}", platform=source, reason="create")
    m = load_plugin()
    m.register(ctx)
    m.on_session_open(session_id="s-k", platform="kanban", reason="create")
    sent = [c for c in ctx.calls if c[0] == "inject"]
    assert len(sent) == 3, sent
    print("ok  source_and_platform_filters")


def test_settings_reminder_items_surfaces_enabled():
    ctx = Ctx(settings={"reminder": "Run the checklist ({items} items).", "items": 5})
    m = load_plugin()
    m.register(ctx)
    m.on_session_open(session_id="s1", platform="desktop", reason="create")
    assert ctx.calls[-1][2] == "Run the checklist (5 items).", ctx.calls[-1]

    ctx2 = Ctx(settings={"surfaces": ["tui"]})
    m2 = load_plugin()
    m2.register(ctx2)
    m2.on_session_open(session_id="s1", platform="desktop", reason="create")
    assert not [c for c in ctx2.calls if c[0] == "inject"], ctx2.calls

    ctx3 = Ctx(settings={"enabled": False})
    m3 = load_plugin()
    m3.register(ctx3)
    m3.on_session_open(session_id="s1", platform="desktop", reason="create")
    assert not [c for c in ctx3.calls if c[0] == "inject"], ctx3.calls
    print("ok  settings_reminder_items_surfaces_enabled")


def test_refused_injection_logged_not_raised():
    ctx = Ctx(accept=False)
    m = load_plugin()
    m.register(ctx)
    seen = []
    m._log_line = lambda text: seen.append(text)
    m.on_session_open(session_id="s1", platform="desktop", reason="create")
    assert any("injected=False" in line for line in seen), seen
    print("ok  refused_injection_logged_not_raised")


def test_toolkit_block_count_and_fallback():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        soul = Path(td) / "SOUL.md"
        soul.write_text(
            "# Rules\n\n# Session Start Toolkit (locked)\n"
            "Run these every session.\n\n"
            "1. Load rules\n2. Recall memory\n   - sub bullet is not an item\n"
            "3. Check sessions\n4) Rename session\n\n"
            "```\n9. inside a code fence is not an item\n```\n\n"
            "# Next Section\n5. outside the block is not counted\n"
        )
        m = load_plugin()
        assert m.count_toolkit_items(soul.read_text()) == 4, m.count_toolkit_items(soul.read_text())

        ctx = Ctx(settings={"toolkit_file": str(soul)})
        m.register(ctx)
        m.on_session_open(session_id="s1", platform="desktop", reason="create")
        assert "all 4 items" in ctx.calls[-1][2] and "X/4" in ctx.calls[-1][2], ctx.calls[-1]

        # no block in the file -> fallback setting
        empty = Path(td) / "empty.md"
        empty.write_text("# Just a heading\n")
        ctx2 = Ctx(settings={"toolkit_file": str(empty), "items": 6})
        m2 = load_plugin()
        m2.register(ctx2)
        m2.on_session_open(session_id="s1", platform="desktop", reason="create")
        assert "all 6 items" in ctx2.calls[-1][2], ctx2.calls[-1]
    print("ok  toolkit_block_count_and_fallback")


if __name__ == "__main__":
    test_injects_on_fresh_desktop_session()
    test_skips_reused_and_non_create()
    test_source_and_platform_filters()
    test_settings_reminder_items_surfaces_enabled()
    test_toolkit_block_count_and_fallback()
    test_refused_injection_logged_not_raised()
    print("ALL PASS")
