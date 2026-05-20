"""Core metadata-stripping logic.

Re-saves an image from raw pixel data so no metadata can survive: EXIF, IPTC,
XMP, ICC profile, PNG text chunks, thumbnails, and any other ancillary data
are all dropped. Pixels, dimensions, and color mode are preserved exactly.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image

SUPPORTED_EXTENSIONS: frozenset[str] = frozenset({".jpg", ".jpeg", ".png"})


def clean_image(
    input_path: str | Path,
    output_path: str | Path | None = None,
    *,
    jpeg_quality: int = 95,
) -> Path:
    """Strip all metadata from an image file.

    If output_path is None the input is overwritten in place.
    Returns the output path.
    """
    input_path = Path(input_path)
    output_path = Path(output_path) if output_path is not None else input_path

    with Image.open(input_path) as img:
        img.load()
        clean = Image.new(img.mode, img.size)
        clean.paste(img)

    save_kwargs: dict = {}
    ext = output_path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        save_kwargs.update(quality=jpeg_quality, optimize=True)
        # Pillow infers format from extension; be explicit for safety.
        save_kwargs["format"] = "JPEG"
    elif ext == ".png":
        save_kwargs.update(optimize=True, format="PNG")

    clean.save(output_path, **save_kwargs)
    return output_path


def collect_images(paths: Iterable[str | Path]) -> list[Path]:
    """Expand a list of file or directory paths into a sorted list of image files.

    Directories are walked recursively. Non-image files are silently skipped.
    """
    images: set[Path] = set()
    for p in paths:
        p = Path(p)
        if p.is_dir():
            for f in p.rglob("*"):
                if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS:
                    images.add(f.resolve())
        elif p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS:
            images.add(p.resolve())
    return sorted(images)
