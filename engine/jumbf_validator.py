from pathlib import Path
from engine.jpeg_structure import inspect_jpeg
from engine.jumbf_inspector import assess_jumbf


def validate_jumbf(file_path: str) -> dict:

    data = Path(file_path).read_bytes()

    if not assess_jumbf(file_path)["recognized_structure"]:
        raise ValueError("Unsupported JUMBF structure")

    segment = inspect_jpeg(file_path)["app11_segments"][0]

    start = segment["offset"] + 12
    end = segment["offset"] + segment["total_bytes"]

    boxes = []

    def walk(pos, limit, depth=0):

        if depth > 32:
            raise ValueError("Excessive nesting")

        while pos < limit:

            if pos + 8 > limit:
                raise ValueError("Truncated box")

            size = int.from_bytes(
                data[pos:pos+4], "big"
            )

            kind = data[pos+4:pos+8]

            if size < 8 or pos + size > limit:
                raise ValueError("Invalid box size")

            boxes.append({
                "type": kind.decode(
                    "ascii", errors="replace"
                ),
                "size": size,
                "offset": pos,
                "depth": depth
            })

            if kind == b"jumb":
                walk(pos + 8, pos + size, depth + 1)

            pos += size

    walk(start, end)

    return {
        "box_count": len(boxes),
        "max_depth": max(b["depth"] for b in boxes),
        "box_boundaries_valid": True,
        "boxes": boxes
    }
