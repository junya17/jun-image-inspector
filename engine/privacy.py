
def analyze_privacy(metadata: dict) -> dict:

    report = {
        "location": [],
        "identity": [],
        "timestamps": [],
        "identifiers": [],
        "provenance": [],
        "thumbnails": []
    }

    for key, value in metadata.items():

        group, _, tag = key.partition(":")
        name = tag.lower()

        # ローカル環境の情報を除外
        if group in ("System", "ExifTool") or key == "SourceFile":
            continue

        item = {
            "tag": key,
            "value": value
        }

        if "gps" in name or group == "GPS":
            report["location"].append(item)

        elif name in (
            "artist", "creator", "ownername",
            "cameraownername", "copyright"
        ):
            report["identity"].append(item)

        elif any(word in name for word in (
            "serialnumber", "documentid", "instanceid"
        )):
            report["identifiers"].append(item)

        elif group in ("JUMBF", "CBOR") or "c2pa" in name:
            report["provenance"].append(item)

        elif "thumbnail" in name:
            report["thumbnails"].append(item)

        elif any(word in name for word in (
            "date", "timeoriginal"
        )):
            if not group.startswith("ICC"):
                report["timestamps"].append(item)

    return report

