import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from engine.jpeg_validator import validate_jpeg


class TestJPEGValidator(unittest.TestCase):

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(self.directory.name) / "test.jpg"

        Image.new("RGB", (64, 64), "blue").save(
            self.path, "JPEG"
        )

        self.original = self.path.read_bytes()

    def test_valid_jpeg(self):
        result = validate_jpeg(str(self.path))
        self.assertTrue(result["marker_walk_passed"])
        self.assertTrue(result["eoi_found"])
        self.assertEqual(result["trailing_bytes"], 0)

    def test_missing_eoi(self):
        self.path.write_bytes(self.original[:-2])

        with self.assertRaises(ValueError):
            validate_jpeg(str(self.path))

    def test_invalid_soi(self):
        self.path.write_bytes(
            b"\x00\x00" + self.original[2:]
        )

        with self.assertRaises(ValueError):
            validate_jpeg(str(self.path))

    def test_trailing_data(self):
        self.path.write_bytes(self.original + b"TEST")

        result = validate_jpeg(str(self.path))
        self.assertEqual(result["trailing_bytes"], 4)

    def test_truncated_jpeg(self):
        self.path.write_bytes(self.original[:10])

        with self.assertRaises(ValueError):
            validate_jpeg(str(self.path))


if __name__ == "__main__":
    unittest.main()
