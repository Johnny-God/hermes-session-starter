# Hermes-Session-Starter — notes

Label every entry with what it IS. `FINDING:` verified against the source or tool output ·
`HYPOTHESIS:` unverified, always marked · `FIX:` what changed and why · `RULE:` standing
convention · `TRAP:` known pitfall · `OPEN:` unknown. A hypothesis written in the voice of
a finding gets believed and built on — never do it.

## Log

- 2026-12-31 11:23 ET — `FINDING:` project scaffolded by project-forge (type `script`).
- 2026-12-31 11:30 ET — `FINDING:` public plugin built: `plugin/session-starter/` (v1.0.0, reminder
  only, settings via `plugins.entries.session-starter.settings`), installer `Hermes-Session-Starter.py`,
  `soul-toolkit-template.md`, `LICENSE` (MIT), `README.md`, `tests/test_plugin.py`.
- 2026-12-31 11:30 ET — `RULE:` `allow_gateway_injection: true` is required for `ctx.inject_message`;
  without it the host returns False silently (same failure as the private plugin, found the hard way).
- 2026-12-31 11:30 ET — `TRAP:` do not run the installer on this VM — it would overwrite the live
  private `session-starter` (which also does the Mnemosyne seed recall).
- 2026-12-31 11:45 ET — `FIX:` item count read from the SOUL.md "Session Start Toolkit" block
  (heading to next heading); `items` setting is a fallback.
- 2026-12-31 11:50 ET — `FINDING:` published public at https://github.com/Johnny-God/hermes-session-starter
  (remote main == local HEAD verified).
