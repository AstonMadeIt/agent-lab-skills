"""Tests for skillctl. Run: python3 -m unittest discover -s tests"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def run(root: Path, *args, env=None):
    e = dict(os.environ)
    e.pop("AGENT_LAB_BOT", None)
    if env:
        e.update(env)
    return subprocess.run([sys.executable, str(root / "bin" / "skillctl.py"), *args],
                          capture_output=True, text=True, env=e)


class SkillctlTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "agent-lab-skills"
        shutil.copytree(REPO, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        (self.tmp / "agent-lab").mkdir()
        cfg = json.loads((self.root / "targets.json").read_text())
        cfg["owners"] = ["tester"]
        (self.root / "targets.json").write_text(json.dumps(cfg))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_seed_skills_validate(self):
        r = run(self.root, "validate")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unquoted_colon_is_an_error(self):
        md = self.root / "skills" / "vault-ops" / "SKILL.md"
        text = md.read_text()
        start = text.index('description: "')
        end = text.index("\n", start)
        md.write_text(text[:start] + "description: Use when: anything" + text[end:])
        r = run(self.root, "validate", "vault-ops")
        self.assertEqual(r.returncode, 1)
        self.assertIn("wrap it in double quotes", r.stdout)

    def test_new_requires_provenance_and_validates(self):
        r = run(self.root, "new", "demo-skill", "--description", "Use when testing: the new command", "--model", "test/m")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run(self.root, "validate", "demo-skill")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_bot_cannot_promote(self):
        run(self.root, "new", "demo-skill", "--description", "Use when testing promotion refusal for bots", "--model", "m")
        r = run(self.root, "promote", "demo-skill", "--approved-by", "tester", env={"AGENT_LAB_BOT": "hermes-caretaker"})
        self.assertEqual(r.returncode, 2)
        self.assertIn("Bots propose", r.stderr)

    def test_non_owner_cannot_promote(self):
        run(self.root, "new", "demo-skill", "--description", "Use when testing promotion refusal for non-owners", "--model", "m")
        r = run(self.root, "promote", "demo-skill", "--approved-by", "mallory")
        self.assertEqual(r.returncode, 2)

    def test_promote_updates_lock_and_drift_is_clean(self):
        run(self.root, "manifest")
        run(self.root, "new", "demo-skill", "--description", "Use when testing the full promote flow end to end", "--model", "m")
        r = run(self.root, "promote", "demo-skill", "--approved-by", "tester")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.root / "skills" / "demo-skill").is_dir())
        lock = json.loads((self.root / "skills.lock.json").read_text())
        self.assertIn("demo-skill", lock["skills"])
        r = run(self.root, "link")
        self.assertEqual(r.returncode, 0, r.stdout)
        r = run(self.root, "drift")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_edit_in_place_is_drift(self):
        run(self.root, "manifest")
        run(self.root, "link")
        md = self.root / "skills" / "git-workflow" / "SKILL.md"
        md.write_text(md.read_text() + "\nsneaky edit\n")
        r = run(self.root, "drift")
        self.assertEqual(r.returncode, 1)
        self.assertIn("changed since the lock", r.stdout)

    def test_link_refuses_to_overwrite_a_copy(self):
        dest = self.tmp / "agent-lab" / ".agents" / "skills"
        dest.mkdir(parents=True)
        (dest / "keep.txt").write_text("real data")
        r = run(self.root, "link")
        self.assertEqual(r.returncode, 1)
        self.assertIn("REFUSE", r.stdout)
        self.assertTrue((dest / "keep.txt").exists())


if __name__ == "__main__":
    unittest.main()
