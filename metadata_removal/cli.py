"""Command-line entry point for metadata removal."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import clean_image, collect_images


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="clean-meta",
        description="Strip metadata (EXIF/XMP/IPTC/ICC/PNG text chunks) from PNG and JPG images.",
    )
    parser.add_argument("paths", nargs="+", help="Image files or directories (directories are recursed).")
    parser.add_argument(
        "--keep-original",
        action="store_true",
        help="Write to <name>_clean.<ext> instead of overwriting the original.",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=95,
        help="JPEG quality, 1-100 (default: 95). Ignored for PNG.",
    )
    args = parser.parse_args(argv)

    if not 1 <= args.quality <= 100:
        parser.error("--quality must be between 1 and 100")

    images = collect_images(args.paths)
    if not images:
        print("No PNG or JPG images found in the given paths.", file=sys.stderr)
        return 1

    print(f"Cleaning {len(images)} image(s)...")
    failures: list[tuple[Path, Exception]] = []
    for img_path in images:
        out = img_path.with_name(img_path.stem + "_clean" + img_path.suffix) if args.keep_original else img_path
        try:
            clean_image(img_path, out, jpeg_quality=args.quality)
            print(f"  OK   {img_path}")
        except Exception as exc:  # noqa: BLE001
            print(f"  FAIL {img_path}: {exc}", file=sys.stderr)
            failures.append((img_path, exc))

    if failures:
        print(f"\n{len(failures)} file(s) failed, {len(images) - len(failures)} cleaned.", file=sys.stderr)
        return 2
    print(f"\nDone. {len(images)} file(s) cleaned.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
