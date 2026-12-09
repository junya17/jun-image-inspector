import os
from pathlib import Path

ALLOWED_TOOLS = frozenset({
    "exiftool",
    "c2patool",
})

TRUSTED_DIRECTORIES = (
    Path("/opt/homebrew/bin"),
    Path("/usr/local/bin"),
    Path("/usr/bin"),
    Path("/bin"),
)


def resolve_tool(name: str) -> str:
    if name not in ALLOWED_TOOLS:
        raise ValueError("Tool not allowed")

    for directory in TRUSTED_DIRECTORIES:
        candidate = directory / name

        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate.resolve(strict=True))

    raise FileNotFoundError(
        f"Required tool not found: {name}"
    )


def resolve_optional_tool(name: str) -> str | None:
    try:
        return resolve_tool(name)
    except FileNotFoundError:
        return None
