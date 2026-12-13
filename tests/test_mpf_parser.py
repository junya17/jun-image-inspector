"""Synthetic MPF tests; no private photos are needed."""
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from engine.mpf_parser import MPFError, inspect_mpf


def make_jpeg(color):
    from io import BytesIO
    buf = BytesIO()
    Image.new("RGB", (16, 16), color).save(buf, format="JPEG")
    return buf.getvalue()


def make_mpf(primary: bytes, auxiliary: bytes):
    # Insert an APP2 MPF header just after SOI. TIFF starts at 10 bytes.
    tiff_at = 10
    ifd_at = 8
    entries_at = ifd_at + 2
    mp_entries_at = entries_at + 2 * 12 + 4
    mpf_payload = b"MPF\x00"
    tiff = bytearray(b"II" + struct.pack("<HIH", 42, ifd_at, 2))
    tiff += struct.pack("<HHII", 0xB001, 4, 1, 2)
    tiff += struct.pack("<HHII", 0xB002, 7, 32, mp_entries_at)
    tiff += struct.pack("<I", 0)
    assert len(tiff) == mp_entries_at
    app_len = 2 + len(mpf_payload) + len(tiff) + 32
    marker_segment_bytes = 2 + app_len
    primary_size = len(primary) + marker_segment_bytes
    offset_2 = primary_size - tiff_at
    tiff += struct.pack("<IIIHH", 0, primary_size, 0, 0, 0)
    tiff += struct.pack("<IIIHH", 0, len(auxiliary), offset_2, 0, 0)
    seg = b"\xff\xe2" + struct.pack(">H", app_len) + mpf_payload + tiff
    return primary[:2] + seg + primary[2:] + auxiliary


class TestMPFParser(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.jpg"

    def test_no_mpf(self):
        self.path.write_bytes(make_jpeg("blue"))
        result = inspect_mpf(str(self.path))
        self.assertFalse(result["mpf_detected"])

    def test_two_image_mpf(self):
        p, a = make_jpeg("red"), make_jpeg("green")
        self.path.write_bytes(make_mpf(p, a))
        result = inspect_mpf(str(self.path))
        self.assertEqual(result["image_count"], 2)
        self.assertEqual(result["images"][0]["size"], len(p) + 2 + 2 + 4 + 8 + 2 + 24 + 4 + 32)
        self.assertEqual(result["images"][1]["size"], len(a))
        self.assertEqual(result["images"][1]["offset"], result["images"][0]["end"])

    def test_bad_mp_entry_offset(self):
        p, a = make_jpeg("red"), make_jpeg("green")
        doc = bytearray(make_mpf(p, a))
        # MP Entry array offset field at TIFF+34
        struct.pack_into("<I", doc, 10 + 8 + 2 + 12 + 8, 999999)
        self.path.write_bytes(doc)
        with self.assertRaises(MPFError):
            inspect_mpf(str(self.path))

    def test_unchanged(self):
        doc = make_mpf(make_jpeg("red"), make_jpeg("green"))
        self.path.write_bytes(doc)
        inspect_mpf(str(self.path))
        self.assertEqual(self.path.read_bytes(), doc)


if __name__ == "__main__":
    unittest.main()
