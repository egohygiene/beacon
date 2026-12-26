"""Offline integration tests including invalid variations of the synthetic guide."""

import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import jsonschema

import manual


class ManualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.source = cls.root / "source.json"
        cls.original = cls.root / "private"
        cls.prompt = cls.root / "input.md"
        cls.prompt.write_bytes(b"Synthetic prompt.\r\nKeep trailing spaces.  \n")
        data = manual.read(manual.PRESET / "example.json")
        data["prompt"] = "restricted"
        cls.source.write_text(json.dumps(data))
        manual.create(cls.source, cls.original, cls.prompt)

    def setUp(self):
        tmp = TemporaryDirectory(dir=self.root)
        self.addCleanup(tmp.cleanup)
        self.folder = shutil.copytree(self.original, Path(tmp.name) / "bundle")
        self.meta = self.folder / "field-kit__metadata.json"

    def test_private_export(self):
        prompt = self.folder / "field-kit__prompt.md"
        self.assertEqual(self.prompt.read_bytes(), prompt.read_bytes())
        self.assertEqual(prompt.stat().st_mode & 0o077, 0)
        self.assertEqual(self.original.stat().st_mode & 0o077, 0)
        output = self.folder.parent / "out"
        with self.assertRaises(ValueError):
            manual.export(self.source, self.folder, output)
        self.assertFalse(output.exists())
        manual.export(self.source, self.folder, output, allow_distribution=True)
        self.assertEqual(
            {p.name for p in output.iterdir()},
            {"field-kit.pdf"} | {f"field-kit-page-{i:02}.png" for i in range(1, 7)},
        )

    def test_bad_inventory(self):
        original = self.meta.read_text()
        for operation in (
            "duplicate",
            "reverse",
            "traversal",
            "dimensions",
            "checksum",
        ):
            with self.subTest(operation):
                data = json.loads(original)
                pages = data["pages"]
                if operation == "duplicate":
                    pages[0] = pages[1]
                elif operation == "reverse":
                    pages.reverse()
                elif operation == "traversal":
                    pages[0]["file"] = "../private.png"
                elif operation == "dimensions":
                    pages[0]["width"] = 10
                else:
                    data["prompt"]["sha256"] = "0" * 64
                self.meta.write_text(json.dumps(data))
                with self.assertRaises((ValueError, jsonschema.ValidationError)):
                    manual.validate(self.source, self.folder)

    def test_replaced_image_even_after_rehash(self):
        data = manual.read(self.meta)
        first, second = data["pages"][:2]
        path = self.folder / first["file"]
        shutil.copyfile(self.folder / second["file"], path)
        first.update(manual.artifact(path))
        self.meta.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "image mismatch"):
            manual.validate(self.source, self.folder)

    def test_missing_and_symlink(self):
        path = self.folder / "field-kit-page-04.png"
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            manual.validate(self.source, self.folder)
        path.symlink_to(self.original / path.name)
        with self.assertRaisesRegex(ValueError, "non-file"):
            manual.validate(self.source, self.folder)

    def test_duplicate_source(self):
        data = manual.read(self.source)
        data["pages"][0] = data["pages"][1]
        source = self.folder.parent / "duplicate.json"
        source.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "unique pages"):
            manual.source_data(source)


if __name__ == "__main__":
    unittest.main()
