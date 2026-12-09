from pathlib import Path
from engine.jpeg_structure import inspect_jpeg
from engine.structure_policy import assess_structure


def verify_provenance_difference(
    original_path: str,
    processed_path: str
) -> dict:

    original = Path(original_path).read_bytes()
    processed = Path(processed_path).read_bytes()

    policy = assess_structure(original_path)

    if not policy["passed"]:
        raise ValueError("Unsupported original structure")

    segments = inspect_jpeg(original_path)["app11_segments"]

    if len(segments) != 1:
        raise ValueError("Unsupported APP11 count")

    segment = segments[0]

    start = segment["offset"]
    end = start + segment["total_bytes"]

    prefix_identical = (
        original[:start] == processed[:start]
    )

    suffix_identical = (
        original[end:] == processed[start:]
    )

    size_difference = len(original) - len(processed)

    checks = {
        "prefix_identical": prefix_identical,
        "suffix_identical": suffix_identical,
        "size_difference_matches": (
            size_difference == segment["total_bytes"]
        )
    }

    return {
        "checks": checks,
        "original_bytes": len(original),
        "processed_bytes": len(processed),
        "difference_bytes": size_difference,
        "other_bytes_identical": all(checks.values())
    }
