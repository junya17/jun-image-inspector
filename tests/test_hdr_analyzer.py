import unittest

from engine.hdr_analyzer import analyze_hdr_bytes


def make_jpeg(xmp):
    payload = (
        b"http://ns.adobe.com/xap/1.0/\x00"
        + xmp
    )

    return (
        b"\xff\xd8"
        + b"\xff\xe1"
        + (len(payload) + 2).to_bytes(2, "big")
        + payload
        + b"\xff\xd9"
    )


HDR_XMP = b"""
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF
    xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description
      xmlns:apdi="http://ns.apple.com/pixeldatainfo/1.0/"
      xmlns:hdr="http://ns.adobe.com/hdr-gain-map/1.0/">
      <apdi:AuxiliaryImageType>urn:com:apple:photo:2020:aux:hdrgainmap</apdi:AuxiliaryImageType>
      <hdr:GainMapMax>2.0</hdr:GainMapMax>
      <hdr:GainMapMin>-1.0</hdr:GainMapMin>
      <hdr:Gamma>1.0</hdr:Gamma>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
"""


class TestHDRAnalyzer(unittest.TestCase):

    def test_no_xmp(self):
        result = analyze_hdr_bytes(b"\xff\xd8\xff\xd9")
        self.assertEqual(result["status"], "XMP_NOT_FOUND")

    def test_gain_map_detection(self):
        result = analyze_hdr_bytes(make_jpeg(HDR_XMP))
        self.assertTrue(result["hdr_gain_map_detected"])

    def test_gain_multiplier(self):
        result = analyze_hdr_bytes(make_jpeg(HDR_XMP))
        self.assertAlmostEqual(result["gain_multiplier_max"], 4.0)
        self.assertAlmostEqual(result["gain_multiplier_min"], 0.5)

    def test_trailing_null_padding(self):
        result = analyze_hdr_bytes(
            make_jpeg(HDR_XMP + b"\x00")
        )
        self.assertTrue(result["hdr_gain_map_detected"])

    def test_internal_null_rejected(self):
        with self.assertRaises(ValueError):
            analyze_hdr_bytes(
                make_jpeg(b"<root>\x00</root>")
            )

    def test_doctype_rejected(self):
        with self.assertRaises(ValueError):
            analyze_hdr_bytes(
                make_jpeg(b"<!DOCTYPE root><root/>")
            )


if __name__ == "__main__":
    unittest.main()
