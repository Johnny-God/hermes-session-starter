"""Path resolution for Hermes-Session-Starter.

Never hardcode an absolute path — derive from __file__ (PROJECT_RULES, Placement).
A literal /home/<user>/... in project code is a bug.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
