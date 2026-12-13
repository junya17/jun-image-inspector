"""Read-only JPEG MPF (Multi-Picture Format) structure inspection.

This parser does not decode or modify images. It validates MP Index TIFF
bounds and relative image ranges before exposing structure information.
"""

from pathlib import Path


class MPFError(ValueError):
    """Malformed or unsupported MPF index."""


def _u16(buf: bytes, pos: int, order: str) -> int:
    if pos < 0 or pos + 2 > len(buf):
        raise MPFError("Truncated MPF field")
    return int.from_bytes(buf[pos:pos + 2], order)


def _u32(buf: bytes, pos: int, order: str) -> int:
    if pos < 0 or pos + 4 > len(buf):
        raise MPFError("Truncated MPF field")
    return int.from_bytes(buf[pos:pos + 4], order)


def _segments_before_sos(data: bytes):
    if not data.startswith(b"\xff\xd8"):
        raise MPFError("Invalid JPEG SOI")
    pos = 2
    while pos < len(data):
        if data[pos] != 0xFF:
            raise MPFError("Invalid JPEG marker")
        marker_at = pos
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            raise MPFError("Truncated JPEG marker")
        marker = data[pos]
        pos += 1
        if marker in (0xDA, 0xD9):
            return
        if marker == 0x01:
            continue
        if marker == 0x00 or marker == 0xD8 or 0xD0 <= marker <= 0xD7:
            raise MPFError("Unexpected JPEG marker")
        if pos + 2 > len(data):
            raise MPFError("Truncated JPEG segment length")
        length = int.from_bytes(data[pos:pos + 2], "big")
        if length < 2 or pos + length > len(data):
            raise MPFError("Invalid JPEG segment length")
        start, end = pos + 2, pos + length
        yield marker, start, end, marker_at
        pos = end
    raise MPFError("Missing JPEG SOS or EOI")


def _parse_mpf(data: bytes, payload_start: int, payload_end: int) -> dict:
    if data[payload_start:payload_start + 4] != b"MPF\x00":
        raise MPFError("Invalid MPF identifier")
    tiff_at = payload_start + 4
    tiff = data[tiff_at:payload_end]
    if len(tiff) < 8:
        raise MPFError("Truncated MPF TIFF header")
    if tiff[:2] == b"II":
        order = "little"
    elif tiff[:2] == b"MM":
        order = "big"
    else:
        raise MPFError("Invalid MPF byte order")
    if _u16(tiff, 2, order) != 42:
        raise MPFError("Invalid MPF TIFF magic")
    ifd = _u32(tiff, 4, order)
    count = _u16(tiff, ifd, order)
    if count > (len(tiff) - ifd - 2) // 12:
        raise MPFError("Truncated MPF IFD")
    entries = {}
    for i in range(count):
        entry = ifd + 2 + i * 12
        tag = _u16(tiff, entry, order)
        typ = _u16(tiff, entry + 2, order)
        num = _u32(tiff, entry + 4, order)
        value = _u32(tiff, entry + 8, order)
        if tag in entries:
            raise MPFError("Duplicate MPF tag")
        entries[tag] = (typ, num, value)
    if 0xB001 not in entries or 0xB002 not in entries:
        raise MPFError("Missing MPF Index tags")
    typ, num, number = entries[0xB001]
    if typ != 4 or num != 1 or not 1 <= number <= 256:
        raise MPFError("Invalid MPF image count")
    typ, num, mp_entry_offset = entries[0xB002]
    if typ != 7 or num != 16 * number:
        raise MPFError("Invalid MP Entry tag")
    if mp_entry_offset > len(tiff) or len(tiff) - mp_entry_offset < num:
        raise MPFError("MP Entry array out of bounds")
    images = []
    for i in range(number):
        at = mp_entry_offset + 16 * i
        attributes = _u32(tiff, at, order)
        size = _u32(tiff, at + 4, order)
        offset = _u32(tiff, at + 8, order)
        dependent_1 = _u16(tiff, at + 12, order)
        dependent_2 = _u16(tiff, at + 14, order)
        absolute_offset = 0 if i == 0 and offset == 0 else tiff_at + offset
        if size < 4 or absolute_offset > len(data) or size > len(data) - absolute_offset:
            raise MPFError("MP Image range outside file")
        if data[absolute_offset:absolute_offset + 2] != b"\xff\xd8":
            raise MPFError("MP Image does not begin with JPEG SOI")
        images.append({
            "index": i + 1,
            "attributes": f"0x{attributes:08X}",
            "size": size,
            "offset": absolute_offset,
            "end": absolute_offset + size,
            "dependent_image_1": dependent_1,
            "dependent_image_2": dependent_2,
        })
    by_offset = sorted(images, key=lambda im: im["offset"])
    if any(a["end"] > b["offset"] for a, b in zip(by_offset, by_offset[1:])):
        raise MPFError("Overlapping MP Image ranges")
    return {"mpf_detected": True, "image_count": number, "byte_order": order,
            "mpf_tiff_offset": tiff_at, "images": images}


def inspect_mpf(file_path: str) -> dict:
    """Inspect MPF image offsets/sizes without modifying the source file."""
    data = Path(file_path).read_bytes()
    segments = [(a, b) for marker, a, b, _ in _segments_before_sos(data)
                if marker == 0xE2 and data[a:a + 4] == b"MPF\x00"]
    if not segments:
        return {"mpf_detected": False, "image_count": 0, "images": []}
    if len(segments) != 1:
        raise MPFError("Multiple MPF APP2 segments")
    return _parse_mpf(data, *segments[0])
