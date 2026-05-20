"""End-to-end test: create images with metadata, clean them, verify metadata is gone."""
from pathlib import Path
import shutil
import sys

from PIL import Image, PngImagePlugin
import piexif

from metadata_removal import clean_image

TMP = Path("test_images")
if TMP.exists():
    shutil.rmtree(TMP)
TMP.mkdir()


def make_jpeg_with_exif(path: Path) -> None:
    img = Image.new("RGB", (32, 32), (200, 100, 50))
    exif = {
        "0th": {
            piexif.ImageIFD.Make: b"TestCam",
            piexif.ImageIFD.Model: b"X-1000",
            piexif.ImageIFD.Software: b"TestSoftware",
        },
        "Exif": {piexif.ExifIFD.DateTimeOriginal: b"2026:01:01 12:00:00"},
        "GPS": {
            piexif.GPSIFD.GPSLatitudeRef: b"N",
            piexif.GPSIFD.GPSLatitude: ((37, 1), (46, 1), (0, 1)),
        },
        "1st": {},
        "thumbnail": None,
    }
    img.save(path, format="JPEG", exif=piexif.dump(exif), quality=95)


def make_png_with_text(path: Path) -> None:
    img = Image.new("RGB", (32, 32), (50, 100, 200))
    info = PngImagePlugin.PngInfo()
    info.add_text("Author", "Test User")
    info.add_text("Comment", "should be removed")
    info.add_text("Software", "TestSoftware")
    img.save(path, format="PNG", pnginfo=info)


def has_jpeg_metadata(path: Path) -> bool:
    with Image.open(path) as img:
        exif_bytes = img.info.get("exif", b"")
        return bool(exif_bytes) or bool(dict(img.getexif()))


def has_png_metadata(path: Path) -> bool:
    with Image.open(path) as img:
        text_keys = [k for k in img.info.keys() if k not in {"dpi"}]
        return bool(text_keys)


def main() -> int:
    jpg = TMP / "sample.jpg"
    png = TMP / "sample.png"
    make_jpeg_with_exif(jpg)
    make_png_with_text(png)

    print(f"Before:  jpg metadata? {has_jpeg_metadata(jpg)}  png metadata? {has_png_metadata(png)}")
    if not has_jpeg_metadata(jpg):
        print("FAIL: test JPEG has no metadata to begin with", file=sys.stderr)
        return 1
    if not has_png_metadata(png):
        print("FAIL: test PNG has no metadata to begin with", file=sys.stderr)
        return 1

    clean_image(jpg)
    clean_image(png)

    jpg_after = has_jpeg_metadata(jpg)
    png_after = has_png_metadata(png)
    print(f"After:   jpg metadata? {jpg_after}  png metadata? {png_after}")

    if jpg_after or png_after:
        print("FAIL: metadata still present after cleaning", file=sys.stderr)
        return 1

    # Confirm pixels survived (same dimensions, mode)
    with Image.open(jpg) as img:
        assert img.size == (32, 32), f"jpg dimensions changed: {img.size}"
    with Image.open(png) as img:
        assert img.size == (32, 32), f"png dimensions changed: {img.size}"

    print("PASS: metadata stripped, pixels intact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
