from pathlib import Path


def validate_jpeg(file_path: str) -> dict:

    data = Path(file_path).read_bytes()

    if not data.startswith(b"\xff\xd8"):
        raise ValueError("Invalid SOI")

    pos = 2
    scans = 0
    app11_count = 0
    restart_count = 0
    in_scan = False

    while pos < len(data):

        if in_scan:
            pos = data.find(b"\xff", pos)

            if pos == -1:
                raise ValueError("Missing EOI")

        elif data[pos] != 0xff:
            raise ValueError("Invalid marker")

        while pos < len(data) and data[pos] == 0xff:
            pos += 1

        if pos >= len(data):
            raise ValueError("Truncated marker")

        marker = data[pos]
        pos += 1

        if in_scan and marker == 0x00:
            continue

        if in_scan and 0xd0 <= marker <= 0xd7:
            restart_count += 1
            continue

        in_scan = False

        if marker == 0xd9:

            if scans == 0:
                raise ValueError("Missing SOS")

            return {
                "soi_valid": True,
                "eoi_found": True,
                "scan_count": scans,
                "app11_count": app11_count,
                "restart_count": restart_count,
                "trailing_bytes": len(data) - pos,
                "marker_walk_passed": True
            }

        if marker == 0x01:
            continue

        if marker in (0x00, 0xd8) or 0xd0 <= marker <= 0xd7:
            raise ValueError("Unexpected marker")

        if pos + 2 > len(data):
            raise ValueError("Truncated length")

        length = int.from_bytes(
            data[pos:pos + 2], "big"
        )

        if length < 2 or pos + length > len(data):
            raise ValueError("Invalid segment length")

        if marker == 0xeb:
            app11_count += 1

        if marker == 0xda:
            scans += 1
            in_scan = True

        pos += length

    raise ValueError("Missing EOI")
