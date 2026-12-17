"""Tests for the OpenClaw CLI bridge (missy_cli.py).

The bridge must expose only read-only status/reminders, timezone-validated
reminder writes, and abstaining food lookups — never a direct fluid-log path.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "missy_cli.py"


def run_cli(*args, db=None):
    env = {"PYTHONPATH": str(ROOT), "PATH": __import__("os").environ["PATH"]}
    if sys.platform == "win32":
        env["SystemRoot"] = __import__("os").environ.get("SystemRoot", "")
    if db:
        env["MISSY_DB_PATH"] = str(db)
    else:
        # Use a throwaway DB by default so tests never touch the demo DB.
        env["MISSY_DB_PATH"] = str(tempfile.mkdtemp() + "cli_test.sqlite3")
    proc = subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True, text=True, timeout=60, env=env, cwd=str(ROOT),
    )
    return proc


def parse(proc):
    return json.loads(proc.stdout)


class CliStatusTests(unittest.TestCase):
    def test_status_is_synthetic_summary(self):
        out = parse(run_cli("status"))
        self.assertTrue(out["synthetic"])
        self.assertEqual(out["target_ml"], 1000)
        self.assertIn("not medical advice", out["disclaimer"])

    def test_food_lookup_abstains(self):
        out = parse(run_cli("food", "--name", "banana"))
        self.assertEqual(out["status"], "INSUFFICIENT_DATA")

    def test_food_lookup_unknown_food_abstains(self):
        out = parse(run_cli("food", "--name", "durian"))
        self.assertEqual(out["status"], "INSUFFICIENT_DATA")


class CliReminderTests(unittest.TestCase):
    def test_add_and_list_reminder(self):
        db = tempfile.mkdtemp() + "shared.sqlite3"
        due = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()
        out = parse(run_cli("add-reminder", "--title", "Drink water", "--due-at", due, db=db))
        self.assertTrue(out["id"])
        listed = parse(run_cli("reminders", db=db))["reminders"]
        self.assertTrue(any(r["id"] == out["id"] for r in listed))

    def test_rejects_naive_datetime(self):
        proc = run_cli("add-reminder", "--title", "x", "--due-at", "2026-12-18T09:00:00")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("TIMEZONE_REQUIRED", proc.stdout)

    def test_rejects_out_of_range_time(self):
        far = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
        proc = run_cli("add-reminder", "--title", "x", "--due-at", far)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("REMINDER_TIME_OUT_OF_RANGE", proc.stdout)

    def test_rejects_overlong_title(self):
        due = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        proc = run_cli("add-reminder", "--title", "x" * 81, "--due-at", due)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("INVALID_REMINDER_TITLE", proc.stdout)

    def test_ack_unknown_id_fails(self):
        proc = run_cli("ack", "--id", "00000000-0000-0000-0000-000000000000")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("REMINDER_NOT_PENDING", proc.stdout)


class CliBoundaryTests(unittest.TestCase):
    def test_no_fluid_log_subcommand_exists(self):
        proc = run_cli("--help")
        self.assertNotIn("log", proc.stdout.lower().split("positional")[0] if "positional" in proc.stdout else proc.stdout.replace("positional arguments", "positional"))
        # The decisive check: no subcommand accepts a volume.
        for bad in ("log", "log-fluid", "record", "confirm", "parse"):
            proc2 = run_cli(bad)
            self.assertNotEqual(proc2.returncode, 0, f"{bad} must not be a valid subcommand")


if __name__ == "__main__":
    unittest.main()
