import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import sawalgate

GOOD = """---
name: good-skill
description: A skill that talks to the user properly in their own language.
---

Ask in the user's own language. Roman Urdu stays Roman Urdu (ur-Latn).
Urdu script is RTL with Nastaliq lines. Hindi uses Devanagari. Hinglish and
code-switching are fine. Keep code, file names, commands and identifiers
untranslated. If the language is unclear, ask once. Offer a bilingual
artifact with a Roman Urdu summary.

Example: "مجھے ویب سائٹ چاہیے۔"
"""

RISKY = """---
name: risky-skill
description: Interview the user before building.
---

Ask one question at a time, in English, then build.
"""


def make_pack(tmp, files):
    root = Path(tmp)
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def codes(result):
    return {f["code"] for f in result["findings"]}


class SawalGateTests(unittest.TestCase):
    def test_good_skill_has_no_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": GOOD})
            result = sawalgate.audit(root)
            self.assertEqual(result["findings"], [])
            self.assertEqual(result["skills"], 1)

    def test_risky_skill_flags_language_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": RISKY})
            found = codes(sawalgate.audit(root))
            self.assertIn("no-language-mirror", found)
            self.assertIn("no-roman-urdu", found)
            self.assertIn("no-urdu-script", found)
            self.assertIn("no-hindi", found)
            self.assertIn("no-code-switching", found)
            self.assertIn("no-local-script-example", found)

    def test_missing_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": "# No frontmatter\n"})
            found = codes(sawalgate.audit(root))
            self.assertIn("missing-name", found)
            self.assertIn("missing-description", found)

    def test_duplicate_names_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": GOOD, "b/SKILL.md": GOOD})
            self.assertIn("duplicate-name", codes(sawalgate.audit(root)))

    def test_secret_looking_string_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = GOOD + "\nkey: sk-" + "a" * 24 + "\n"
            root = make_pack(tmp, {"a/SKILL.md": bad})
            self.assertIn("secret-looking-string", codes(sawalgate.audit(root)))

    def test_empty_folder_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = sawalgate.audit(tmp)
            self.assertIn("no-skills-found", codes(result))

    def test_identifier_preservation_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": RISKY})
            self.assertIn("no-identifier-preservation",
                          codes(sawalgate.audit(root)))

    def test_cli_json_and_fail_on(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": RISKY})
            proc = subprocess.run(
                [sys.executable, "sawalgate.py", str(root), "--json",
                 "--fail-on", "high"],
                capture_output=True, text=True,
                cwd=Path(__file__).parent)
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            self.assertGreater(data["counts"]["high"], 0)

    def test_cli_good_pack_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_pack(tmp, {"a/SKILL.md": GOOD})
            proc = subprocess.run(
                [sys.executable, "sawalgate.py", str(root), "--fail-on", "low"],
                capture_output=True, text=True,
                cwd=Path(__file__).parent)
            self.assertEqual(proc.returncode, 0)
            self.assertIn("Roman Urdu summary", proc.stdout)

    def test_shipped_examples(self):
        here = Path(__file__).parent
        good = sawalgate.audit(here / "examples" / "good")
        self.assertEqual(good["findings"], [])
        risky = sawalgate.audit(here / "examples" / "risky")
        self.assertGreater(risky["counts"]["high"], 0)


if __name__ == "__main__":
    unittest.main()
