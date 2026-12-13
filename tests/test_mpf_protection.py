import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from engine.cleaner import clean_metadata


class TestMPFProtection(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.source = Path(self.temp.name) / "test.jpg"
        self.original = b"\xff\xd8\xff\xd9"
        self.source.write_bytes(self.original)

    @patch("engine.cleaner.extract_metadata")
    @patch("engine.cleaner.inspect_mpf")
    def test_mpf_modification_blocked(
        self, inspect, extract
    ):
        inspect.return_value = {
            "mpf_detected": True
        }

        with self.assertRaisesRegex(
            ValueError, "MPF image detected"
        ):
            clean_metadata(
                str(self.source), ["location"]
            )

        extract.assert_not_called()
        self.assertEqual(
            self.source.read_bytes(), self.original
        )
        self.assertFalse(
            self.source.with_name(
                "test_cleaned.jpg"
            ).exists()
        )

    @patch("engine.cleaner.extract_metadata")
    @patch("engine.cleaner.inspect_mpf")
    def test_inspection_failure_blocked(
        self, inspect, extract
    ):
        inspect.side_effect = ValueError(
            "Invalid MPF structure"
        )

        with self.assertRaisesRegex(
            ValueError, "MPF inspection failed"
        ):
            clean_metadata(
                str(self.source), ["location"]
            )

        extract.assert_not_called()
        self.assertEqual(
            self.source.read_bytes(), self.original
        )
        self.assertFalse(
            self.source.with_name(
                "test_cleaned.jpg"
            ).exists()
        )


if __name__ == "__main__":
    unittest.main()
