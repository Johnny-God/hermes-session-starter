# Session Start Toolkit — SOUL.md template

Copy this block into the `SOUL.md` (or system prompt) that Hermes loads every session. Edit the
items to match what you have installed. The `Hermes-Session-Starter` plugin sends the reminder
that points here; this file says what the reminder means.

```markdown
# Session Start Toolkit (locked)
*Run these steps at the start of every session. The first message of a new chat asks for them.*

1. Read `SOUL.md` and the user profile — they are already in context. Confirm they loaded.
2. Recall standing rules: `mnemosyne_recall(query="standing rules preferences environment context", limit=10)`.
   (If you use a different memory backend, call its search tool with the same intent.)
3. Load the matching skills for this session's topic. Check the skill index before acting.
4. Check recent context: `session_search(after="24h", sort="newest", limit=5)`.
5. Note the current time in the user's time zone.
6. Rename the session to its first real topic once you know it.
7. Reply in one line: `toolkit loaded X/N` (X = items run successfully, N = total items).
```

## Notes

- The plugin counts the numbered items in this block (from the `Session Start Toolkit` heading to
  the next heading) and fills `{items}` in the reminder with that count. Edit the list and the
  reminder follows on the next new session. The `items` config setting is only a fallback for
  when no block is found.
- The toolkit is locked on purpose: the plugin reminds the agent to run it, and the agent must not
  edit or skip these steps without your approval.
- Items that need tools you do not have: replace them or drop them. A toolkit item the agent
  cannot complete should be removed, not left as a no-op.
- If you have a watchdog or self-check, give it a one-line command here so the agent can verify
  the toolkit ran.
