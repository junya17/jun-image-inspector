from pathlib import Path


def compare_binary(
    original_path: str,
    processed_path: str
) -> dict:

    a = Path(original_path).read_bytes()
    b = Path(processed_path).read_bytes()

    limit = min(len(a), len(b))

    prefix = 0

    while prefix < limit:
        if a[prefix] != b[prefix]:
            break
        prefix += 1

    suffix = 0

    while suffix < limit - prefix:
        if a[-1-suffix] != b[-1-suffix]:
            break
        suffix += 1

    removed = len(a) - prefix - suffix
    added = len(b) - prefix - suffix

    return {
        "original_bytes": len(a),
        "processed_bytes": len(b),
        "common_prefix": prefix,
        "common_suffix": suffix,
        "removed_bytes": removed,
        "added_bytes": added,
        "file_identical": a == b,
        "single_deletion": removed > 0 and added == 0,
        "other_bytes_identical": (
            added == 0
            and prefix + suffix == len(b)
        )
    }
