import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.route import route

ROOT = Path(__file__).resolve().parents[1]


def score(value, profile="balanced", **flags):
    return route({**dict.fromkeys("CURDKV", value), **flags}, profile)


class Routing(unittest.TestCase):
    def test_examples(self):
        for values, expected, tier in [
            ((2, 1, 1, 1, 1, 1), 1.25, 1),
            ((7, 5, 8, 6, 7, 7), 6.85, 3),
            ((7, 6, 9, 7, 8, 8), 7.60, 4),
        ]:
            row = route(dict(zip("CURDKV", values)), "balanced")
            self.assertEqual((row["score"], row["tier"]), (expected, tier))

    def test_boundaries(self):
        for tier, limit in enumerate((2.5, 5, 7.5), 1):
            self.assertEqual(score(limit)["tier"], tier)
            self.assertEqual(score(limit + .01)["tier"], tier + 1)
            self.assertEqual(score(limit - .3, "production")["tier"], tier + 1)
        self.assertEqual(score(2.8, "economy")["tier"], 1)
        self.assertEqual(score(2.81, "economy")["tier"], 2)

    def test_floors_after_discounts(self):
        for profile in ("economy", "balanced", "turbo", "production"):
            for key in "UKVR":
                row = score(1, profile, mechanical=True, cheap_verify=True, **{key: 8})
                self.assertGreaterEqual(row["tier"], 3)
            self.assertEqual(score(1, profile, R=9)["tier"], 4)
            self.assertEqual(score(1, profile, contract=True)["tier"], 4)

    def test_escalation(self):
        self.assertEqual(score(3, mechanical=True, failed=1)["tier"], 2)
        self.assertEqual(score(4, failed=6)["tier"], 4)
        self.assertEqual(score(4, cheap_verify=True)["tier"], 1)
        self.assertEqual(score(4, "production", cheap_verify=True)["tier"], 2)

    def test_tool_risk(self):
        row = route(dict(deterministic=True, R=9), "balanced")
        self.assertEqual(row["tier"], 0)
        self.assertIn("authorization", row["qa"])

    def test_invalid_units(self):
        for unit in [None, [], {}, {"deterministic": True},
                     *[dict(deterministic=True, R=r) for r in (False, 0, 11, "8", None)],
                     *[dict(deterministic=True, R=1, **f) for f in
                       (dict(contract=True), dict(U=8), dict(failed=1))]]:
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                route(unit, "balanced")
        for options in (dict(C=True), dict(deterministic="false"), dict(contract=1),
                        dict(failed=False), dict(failed=-1), dict(failed=1.5)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                score(2, **options)

    def test_batch_is_atomic(self):
        cmd = [sys.executable, str(ROOT / "scripts/route.py"), "-", "--json"]
        units = [dict(id="آزمون", deterministic=True, R=1)]
        result = subprocess.run(cmd, input=json.dumps(units), text=True, capture_output=True)
        self.assertEqual(json.loads(result.stdout)["units"][0]["id"], "آزمون")
        result = subprocess.run(cmd, input=json.dumps(units + [None]), text=True, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("units[1]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class Inventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "sample repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("commit", "-qm", "base", "--allow-empty")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
            cwd=self.repo, text=True)

    def inventory(self, *args):
        return subprocess.run(["sh", str(ROOT / "scripts/leftovers.sh"), str(self.repo), *args],
                              capture_output=True, text=True)

    def test_detached_base_and_dirty_tree(self):
        other = self.root / "دوم"
        self.git("worktree", "add", "-q", "-b", "feature", str(other))
        self.git("-C", str(other), "commit", "-qm", "private-subject", "--allow-empty")
        self.git("switch", "--detach", "-q")
        (other / "new file").write_text("data")
        before = self.git("show-ref")
        output = self.inventory().stdout
        self.assertIn(f"{other} | feature | dirty | 1 |", output)
        self.assertNotIn("private-subject", output)
        self.assertEqual(self.git("show-ref"), before)
        self.assertEqual((other / "new file").read_text(), "data")

    def test_status_failure(self):
        result = subprocess.run(["sh", str(ROOT / "scripts/leftovers.sh"), str(self.repo)],
                                env=dict(os.environ, GIT_INDEX_FILE=str(self.repo / ".git/HEAD")),
                                capture_output=True, text=True)
        self.assertIn("| unknown |", result.stdout)

    def test_related_process_shows_program_only(self):
        secret = "token-should-not-print"
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", str(self.repo), secret])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        sibling = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", str(self.repo) + "-old"])
        self.addCleanup(sibling.wait)
        self.addCleanup(sibling.kill)
        section = self.inventory().stdout.split("possible related processes", 1)[1]
        lines = [line for line in section.splitlines() if line.startswith(f"{proc.pid} | ")]
        self.assertEqual(len(lines), 1, section)
        self.assertNotIn(secret, section)
        self.assertNotIn(f"{sibling.pid} | ", section)

    def test_base_branch(self):
        self.git("branch", "topic")
        self.assertIn("\ntopic\n", self.inventory("main").stdout)
        self.assertNotEqual(self.inventory("missing").returncode, 0)
