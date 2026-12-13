from engine.c2pa_manager import compare_provenance_with_strict

import tempfile
from fastapi.responses import Response
from engine.cleaner import clean_location
from fastapi.responses import FileResponse
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException

from engine.metadata import extract_metadata
from engine.privacy import analyze_privacy
from engine.ai_analysis import analyze_ai
from engine.c2pa_verification import verify_c2pa


app = FastAPI(title="JUN Image Inspector")

MAX_SIZE = 30 * 1024 * 1024


@app.get("/")
def home():
    return FileResponse(
        Path(__file__).parent / "static" / "index.html"
    )

@app.post("/analyze")
def analyze(file: UploadFile = File(...)):

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File too large")

    if not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(400, "JPEG only")

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "image.jpg"
        path.write_bytes(content)

        try:
            metadata = extract_metadata(str(path))

            report = analyze_privacy(metadata)
            ai_report = analyze_ai(metadata)
            c2pa_report = verify_c2pa(str(path))

            public_metadata = {
                key: value
                for key, value in metadata.items()
                if key != "SourceFile"
                and not key.startswith("System:")
            }

            return {
                "metadata": public_metadata,
                "privacy": report,
                "ai_analysis": ai_report,
                "c2pa_verification": c2pa_report,
                "summary": {
                    key: len(value)
                    for key, value in report.items()
                }
            }

        except Exception:
            raise HTTPException(422, "Analysis failed")



@app.post("/clean")
def clean(file: UploadFile = File(...)):

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File too large")

    if not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(400, "JPEG only")

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "image.jpg"
        path.write_bytes(content)

        try:
            result = clean_location(str(path))

            verification = result["verification"]

            cleaned = Path(result["output"])

            return Response(
                content=cleaned.read_bytes(),
                media_type="image/jpeg",
                headers={
                    "Content-Disposition":
                        'attachment; filename="cleaned.jpg"',
                    "X-Pixels-Identical":
                        str(verification["pixels_identical"]).lower(),
                    "X-Location-Removed":
                        str(verification["location_removed"]).lower(),
                    "X-Original-Unchanged":
                        str(verification["original_unchanged"]).lower()
                }
            )

        except ValueError as error:
            raise HTTPException(422, str(error))

        except Exception:
            raise HTTPException(500, "Cleaning failed")



from fastapi import Form
from engine.cleaner import clean_metadata


@app.post("/clean/selective")
def clean_selective(
    file: UploadFile = File(...),
    categories: list[str] = Form(...)
):

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File too large")

    if not content.startswith(bytes.fromhex("FFD8FF")):
        raise HTTPException(400, "JPEG only")

    categories = list(dict.fromkeys(categories))

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "image.jpg"
        path.write_bytes(content)

        try:

            result = clean_metadata(
                str(path),
                categories
            )

            verification = result["verification"]

            cleaned = Path(result["output"])

            return Response(
                content=cleaned.read_bytes(),
                media_type="image/jpeg",
                headers={
                    "Content-Disposition":
                        'attachment; filename="cleaned.jpg"',

                    "X-Pixels-Identical":
                        str(verification["pixels_identical"]).lower(),

                    "X-Original-Unchanged":
                        str(verification["original_unchanged"]).lower(),

                    "X-ICC-Identical":
                        str(verification["icc_profile_identical"]).lower(),

                    "X-Orientation-Identical":
                        str(verification["orientation_identical"]).lower(),

                    "X-Dimensions-Identical":
                        str(verification["dimensions_identical"]).lower(),

                    "X-Metadata-Removed":
                        str(all(result["removal_checks"].values())).lower()
                }
            )

        except ValueError as error:
            raise HTTPException(422, str(error))

        except Exception:
            raise HTTPException(500, "Cleaning failed")


from engine.c2pa_manager import compare_provenance


@app.post("/c2pa/compare")
def c2pa_compare(
    original: UploadFile = File(...),
    processed: UploadFile = File(...)
):

    original_data = original.file.read(MAX_SIZE + 1)
    processed_data = processed.file.read(MAX_SIZE + 1)

    for content in (original_data, processed_data):

        if len(content) > MAX_SIZE:
            raise HTTPException(413, "File too large")

        if not content.startswith(bytes.fromhex("FFD8FF")):
            raise HTTPException(400, "JPEG only")

    with tempfile.TemporaryDirectory() as directory:

        original_path = Path(directory) / "original.jpg"
        processed_path = Path(directory) / "processed.jpg"

        original_path.write_bytes(original_data)
        processed_path.write_bytes(processed_data)

        try:
            return compare_provenance_with_strict(
                str(original_path),
                str(processed_path)
            )

        except Exception:
            raise HTTPException(422, "Comparison failed")


from engine.jumbf_inspector import assess_jumbf


@app.post("/c2pa/inspect")
def c2pa_inspect(file: UploadFile = File(...)):

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File too large")

    if not content.startswith(bytes.fromhex("FFD8FF")):
        raise HTTPException(400, "JPEG only")

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "image.jpg"
        path.write_bytes(content)

        try:
            return {
                "structure": assess_jumbf(str(path)),
                "c2pa": verify_c2pa(str(path)),
                "modification_allowed": False
            }

        except Exception:
            raise HTTPException(422, "Inspection failed")


from engine.structure_policy import assess_structure


@app.post("/c2pa/validate")
def c2pa_validate(file: UploadFile = File(...)):

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File too large")

    if not content.startswith(bytes.fromhex("FFD8FF")):
        raise HTTPException(400, "JPEG only")

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "image.jpg"
        path.write_bytes(content)

        try:
            return assess_structure(str(path))

        except ValueError:
            raise HTTPException(422, "Invalid structure")

        except Exception:
            raise HTTPException(500, "Validation failed")


from engine.mpf_parser import inspect_mpf
from engine.hdr_analyzer import analyze_hdr


@app.post("/hdr/inspect")
def hdr_inspect(file: UploadFile = File(...)):

    content = file.file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File too large")

    if not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(400, "JPEG only")

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "image.jpg"
        path.write_bytes(content)

        try:
            mpf_report = inspect_mpf(str(path))
            hdr_report = analyze_hdr(str(path))

            return {
                "mpf": mpf_report,
                "hdr": hdr_report,
                "summary": {
                    "mpf_detected": mpf_report["mpf_detected"],
                    "image_count": mpf_report["image_count"],
                    "hdr_gain_map_declared": (
                        hdr_report.get(
                            "hdr_gain_map_detected", False
                        )
                    ),
                    "auxiliary_image_present": (
                        mpf_report["image_count"] > 1
                    )
                },
                "read_only": True
            }

        except ValueError:
            raise HTTPException(422, "Invalid image structure")

        except Exception:
            raise HTTPException(422, "HDR inspection failed")
