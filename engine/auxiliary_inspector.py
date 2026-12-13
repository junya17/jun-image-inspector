from pathlib import Path
from hashlib import sha256

from engine.mpf_parser import inspect_mpf


def extract_auxiliary(file_path: str, index: int = 2):
    source = Path(file_path)
    result = inspect_mpf(str(source))

    if not result["mpf_detected"]:
        raise ValueError("MPF not detected")

    if not 2 <= index <= result["image_count"]:
        raise ValueError("Invalid auxiliary index")

    entry = result["images"][index - 1]

    with source.open("rb") as f:
        f.seek(entry["offset"])
        data = f.read(entry["size"])

    if len(data) != entry["size"]:
        raise ValueError("Incomplete auxiliary image")

    if not data.startswith(b"\xff\xd8"):
        raise ValueError("Invalid JPEG SOI")

    if not data.endswith(b"\xff\xd9"):
        raise ValueError("Invalid JPEG EOI")

    output = source.with_name(
        f"{source.stem}_aux_{index}.jpg"
    )

    with output.open("xb") as f:
        f.write(data)

    return {
        "index": index,
        "offset": entry["offset"],
        "size": len(data),
        "sha256": sha256(data).hexdigest(),
        "output": str(output)
    }
