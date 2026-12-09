from engine.secure_subprocess import resolve_optional_tool
import json
import subprocess
import shutil


def verify_c2pa(file_path: str) -> dict:

    report = {
        "status": "UNKNOWN",
        "signature": "UNKNOWN",
        "integrity": "UNKNOWN",
        "trust": "UNKNOWN",
        "signer": None,
        "issuer": None,
        "algorithm": None,
        "software": [],
        "actions": [],
        "validation_codes": [],
        "error": None
    }

    tool = resolve_optional_tool("c2patool")

    if not tool:
        report["status"] = "TOOL_UNAVAILABLE"
        return report

    try:
        result = subprocess.run(
            [tool, file_path],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            if "no claim found" in result.stderr.lower():
                report["status"] = "NO_CLAIM"
            else:
                report["status"] = "VERIFICATION_ERROR"
                report["error"] = result.stderr.strip()[:500]
            return report

        data = json.loads(result.stdout)

        active = data.get("active_manifest")

        manifest = data.get(
            "manifests", {}
        ).get(active)

        if not manifest:
            report["status"] = "NO_ACTIVE_MANIFEST"
            return report

        report["status"] = data.get(
            "validation_state", "UNKNOWN"
        ).upper()

        validation = data.get(
            "validation_results", {}
        ).get("activeManifest", {})

        success = {
            item["code"]
            for item in validation.get("success", [])
        }

        failure = {
            item["code"]
            for item in validation.get("failure", [])
        }

        report["validation_codes"] = sorted(
            success | failure
        )

        if "claimSignature.mismatch" in failure:
            report["signature"] = "INVALID"

        elif "claimSignature.validated" in success:
            report["signature"] = "VALID"

        if any(
            code.endswith(".mismatch")
            for code in failure
            if code.startswith("assertion.")
        ):
            report["integrity"] = "MISMATCH"

        elif (
            "assertion.dataHash.match" in success
            and not failure.intersection({
                "assertion.hashedURI.mismatch",
                "assertion.dataHash.mismatch"
            })
        ):
            report["integrity"] = "MATCH"

        if "signingCredential.untrusted" in failure:
            report["trust"] = "UNTRUSTED"

        elif report["status"] == "TRUSTED" and not failure:
            report["trust"] = "TRUSTED"

        signature = manifest.get("signature_info", {})

        report["signer"] = signature.get("common_name")
        report["issuer"] = signature.get("issuer")
        report["algorithm"] = signature.get("alg")

        report["software"] = manifest.get(
            "claim_generator_info", []
        )

        for assertion in manifest.get("assertions", []):

            if assertion.get("label", "").startswith(
                "c2pa.actions"
            ):
                report["actions"].extend(
                    assertion.get("data", {}).get(
                        "actions", []
                    )
                )

        return report

    except subprocess.TimeoutExpired:
        report["status"] = "TIMEOUT"

    except (ValueError, OSError, TypeError, KeyError):
        report["status"] = "VERIFICATION_ERROR"
        report["error"] = "Unable to parse verification result"

    return report
