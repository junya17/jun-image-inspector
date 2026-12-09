from pathlib import Path
from engine.jpeg_structure import inspect_jpeg

C2PA_UUID = bytes.fromhex(
    "6332706100110010800000aa00389b71"
)


def inspect_jumbf(file_path: str) -> dict:

    data = Path(file_path).read_bytes()
    structure = inspect_jpeg(file_path)

    results = []

    for segment in structure["app11_segments"]:

        start = segment["offset"]
        end = start + segment["total_bytes"]

        raw = data[start:end]

        result = {
            "offset": start,
            "total_bytes": len(raw),
            "type": "UNKNOWN"
        }

        if len(raw) >= 44 and raw[4:6] == b"JP":

            result["instance"] = int.from_bytes(
                raw[6:8], "big"
            )

            result["sequence"] = int.from_bytes(
                raw[8:12], "big"
            )

            box_size = int.from_bytes(
                raw[12:16], "big"
            )

            description_size = int.from_bytes(
                raw[20:24], "big"
            )

            result["box_size"] = box_size

            result["content_uuid"] = raw[28:44].hex()

            if (
                result["sequence"] == 1
                and box_size == len(raw) - 12
                and raw[16:20] == b"jumb"
                and raw[24:28] == b"jumd"
                and 24 <= description_size <= box_size - 8
                and raw[28:44] == C2PA_UUID
            ):
                result["type"] = "C2PA_MANIFEST_STORE"

        results.append(result)

    return {
        "app11_count": len(results),
        "segments": results,
        "c2pa_store_detected": any(
            item["type"] == "C2PA_MANIFEST_STORE"
            for item in results
        ),
        "inspection_scope": "BEFORE_FIRST_SOS"
    }


def assess_jumbf(file_path: str) -> dict:

    report = inspect_jumbf(file_path)

    segments = report["segments"]

    recognized = (
        len(segments) == 1
        and segments[0]["type"] == "C2PA_MANIFEST_STORE"
    )

    return {
        "recognized_structure": recognized,
        "app11_count": len(segments),
        "unknown_segments": sum(
            item["type"] == "UNKNOWN"
            for item in segments
        ),
        "inspection_scope": report["inspection_scope"],
        "full_structure_verified": False,
        "status": (
            "RECOGNIZED"
            if recognized else "UNSUPPORTED"
        )
    }
