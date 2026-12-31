#!/usr/bin/env python3
"""Hermes-Session-Starter.py — install / status / uninstall the session-starter plugin.

    python3 Hermes-Session-Starter.py install
    python3 Hermes-Session-Starter.py status
    python3 Hermes-Session-Starter.py uninstall
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLUGIN_SRC = ROOT / "plugin" / "session-starter"
HERMES_HOME = Path.home() / ".hermes"
PLUGIN_DST = HERMES_HOME / "plugins" / "session-starter"


def _hermes(*args):
    return subprocess.run(["hermes", *args], text=True, capture_output=True)


def install():
    PLUGIN_DST.parent.mkdir(parents=True, exist_ok=True)
    if PLUGIN_DST.exists():
        shutil.rmtree(PLUGIN_DST)
    shutil.copytree(PLUGIN_SRC, PLUGIN_DST, ignore=shutil.ignore_patterns("__pycache__"))
    for args in (
        ("plugins", "enable", "session-starter"),
        ("config", "set", "plugins.entries.session-starter.allow_gateway_injection", "true"),
    ):
        r = _hermes(*args)
        if r.returncode != 0:
            print(r.stderr.strip() or r.stdout.strip())
            return 1
    print(f"Installed {PLUGIN_DST}")
    print("Restart the gateway so the hook goes live:  hermes gateway restart")
    return 0


def status():
    try:
        import yaml
        cfg = yaml.safe_load((HERMES_HOME / "config.yaml").read_text()) or {}
    except Exception:
        cfg = {}
    plugins = cfg.get("plugins") or {}
    enabled = "session-starter" in (plugins.get("enabled") or [])
    allowed = bool(((plugins.get("entries") or {}).get("session-starter") or {}).get("allow_gateway_injection"))
    print(f"plugin dir present:  {PLUGIN_DST.exists()}")
    print(f"enabled in config:   {enabled}")
    print(f"gateway injection:   {allowed}")
    log = HERMES_HOME / "logs" / "session-starter.log"
    if log.exists():
        lines = log.read_text(errors="replace").splitlines()
        print(f"last decision:       {lines[-1] if lines else '(empty)'}")
    return 0 if (PLUGIN_DST.exists() and enabled and allowed) else 1


def uninstall():
    _hermes("plugins", "disable", "session-starter")
    if PLUGIN_DST.exists():
        shutil.rmtree(PLUGIN_DST)
    print("Removed. Restart the gateway to drop the hook:  hermes gateway restart")
    return 0


def main(argv):
    cmd = argv[0] if argv else "install"
    if cmd == "install":
        return install()
    if cmd == "status":
        return status()
    if cmd == "uninstall":
        return uninstall()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
