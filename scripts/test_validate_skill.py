#!/usr/bin/env python3
"""Unit tests for scripts/validate_skill.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts import validate_skill as vs


def _make_valid_repo(root: Path) -> Path:
    skill_dir = root / "skills" / "demo-skill"
    (skill_dir / "references").mkdir(parents=True)
    license_text = "MIT License\n\nCopyright (c) 2026 Example\n"
    (root / "LICENSE").write_text(license_text, encoding="utf-8")
    (skill_dir / "LICENSE").write_text(license_text, encoding="utf-8")
    (skill_dir / "references" / "guide.md").write_text(
        "# Guide Title\n\n## Details Section\n\nText.\n", encoding="utf-8"
    )
    (skill_dir / "SKILL.md").write_text(
        "---\n"
        "name: demo-skill\n"
        "description: Demo skill description.\n"
        "license: MIT\n"
        "metadata:\n"
        '  version: "1.0.0"\n'
        "---\n\n"
        "# Demo Skill\n\n"
        'See [guide](references/guide.md#details-section "Optional Title") and [ref][g].\n\n'
        "```markdown\n"
        "[fake-example](does-not-exist.md)\n"
        "```\n\n"
        "[g]: references/guide.md\n",
        encoding="utf-8",
    )
    return root


class ValidateSkillTests(unittest.TestCase):
    def test_valid_repo_passes_with_titled_ref_and_fenced_example(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            errors = vs.validate_repo(root, "demo-skill")
            self.assertEqual(errors, [])

    def test_invalid_yaml_syntax_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            skill_md = root / "skills" / "demo-skill" / "SKILL.md"
            skill_md.write_text(
                "---\nname: demo-skill\n: broken line\n---\n# Body\n",
                encoding="utf-8",
            )
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("YAML" in e for e in errors), errors)

    def test_list_description_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            skill_md = root / "skills" / "demo-skill" / "SKILL.md"
            skill_md.write_text(
                "---\nname: demo-skill\ndescription:\n  - item1\n  - item2\nlicense: MIT\n---\n# Body\n",
                encoding="utf-8",
            )
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("'description'" in e for e in errors), errors)

    def test_multiline_description_over_1024_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            skill_md = root / "skills" / "demo-skill" / "SKILL.md"
            long_desc = "a" * 600
            skill_md.write_text(
                "---\n"
                "name: demo-skill\n"
                "description: >\n"
                f"  {long_desc}\n"
                f"  {long_desc}\n"
                "license: MIT\n"
                "---\n# Body\n",
                encoding="utf-8",
            )
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("exceeds 1024" in e for e in errors), errors)

    def test_broken_reference_link_and_anchor_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            skill_md = root / "skills" / "demo-skill" / "SKILL.md"
            skill_md.write_text(
                "---\nname: demo-skill\ndescription: ok\nlicense: MIT\n---\n"
                "# Demo\n\n"
                "[missing ref][nope]\n\n"
                "[bad anchor](references/guide.md#nonexistent)\n",
                encoding="utf-8",
            )
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("Undefined reference link" in e for e in errors), errors)
            self.assertTrue(any("Broken anchor" in e for e in errors), errors)

    def test_missing_bundled_license_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            (root / "skills" / "demo-skill" / "LICENSE").unlink()
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("bundled LICENSE" in e for e in errors), errors)

    def test_fine_grained_github_token_detected_and_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            fake_tok = "github_" + "pat_" + "1234567890ABCDEFGHIJKL"
            (root / "README.md").write_text(f"leak: {fake_tok}\n", encoding="utf-8")
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("fine-grained token" in e and "[REDACTED]" in e for e in errors), errors)
            self.assertFalse(any(fake_tok in e for e in errors), errors)

    def test_classic_github_token_redacted_in_error_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            fake_tok = "ghp_" + "1234567890ABCDEFGHIJKL"
            (root / "README.md").write_text(f"leak: {fake_tok}\n", encoding="utf-8")
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(any("classic token" in e and "[REDACTED]" in e for e in errors), errors)
            self.assertFalse(any(fake_tok in e for e in errors), errors)

    def test_secrets_redacted_even_in_yaml_and_broken_link_diagnostics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            fake_tok = "github_" + "pat_" + "ZYXWVUTSRQ9876543210AB"
            skill_md = root / "skills" / "demo-skill" / "SKILL.md"
            skill_md.write_text(
                f"---\nname: demo-skill\n{fake_tok}\n---\n# Body\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text(f"[broken]({fake_tok}.md)\n", encoding="utf-8")
            errors = vs.validate_repo(root, "demo-skill")
            self.assertTrue(errors)
            self.assertFalse(any(fake_tok in e for e in errors), errors)

    def test_fallback_parser_rejects_unquoted_colon_alias_and_bad_escape(self) -> None:
        with self.assertRaises(ValueError):
            vs._parse_yaml_mapping(["name: ok", "description: plain: value"])
        with self.assertRaises(ValueError):
            vs._parse_yaml_mapping(["name: ok", "description: *undefined_alias"])
        with self.assertRaises(ValueError):
            vs._parse_yaml_mapping(["name: ok", r'description: "bad \q escape"'])
        with self.assertRaises(ValueError):
            vs._parse_yaml_mapping(["name: ok", ": bad"])
        parsed = vs._parse_yaml_mapping(
            ["name: ok", "description: >", "  " + "x" * 600, "  " + "y" * 600]
        )
        self.assertGreater(len(parsed["description"]), 1024)


if __name__ == "__main__":
    unittest.main()
