from engine.jpeg_validator import validate_jpeg
from engine.mpf_parser import inspect_mpf
from engine.c2pa_verification import verify_c2pa
from engine.secure_subprocess import resolve_tool

import shutil
import subprocess
from pathlib import Path

from engine.metadata import extract_metadata
from engine.privacy import analyze_privacy
from engine.verification import file_hash, verify_images
from engine.policy import build_removal_args


def clean_metadata(
    file_path: str,
    categories: list[str]
) -> dict:

    source = Path(file_path).resolve()

    if not source.is_file():
        raise FileNotFoundError("Image not found")

    if source.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError("JPEG only")

    # Fail-closed MPF protection
    try:
        mpf = inspect_mpf(str(source))
    except Exception as error:
        raise ValueError(
            "MPF inspection failed. Modification blocked."
        ) from error

    if mpf["mpf_detected"]:
        raise ValueError(
            "MPF image detected. Modification blocked."
        )

    removal_args = build_removal_args(categories)

    original_hash = file_hash(str(source))

    before = extract_metadata(str(source))

    # Fail-closed provenance protection
    jpeg = validate_jpeg(str(source))

    if (
        not jpeg["marker_walk_passed"]
        or jpeg["trailing_bytes"] != 0
        or jpeg["app11_count"] != 0
    ):
        raise ValueError(
            "Unsupported JPEG structure. Modification blocked."
        )

    provenance = verify_c2pa(str(source))

    if provenance["status"] != "NO_CLAIM":
        raise ValueError(
            "Provenance detected or uncertain. Modification blocked."
        )

    # C2PA保護
    if any(
        key.startswith(("JUMBF:", "CBOR:"))
        or "c2pa" in key.lower()
        for key in before
    ):
        raise ValueError(
            "C2PA detected. Modification blocked."
        )

    output = source.with_name(
        source.stem + "_cleaned" + source.suffix
    )

    created = False

    try:

        with source.open("rb") as src:
            with output.open("xb") as dst:
                created = True
                shutil.copyfileobj(src, dst)

        subprocess.run(
            [
                resolve_tool("exiftool"),
                "-overwrite_original",
                *removal_args,
                str(output)
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30
        )

        after = extract_metadata(str(output))

        privacy_after = analyze_privacy(after)

        verification = verify_images(
            str(source),
            str(output)
        )

        verification["original_unchanged"] = (
            original_hash == file_hash(str(source))
        )

        removal_checks = {
            category: not privacy_after[category]
            for category in categories
        }

        required_checks = [
            "pixels_identical",
            "dimensions_identical",
            "icc_profile_identical",
            "orientation_identical",
            "original_unchanged"
        ]

        integrity_passed = all(
            verification[key]
            for key in required_checks
        )

        removal_passed = all(
            removal_checks.values()
        )

        if not integrity_passed:
            raise ValueError(
                "Integrity verification failed"
            )

        if not removal_passed:
            raise ValueError(
                "Metadata removal incomplete"
            )

        return {
            "original": str(source),
            "output": str(output),
            "categories": categories,
            "before": before,
            "after": after,
            "verification": verification,
            "removal_checks": removal_checks
        }

    except Exception:

        if created:
            output.unlink(missing_ok=True)

        raise


# 既存APIとの互換性を維持
def clean_location(file_path: str) -> dict:

    result = clean_metadata(
        file_path,
        ["location"]
    )

    result["verification"]["location_removed"] = (
        result["removal_checks"]["location"]
    )

    return result

