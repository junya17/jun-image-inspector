from pathlib import Path
import xml.etree.ElementTree as ET
import math

XMP_SIGNATURE = b"http://ns.adobe.com/xap/1.0/\x00"

NS = {
    "apdi": "http://ns.apple.com/pixeldatainfo/1.0/",
    "hdr": "http://ns.adobe.com/hdr-gain-map/1.0/",
    "apple": "http://ns.apple.com/HDRGainMap/1.0/"
}


def extract_xmp(data):
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("Invalid JPEG SOI")

    pos = 2

    while pos < len(data):
        if data[pos] != 0xff:
            raise ValueError("Invalid JPEG marker")

        while pos < len(data) and data[pos] == 0xff:
            pos += 1

        if pos >= len(data):
            raise ValueError("Truncated marker")

        marker = data[pos]
        pos += 1

        if marker in (0xda, 0xd9):
            break

        if marker == 0x01:
            continue

        if marker in (0x00, 0xd8) or 0xd0 <= marker <= 0xd7:
            raise ValueError("Unexpected marker")

        if pos + 2 > len(data):
            raise ValueError("Truncated segment")

        length = int.from_bytes(
            data[pos:pos + 2], "big"
        )

        end = pos + length

        if length < 2 or end > len(data):
            raise ValueError("Invalid segment length")

        payload = data[pos + 2:end]

        if marker == 0xe1 and payload.startswith(XMP_SIGNATURE):
            return payload[len(XMP_SIGNATURE):]

        pos = end

    return None


def analyze_hdr_bytes(data: bytes) -> dict:
    xmp = extract_xmp(data)

    if xmp is None:
        return {"status": "XMP_NOT_FOUND"}

    # Remove trailing XMP NULL padding only.
    xmp = xmp.rstrip(b"\x00")

    if b"\x00" in xmp:
        raise ValueError("Unsupported XML encoding")

    if b"<!DOCTYPE" in xmp.upper() or b"<!ENTITY" in xmp.upper():
        raise ValueError("Unsafe XML declaration")

    root = ET.fromstring(xmp.decode("utf-8"))

    def get_value(namespace, name):
        tag = f"{{{NS[namespace]}}}{name}"
        values = []

        for node in root.iter():
            if node.tag == tag and node.text:
                values.append(node.text.strip())

            if tag in node.attrib:
                values.append(node.attrib[tag].strip())

        if len(set(values)) > 1:
            raise ValueError(f"Conflicting values: {name}")

        return values[0] if values else None

    def get_number(namespace, name):
        value = get_value(namespace, name)

        if value is None:
            return None

        number = float(value)

        if not math.isfinite(number):
            raise ValueError(f"Invalid number: {name}")

        return number

    auxiliary_type = get_value(
        "apdi", "AuxiliaryImageType"
    )

    detected = (
        auxiliary_type ==
        "urn:com:apple:photo:2020:aux:hdrgainmap"
    )

    result = {
        "status": (
            "HDR_GAIN_MAP_DECLARED"
            if detected else "NOT_IDENTIFIED"
        ),
        "auxiliary_type": auxiliary_type,
        "hdr_gain_map_detected": detected
    }

    fields = {
        "gain_map_max": "GainMapMax",
        "gain_map_min": "GainMapMin",
        "gamma": "Gamma",
        "offset_hdr": "OffsetHDR",
        "offset_sdr": "OffsetSDR",
        "base_headroom": "BaseHeadroom",
        "alternate_headroom": "AlternateHeadroom"
    }

    for key, name in fields.items():
        result[key] = get_number("hdr", name)

    result["base_rendition_is_hdr"] = get_value(
        "hdr", "BaseRenditionIsHDR"
    )

    result["apple_hdr_headroom"] = get_number(
        "apple", "HDRGainMapHeadroom"
    )

    for key in ("max", "min"):
        value = result[f"gain_map_{key}"]

        if value is not None:
            if not -32 <= value <= 32:
                raise ValueError("Unsupported gain range")

            result[f"gain_multiplier_{key}"] = 2 ** value

    return result


def analyze_hdr(file_path: str) -> dict:
    from engine.mpf_parser import inspect_mpf

    data = Path(file_path).read_bytes()
    mpf = inspect_mpf(file_path)

    if not mpf["mpf_detected"]:
        return analyze_hdr_bytes(data)

    reports = []

    for entry in mpf["images"]:
        image = data[entry["offset"]:entry["end"]]

        report = analyze_hdr_bytes(image)

        reports.append({
            "image_index": entry["index"],
            **report
        })

    detected = [
        report for report in reports
        if report.get("hdr_gain_map_detected", False)
    ]

    return {
        "status": (
            "HDR_GAIN_MAP_DECLARED"
            if detected else "NOT_IDENTIFIED"
        ),
        "hdr_gain_map_detected": bool(detected),
        "gain_map_image_indices": [
            report["image_index"]
            for report in detected
        ],
        "images": reports
    }
