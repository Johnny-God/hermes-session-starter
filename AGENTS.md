> Inherits the project rules: `~/.hermes/PROJECT_RULES.md`. This file is the contract for
> `Hermes-Session-Starter` — keep it current: a change and its docs are one change.

# Hermes-Session-Starter

## What
Public Hermes plugin: injects a Session Start Toolkit reminder into each new local chat

## Running
Use `/usr/bin/python3`, not a bare `python3`: on this VM the bare name resolves to the Hermes
venv, which lacks project dependencies. `scripts/check_all.sh` pins the same interpreter.

```bash
/usr/bin/python3 Hermes-Session-Starter.py
```
If this is ever called from cron, the `~/.hermes/scripts/` entry is a **shim** that execs
this repo copy — never a fork.

## Key files
- `Hermes-Session-Starter.py` — entry point
- `paths.py` — path resolution; import `ROOT`, never type an absolute path
- `NOTES.md` — session log; label every entry (FINDING/HYPOTHESIS/FIX/RULE/TRAP/OPEN)
- `tests/` + `scripts/check_all.sh` — the runnable oracle
- `.hermes/skills.toml` — skills auto-loaded when working in this directory

## Where the record lives
- Vault: `01-Domain/Projects/Hermes-Session-Starter.md` (Last Session / Next Steps — read before work, update after)
- Notes: `NOTES.md`

## Agent skills
- Issue tracker: GitHub issues via `gh` — `docs/agents/issue-tracker.md` (it also carries the
  Wayfinding operations that `wayfinder` reads).
- Triage labels: `docs/agents/triage-labels.md`.
- Domain docs: `CONTEXT.md` + `docs/adr/`; consumption rules in `docs/agents/domain.md`.
- Workflow: the `project-creation` skill — grill → publish → spec/tickets (or wayfinder) →
  build → post-build architecture pass.

## Post-scaffold (agent)
1. Write the real entry point; fill in `What` above.
2. `git add -A && git commit` and push to the GitHub remote.
3. If this project is absent from the codebase-memory graph, index it (`index_repository`).
