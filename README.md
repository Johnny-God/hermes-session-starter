# Hermes-Session-Starter

A Hermes Agent plugin that makes every new chat run your **Session Start Toolkit**.

On a new local chat session (desktop, TUI, or CLI), the plugin queues a short user message
before the first turn:

> Run the Session Start Toolkit before you answer — all 9 items regardless of relevance.
> Reply to this message in one line only: toolkit loaded X/9 (X = items run successfully, 9 = total items).

The agent runs the toolkit, answers in one line, and then your real message follows. The reminder
is stored as a normal user message, so you can see it ran.

## Why

Agents do not reliably run standing checks on their own. A rule in the system prompt says "do this",
but the agent can skip it. This plugin puts the instruction in the turn itself, in code, before
the agent writes anything. You no longer have to type "run the toolkit" in every new chat.

Pair it with a **Session Start Toolkit** section in your `SOUL.md` (template:
[`soul-toolkit-template.md`](soul-toolkit-template.md)). The plugin sends the reminder; `SOUL.md`
holds the steps.

## Requirements

- Hermes Agent with the `on_session_open` plugin hook and `ctx.inject_message`
- Python 3.9+ (no third-party packages for the plugin)

## Install

### Option A — installer script

```bash
git clone https://github.com/Johnny-God/hermes-session-starter.git
cd hermes-session-starter
python3 Hermes-Session-Starter.py install
hermes gateway restart
```

### Option B — manual

```bash
cp -r plugin/session-starter ~/.hermes/plugins/session-starter
hermes plugins enable session-starter
hermes config set plugins.entries.session-starter.allow_gateway_injection true
hermes gateway restart
```

`allow_gateway_injection` is required. Without it the host refuses the message and the log shows
`injected=False`.

To check the install: `python3 Hermes-Session-Starter.py status`.

## Configure

All settings are optional. Add them under `plugins.entries.session-starter.settings` in
`~/.hermes/config.yaml`:

```yaml
plugins:
  entries:
    session-starter:
      allow_gateway_injection: true
      settings:
        enabled: true
        toolkit_file: "/home/you/.hermes/SOUL.md"   # default: <HERMES_HOME>/SOUL.md
        items: 9                                    # fallback only
        reminder: "Run the Session Start Toolkit before you answer — all {items} items. Reply in one line: toolkit loaded X/{items}."
        surfaces: [desktop, tui, cli]   # created_source values that get the reminder
        skip_platforms: [kanban]        # platform values that never get it
```

`{items}` in `reminder` is replaced by the number of numbered items in the
**Session Start Toolkit** block of `toolkit_file` (default `<HERMES_HOME>/SOUL.md`). The block
starts at the heading that contains `Session Start Toolkit` and runs to the next heading; lines
like `1. ...` or `2) ...` are counted, fenced code blocks are ignored. If the file or block is
missing, the `items` setting (default 9) is used. Edit the toolkit block and the count follows on
the next new session — no config change needed.

## When it fires

| Condition | Result |
|---|---|
| `reason` is `create` | continues |
| `created_source` in `surfaces` (default desktop/tui/cli), `message_count == 0` | injects |
| `created_source` is `oneshot`, `cron`, `tool`, `api_server`, `acp`, ... | skipped |
| `platform` in `skip_platforms` (default `kanban`) | skipped |
| any other reason (resume, fork, ...) | skipped |

Subagent and one-shot sessions never get the reminder.

## How it works

- `on_session_open(session_id, platform, reason)` fires when a session is created.
- The plugin reads the new session row (read-only) for `created_source` and `message_count`.
- It builds the gateway routing key `agent:<profile>:local:dm:<session_id>` and calls
  `ctx.inject_message(reminder, role="user", session_key=key)`.
- One log line per decision goes to `~/.hermes/logs/session-starter.log`.

## Troubleshooting

| Symptom | Check |
|---|---|
| No reminder in a new chat | `tail ~/.hermes/logs/session-starter.log` — `injected=False` means `allow_gateway_injection` is off; no line means the plugin is not enabled or the gateway was not restarted |
| `injected=False` | `hermes config set plugins.entries.session-starter.allow_gateway_injection true`, then `hermes gateway restart` |
| Fires on sessions it should skip | Check `created_source` of the row: `sqlite3 ~/.hermes/state.db "select created_source,message_count from sessions where id='<id>'"` |

## Test

```bash
python3 tests/test_plugin.py     # ALL PASS
```

## Uninstall

```bash
python3 Hermes-Session-Starter.py uninstall
hermes gateway restart
```

## License

MIT — see [LICENSE](LICENSE).
