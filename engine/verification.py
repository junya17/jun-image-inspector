
import hashlib
from PIL import Image


def file_hash(file_path: str) -> str:

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        while chunk := file.read(65536):
            sha256.update(chunk)

    return sha256.hexdigest()


def pixel_hash(file_path: str) -> str:

    with Image.open(file_path) as image:

        width, height = image.size

        if width * height > 60_000_000:
            raise ValueError("Image exceeds pixel limit")

        pixels = image.convert("RGB").tobytes()

        return hashlib.sha256(pixels).hexdigest()


def verify_images(original: str, cleaned: str) -> dict:

    original_hash = file_hash(original)
    cleaned_hash = file_hash(cleaned)

    original_pixels = pixel_hash(original)
    cleaned_pixels = pixel_hash(cleaned)

    with Image.open(original) as a, Image.open(cleaned) as b:

        same_size = a.size == b.size

        same_icc = (
            a.info.get("icc_profile")
            == b.info.get("icc_profile")
        )

        same_orientation = (
            a.getexif().get(274, 1)
            == b.getexif().get(274, 1)
        )

    return {
        "original_sha256": original_hash,
        "cleaned_sha256": cleaned_hash,
        "file_identical": original_hash == cleaned_hash,
        "pixels_identical": (
            same_size and original_pixels == cleaned_pixels
        ),
        "dimensions_identical": same_size,
        "icc_profile_identical": same_icc,
        "orientation_identical": same_orientation
    }

