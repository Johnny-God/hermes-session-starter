> Inherits the project rules: `~/.hermes/PROJECT_RULES.md`. This file is the contract for
> `Hermes-Session-Starter` — keep it current: a change and its docs are one change.

# Hermes-Session-Starter

## What
Public Hermes plugin (`session-starter`) that injects a "Run the Session Start Toolkit" reminder as
the first user message of every new local chat session (desktop, TUI, CLI). It ships with a
`SOUL.md` toolkit template and an installer. Standalone: no memory backend, no third-party imports.

## Running
Use `python3` (3.9+); the plugin has no third-party dependencies.

```bash
python3 tests/test_plugin.py          # plugin self-check (ALL PASS)
python3 Hermes-Session-Starter.py install
python3 Hermes-Session-Starter.py status
```

## Key files
- `plugin/session-starter/__init__.py` — the plugin (on_session_open hook, settings, routing)
- `plugin/session-starter/plugin.yaml` — plugin manifest
- `Hermes-Session-Starter.py` — install / status / uninstall helper
- `soul-toolkit-template.md` — generic Session Start Toolkit block for a user's SOUL.md
- `tests/test_plugin.py` — assert-based self-check
- `NOTES.md` — session log; label every entry (FINDING/HYPOTHESIS/FIX/RULE/TRAP/OPEN)

## Where the record lives
- Vault: `01-Domain/Projects/Hermes-Session-Starter.md` (Last Session / Next Steps)
- Notes: `NOTES.md`

## Agent skills
- Issue tracker: GitHub issues via `gh` — `docs/agents/issue-tracker.md`.
- Triage labels: `docs/agents/triage-labels.md`.
- Domain docs: `CONTEXT.md` + `docs/adr/`; consumption rules in `docs/agents/domain.md`.
