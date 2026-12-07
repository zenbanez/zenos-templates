"""Verification suite for zenos-templates-rc."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIR = ROOT / "templates"

TEXT_EXTENSIONS = {".md", ".py", ".json", ".jsonl", ".yml", ".yaml", ".txt", ".svg", ""}
FORBIDDEN_PATTERNS = [
    re.compile(r"\bzen-os\b"),
    re.compile(r"\bzenos-rc0\b", re.IGNORECASE),
    re.compile(r"\brc0/clean-seed\b", re.IGNORECASE),
    re.compile(r"\brc0/review-base\b", re.IGNORECASE),
    re.compile(r"\bzenos-seed-lab\b", re.IGNORECASE),
    re.compile(r"\bno redistribution\b", re.IGNORECASE),
    re.compile(r"\bLICENSE-docs\b"),
    re.compile(r"[A-Za-z]:\\Users\\[^\\\s]+"),
    re.compile(r"/(?:home|Users)/[^/\s]+/"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{18,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


class TemplateConformanceTest(unittest.TestCase):
    def test_required_top_level_files_exist(self):
        for name in ("README.md", "CONTRIBUTING.md", "TEMPLATE-CATALOG.md", "LICENSE", "NOTICE"):
            self.assertTrue((ROOT / name).is_file(), f"Missing {name}")
        self.assertFalse((ROOT / "LICENSE-docs").exists(), "Unified Apache-2.0 repo must not ship LICENSE-docs")

    def test_every_template_has_readme(self):
        dirs = [p for p in sorted(TEMPLATES_DIR.iterdir()) if p.is_dir()]
        self.assertGreaterEqual(len(dirs), 4)
        for d in dirs:
            with self.subTest(template=d.name):
                self.assertTrue((d / "README.md").is_file(), f"{d.name} missing README.md")

    def test_no_private_disclosures_or_secrets(self):
        hits = []
        for path in sorted(ROOT.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or ".git" in path.parts:
                continue
            if path == Path(__file__).resolve():
                continue
            if path.suffix not in TEXT_EXTENSIONS:
                continue
            text = path.read_text(encoding="utf-8")
            for pat in FORBIDDEN_PATTERNS:
                m = pat.search(text)
                if m:
                    hits.append((path.relative_to(ROOT).as_posix(), m.group(0)))
        self.assertEqual(hits, [], f"Forbidden pattern hits: {hits}")

    def test_clinic_operations_suite(self):
        clinic_dir = TEMPLATES_DIR / "clinic-operations"
        suite = unittest.defaultTestLoader.discover(str(clinic_dir), pattern="test_*.py", top_level_dir=str(clinic_dir))
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        self.assertTrue(result.wasSuccessful(), "clinic-operations tests failed")

    def test_music_studio_house_suite(self):
        music_dir = TEMPLATES_DIR / "music-studio-house"
        suite = unittest.defaultTestLoader.discover(str(music_dir), pattern="test_*.py", top_level_dir=str(music_dir))
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        self.assertTrue(result.wasSuccessful(), "music-studio-house tests failed")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TemplateConformanceTest)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
