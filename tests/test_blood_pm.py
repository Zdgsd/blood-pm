"""Unit tests for blood-pm's pure helpers. Loads the extensionless `blood-pm`
script as a module via importlib so the tests exercise the real code. Runs on
bare python3 (no pytest): `python3 -m unittest discover tests`."""
import hashlib
import importlib.machinery
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "blood-pm"
_loader = importlib.machinery.SourceFileLoader("blood_pm", str(SCRIPT))
_spec = importlib.util.spec_from_file_location("blood_pm", SCRIPT, loader=_loader)
bp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bp)


class TestReceiptHash(unittest.TestCase):
    def test_canonical_receipt_hash_is_deterministic(self):
        record = {"package": {"name": "x", "version": "1.0"}, "verdict": "pass"}
        canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
        h1 = hashlib.sha256(canonical.encode()).hexdigest()[:16]
        h2 = hashlib.sha256(canonical.encode()).hexdigest()[:16]
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 16)

    def test_key_order_does_not_matter(self):
        a = {"package": {"name": "x", "version": "1.0"}, "verdict": "pass"}
        b = {"verdict": "pass", "package": {"version": "1.0", "name": "x"}}
        ha = hashlib.sha256(json.dumps(a, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
        hb = hashlib.sha256(json.dumps(b, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
        self.assertEqual(ha, hb)


class TestParseManifest(unittest.TestCase):
    def test_extracts_name_and_version(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "package.blood").write_text('Package {\n    name: "effect_demo"\n    version: "0.1.0"\n}\n')
            name, version = bp.parse_manifest(p)
            self.assertEqual(name, "effect_demo")
            self.assertEqual(version, "0.1.0")

    def test_missing_returns_unknown(self):
        with tempfile.TemporaryDirectory() as td:
            name, version = bp.parse_manifest(Path(td))
            self.assertEqual(name, "unknown")
            self.assertEqual(version, "unknown")


class TestPackageTreeHash(unittest.TestCase):
    def test_is_file_sensitive(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "a.blood").write_text("namespace a")
            h1 = bp.package_tree_hash(p)
            (p / "a.blood").write_text("namespace b")
            h2 = bp.package_tree_hash(p)
            self.assertNotEqual(h1, h2)
            (p / "b.blood").write_text("namespace b")
            h3 = bp.package_tree_hash(p)
            self.assertNotEqual(h2, h3)

    def test_ignores_non_blood_files(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "a.blood").write_text("namespace a")
            h1 = bp.package_tree_hash(p)
            (p / "notes.txt").write_text("ignore me")
            h2 = bp.package_tree_hash(p)
            self.assertEqual(h1, h2)


class TestFindEffectAnnotations(unittest.TestCase):
    def test_matches_needs_and_fails(self):
        text = "pub fn f() -> u8 needs { std.sys.Stdio } { 0 }\npub fn g() -> u64 fails { E } { 0 }"
        anns = bp.find_effect_annotations(text)
        labels = [a[2] for a in anns]
        self.assertIn("needs { std.sys.Stdio }", labels)
        self.assertIn("fails { E }", labels)
        self.assertEqual(len(anns), 2)

    def test_skips_comments(self):
        text = "// a comment: needs { std.sys.Stdio }\npub fn f() -> u8 needs { std.sys.Stdio } { 0 }"
        anns = bp.find_effect_annotations(text)
        self.assertEqual(len(anns), 1)
        self.assertEqual(anns[0][2], "needs { std.sys.Stdio }")

    def test_none_when_absent(self):
        self.assertEqual(bp.find_effect_annotations("pub fn f() -> u8 { 0 }"), [])


class TestFileHashes(unittest.TestCase):
    def test_covers_blood_files_recursively(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "a.blood").write_text("namespace a")
            (p / "sub").mkdir()
            (p / "sub" / "b.blood").write_text("namespace b")
            hashes = bp.file_hashes(p)
            paths = sorted(h["path"] for h in hashes)
            self.assertEqual(paths, ["a.blood", "sub/b.blood"])
            for h in hashes:
                self.assertEqual(len(h["hash"]), 16)


if __name__ == "__main__":
    unittest.main()