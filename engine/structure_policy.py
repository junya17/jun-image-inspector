from engine.jpeg_validator import validate_jpeg
from engine.jumbf_inspector import assess_jumbf
from engine.jumbf_validator import validate_jumbf
from engine.c2pa_verification import verify_c2pa


def assess_structure(file_path: str) -> dict:

    jpeg = validate_jpeg(file_path)
    jumbf = assess_jumbf(file_path)
    c2pa = verify_c2pa(file_path)

    internal = None

    if jumbf["recognized_structure"]:
        internal = validate_jumbf(file_path)

    checks = {
        "jpeg_marker_walk": jpeg["marker_walk_passed"],
        "no_trailing_data": jpeg["trailing_bytes"] == 0,
        "single_scan": jpeg["scan_count"] == 1,
        "single_app11": jpeg["app11_count"] == 1,
        "recognized_jumbf": jumbf["recognized_structure"],
        "jumbf_boundaries": (
            internal is not None
            and internal["box_boundaries_valid"]
        ),
        "signature_valid": c2pa["signature"] == "VALID",
        "integrity_match": c2pa["integrity"] == "MATCH"
    }

    return {
        "checks": checks,
        "passed": all(checks.values()),
        "certificate_trust": c2pa["trust"],
        "box_count": internal["box_count"] if internal else 0,
        "max_depth": internal["max_depth"] if internal else 0,
        "full_structure_verified": False,
        "modification_allowed": False
    }
