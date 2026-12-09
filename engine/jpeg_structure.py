from pathlib import Path


def inspect_jpeg(file_path: str) -> dict:

    data = Path(file_path).read_bytes()

    if not data.startswith(b"\xff\xd8"):
        raise ValueError("Invalid JPEG")

    segments = []
    pos = 2

    while pos < len(data):

        start = pos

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

        if marker == 0x01 or 0xd0 <= marker <= 0xd7:
            continue

        if pos + 2 > len(data):
            raise ValueError("Truncated segment")

        length = int.from_bytes(
            data[pos:pos + 2], "big"
        )

        end = pos + length

        if length < 2 or end > len(data):
            raise ValueError("Invalid segment length")

        payload = data[pos + 2:end]

        segments.append({
            "marker": f"FF{marker:02X}",
            "offset": start,
            "total_bytes": end - start,
            "payload_bytes": len(payload),
            "app11": marker == 0xeb,
            "jumbf_candidate": (
                marker == 0xeb
                and payload.startswith(b"JP")
            )
        })

        pos = end

    return {
        "file_bytes": len(data),
        "segments": segments,
        "app11_segments": [
            s for s in segments if s["app11"]
        ]
    }
