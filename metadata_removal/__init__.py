"""Metadata Removal — strip EXIF/XMP/PNG text chunks from PNG and JPG images."""
from .core import SUPPORTED_EXTENSIONS, clean_image, collect_images

__all__ = ["SUPPORTED_EXTENSIONS", "clean_image", "collect_images"]
__version__ = "0.1.0"
