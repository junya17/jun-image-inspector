from engine.secure_subprocess import resolve_tool

import subprocess
import json
from pathlib import Path


def extract_metadata(file_path: str) -> dict:

    path = Path(file_path).resolve()

    if not path.is_file():
        raise FileNotFoundError("Image not found")

    result = subprocess.run(
        [
            resolve_tool("exiftool"),
            "-json",
            "-G1",
            "-a",
            "-u",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )

    return json.loads(result.stdout)[0]


