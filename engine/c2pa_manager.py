from engine.secure_subprocess import resolve_tool
from pathlib import Path

from engine.c2pa_verification import verify_c2pa
from engine.verification import verify_images
from engine.binary_verification import compare_binary


def compare_provenance(
    original_path: str,
    processed_path: str
) -> dict:

    original = Path(original_path).resolve()
    processed = Path(processed_path).resolve()

    if not original.is_file():
        raise FileNotFoundError("Original not found")

    if not processed.is_file():
        raise FileNotFoundError("Processed not found")

    before = verify_c2pa(str(original))
    after = verify_c2pa(str(processed))

    verification = verify_images(
        str(original),
        str(processed)
    )

    checks = [
        "pixels_identical",
        "dimensions_identical",
        "icc_profile_identical",
        "orientation_identical"
    ]

    return {
        "provenance": {
            "before": before["status"],
            "after": after["status"],
            "signature_before": before["signature"],
            "signature_after": after["signature"]
        },
        "size": {
            "original_bytes": original.stat().st_size,
            "processed_bytes": processed.stat().st_size,
            "difference_bytes": (
                original.stat().st_size -
                processed.stat().st_size
            )
        },
        "verification": verification,
        "binary_verification": compare_binary(
            str(original),
            str(processed)
        ),
        "image_integrity_passed": all(
            verification[key] for key in checks
        )
    }


def remove_provenance(
    file_path: str,
    confirmed: bool = False
) -> dict:

    import shutil
    import subprocess

    from engine.verification import file_hash
    from engine.metadata import extract_metadata

    if confirmed is not True:
        raise ValueError("Explicit confirmation required")

    source = Path(file_path).resolve()

    if not source.is_file():
        raise FileNotFoundError("Image not found")

    if source.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError("JPEG only")

    before = verify_c2pa(str(source))

    if before["status"] not in ("VALID", "TRUSTED"):
        raise ValueError("Unsupported C2PA status")

    original_hash = file_hash(str(source))

    output = source.with_name(
        source.stem + "_provenance_removed" + source.suffix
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
                "-JUMBF:all=",
                str(output)
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30
        )

        report = compare_provenance(
            str(source),
            str(output)
        )

        report["original_unchanged"] = (
            file_hash(str(source)) == original_hash
        )

        metadata = extract_metadata(str(output))

        report["provenance_removed"] = (
            report["provenance"]["after"] == "NO_CLAIM"
            and not any(
                key.startswith(("JUMBF:", "CBOR:"))
                or "c2pa" in key.lower()
                for key in metadata
            )
        )

        if not all([
            report["image_integrity_passed"],
            report["original_unchanged"],
            report["provenance_removed"]
        ]):
            raise ValueError("Verification failed")

        report["output"] = str(output)

        report["warning"] = (
            "Embedded JUMBF provenance removed. "
            "This does not establish that AI was not used."
        )

        return report

    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise


def compare_provenance_with_strict(
    original_path: str,
    processed_path: str
) -> dict:

    from engine.strict_verification import (
        verify_provenance_difference
    )

    report = compare_provenance(
        original_path,
        processed_path
    )

    try:
        report["strict_verification"] = (
            verify_provenance_difference(
                original_path,
                processed_path
            )
        )

    except ValueError:
        report["strict_verification"] = {
            "status": "UNSUPPORTED",
            "other_bytes_identical": None
        }

    return report
