#!/usr/bin/env python3
"""Smoke oracle for Hermes-Session-Starter — the smallest thing that fails if the wiring breaks.

No framework, no fixtures: `scripts/check_all.sh` runs every tests/test_*.py and fails loud.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def test_layout():
    import paths
    assert paths.ROOT == ROOT, f"paths.ROOT is {paths.ROOT}, expected {ROOT}"
    for required in ("AGENTS.md", "NOTES.md", "Hermes-Session-Starter.py", "scripts/check_all.sh"):
        assert (ROOT / required).exists(), f"missing {{required}}"
    print("ok layout")


def test_entry_compiles():
    entry = ROOT / "Hermes-Session-Starter.py"
    compile(entry.read_text(), str(entry), "exec")
    print("ok entry compiles")


if __name__ == "__main__":
    test_layout()
    test_entry_compiles()
    print("SMOKE_OK")
