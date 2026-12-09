def analyze_ai(metadata: dict) -> dict:

    report = {
        "ai_generation": "UNKNOWN",
        "ai_editing": "UNKNOWN",
        "c2pa_present": False,
        "signature_status": "NOT_VERIFIED",
        "source_types": [],
        "software": [],
        "actions": [],
        "evidence": []
    }

    for key, value in metadata.items():

        name = key.lower()
        group = name.split(":")[0]

        if group in ("system", "exiftool"):
            continue

        values = value if isinstance(value, list) else [value]

        if "c2pa" in name or group == "jumbf":
            if "c2pa" in name or "c2pa" in str(value).lower():
                report["c2pa_present"] = True

        if "digitalsourcetype" in name:

            for item in values:

                source = str(item).rstrip("/").split("/")[-1]
                source_lower = source.lower()

                if source not in report["source_types"]:
                    report["source_types"].append(source)

                if source_lower == "compositewithtrainedalgorithmicmedia":

                    report["ai_editing"] = "DETECTED"

                    report["evidence"].append({
                        "tag": key,
                        "value": item,
                        "type": "AI_EDITING"
                    })

                elif source_lower == "trainedalgorithmicmedia":

                    report["ai_generation"] = "DETECTED"

                    report["evidence"].append({
                        "tag": key,
                        "value": item,
                        "type": "AI_GENERATION"
                    })

        if any(word in name for word in (
            "software", "creatortool", "claimgenerator"
        )):
            report["software"].append({
                "tag": key,
                "value": value
            })

        if name.endswith(":actionsaction"):
            report["actions"].extend(values)

    return report
