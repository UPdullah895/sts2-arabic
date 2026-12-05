#!/usr/bin/env python3
"""Branch-aware paths shared by every tool in this repo.

Slay the Spire 2 ships several Steam branches, and the beta branch carries content
that the stable branch does not have yet (new cards, reworked cards). A translation
that is complete on one branch is silently incomplete on the other, so every table,
baseline and report is stored per branch:

    build/branches/<branch>/<lang>/<table>.json   extracted game tables
    build/baseline/<branch>.json                  English each string was written from

Branch defaults to "stable". Pass --branch beta on any tool to work against the
beta extraction.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
BRANCHES = os.path.join(BUILD, "branches")
BASELINES = os.path.join(BUILD, "baseline")
SRC = os.path.join(ROOT, "src")
DEFAULT_BRANCH = "public-beta"

GAME_DIR = os.path.expanduser(
    "~/.local/share/Steam/steamapps/common/Slay the Spire 2")
DEFAULT_PCK = os.path.join(GAME_DIR, "SlayTheSpire2.pck")


def branch_from_argv(argv=None):
    import sys
    argv = sys.argv if argv is None else argv
    if "--branch" in argv:
        return argv[argv.index("--branch") + 1]
    return DEFAULT_BRANCH


def tables_dir(branch, lang):
    return os.path.join(BRANCHES, branch, lang)


def baseline_path(branch):
    return os.path.join(BASELINES, f"{branch}.json")


def available_branches():
    if not os.path.isdir(BRANCHES):
        return []
    return sorted(d for d in os.listdir(BRANCHES)
                  if os.path.isdir(os.path.join(BRANCHES, d)))
