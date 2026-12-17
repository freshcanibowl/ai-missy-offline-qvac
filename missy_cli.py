#!/usr/bin/env python3
"""AI Missy CLI bridge for OpenClaw.

Deterministic, thin wrapper around core.py so an OpenClaw agent can query
status, manage reminders, and look up the food index via its exec tool.
Fluid logging is deliberately NOT exposed here: it stays confirmation-gated
behind the local QVAC extraction flow in the web app / HTTP server, so the
agent can never write an unverified observation straight into SQLite.
"""
import argparse
import json
import os
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from core import acknowledge, add_reminder, connect, food_lookup, reminders, summary  # noqa: E402
from server import DB as _SERVER_DB  # single source of truth for the demo DB path

# Same DB the web server uses (MISSY_DB_PATH env overrides, matching server.py).
DB_PATH = os.environ.get("MISSY_DB_PATH", str(_SERVER_DB))


def _out(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def cmd_status(_args):
    with closing(connect(DB_PATH)) as conn:
        _out(summary(conn))


def cmd_reminders(_args):
    with closing(connect(DB_PATH)) as conn:
        _out({"reminders": reminders(conn)})


def cmd_add_reminder(args):
    with closing(connect(DB_PATH)) as conn:
        _out(add_reminder(conn, args.title, args.due_at))


def cmd_ack(args):
    with closing(connect(DB_PATH)) as conn:
        _out(acknowledge(conn, args.id))


def cmd_food(args):
    _out(food_lookup(args.name))


def main():
    parser = argparse.ArgumentParser(description="AI Missy care CLI (OpenClaw bridge)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Synthetic fluid-record summary (read-only)")
    sub.add_parser("reminders", help="List reminders (read-only)")

    p_add = sub.add_parser("add-reminder", help="Add a reminder (timezone-aware, <=2 days out)")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--due-at", required=True, help="ISO 8601 datetime with timezone, e.g. 2026-12-18T09:00:00+08:00")

    p_ack = sub.add_parser("ack", help="Acknowledge a pending reminder")
    p_ack.add_argument("--id", required=True)

    p_food = sub.add_parser("food", help="Demo food index lookup (always abstains on nutrition)")
    p_food.add_argument("--name", required=True)

    sub.choices["status"].set_defaults(func=cmd_status)
    sub.choices["reminders"].set_defaults(func=cmd_reminders)
    p_add.set_defaults(func=cmd_add_reminder)
    p_ack.set_defaults(func=cmd_ack)
    p_food.set_defaults(func=cmd_food)

    args = parser.parse_args()
    try:
        args.func(args)
    except (ValueError, TypeError, KeyError) as exc:
        _out({"error": str(exc)})
        sys.exit(1)


if __name__ == "__main__":
    main()
