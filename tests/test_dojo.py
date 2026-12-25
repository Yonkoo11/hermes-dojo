"""Checks that run the real scripts in a throwaway HERMES_HOME. Standard library only.

    python3 -m unittest discover -s tests -v
"""
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FIXTURE = ROOT / "tests" / "fixtures" / "hermes_v1_1_1_tables.sql"


def run(home, script, *args):
    env = {**os.environ, "HERMES_HOME": str(home)}
    env.pop("OPENROUTER_API_KEY", None)
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        env=env, capture_output=True, text=True, timeout=120,
    )


class DojoTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_docs_only_name_the_command_hermes_registers(self):
        # Hermes derives the slash command from the skill name, so /dojo never existed (issue #6).
        wrong = re.compile(r"(?<![\w-])/dojo\b")
        for name in ("README.md", "SKILL.md", "install.sh", "scripts/tracker.py", "docs/index.html"):
            hits = wrong.findall((ROOT / name).read_text())
            self.assertEqual(hits, [], f"{name} still documents /dojo")
        self.assertRegex((ROOT / "SKILL.md").read_text(), r"(?m)^name: hermes-dojo$")

    def test_pipeline_runs_on_generated_sessions(self):
        seed = run(self.home, "seed_demo_data.py", "--days", "7")
        self.assertEqual(seed.returncode, 0, seed.stderr)
        self.assertIn("Seeded 28 sessions with 223 messages", seed.stdout)
        demo = run(self.home, "demo.py")
        self.assertEqual(demo.returncode, 0, demo.stderr)
        self.assertIn("7 improvements applied", demo.stdout)
        created = sorted(p.parent.name for p in (self.home / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(created), 7, created)

    def test_reads_current_hermes_storage_layout(self):
        con = sqlite3.connect(self.home / "state.db")
        con.executescript(FIXTURE.read_text())
        con.close()
        self.assertEqual(run(self.home, "seed_demo_data.py", "--days", "7").returncode, 0)
        mon = run(self.home, "monitor.py")
        self.assertEqual(mon.returncode, 0, mon.stderr)
        self.assertIn("Sessions analyzed:  28", mon.stdout)
        self.assertIn("Overall success:    57.1%", mon.stdout)

    def test_clearing_demo_data_leaves_real_sessions_alone(self):
        self.assertEqual(run(self.home, "seed_demo_data.py", "--days", "7").returncode, 0)
        con = sqlite3.connect(self.home / "state.db")
        con.execute("INSERT INTO sessions (id, source, started_at) VALUES ('real-1', 'cli', 1.0)")
        con.commit()
        con.close()
        self.assertEqual(run(self.home, "seed_demo_data.py", "--days", "7", "--clear").returncode, 0)
        con = sqlite3.connect(self.home / "state.db")
        real = con.execute("SELECT count(*) FROM sessions WHERE id = 'real-1'").fetchone()[0]
        seeded = con.execute("SELECT count(*) FROM sessions WHERE source = 'dojo-seed'").fetchone()[0]
        con.close()
        self.assertEqual((real, seeded), (1, 28))

    def test_demo_without_any_sessions_explains_instead_of_crashing(self):
        demo = run(self.home, "demo.py")
        self.assertNotIn("Traceback", demo.stderr)
        self.assertEqual(demo.returncode, 1)
        self.assertIn("--reset", demo.stdout)


if __name__ == "__main__":
    unittest.main()
