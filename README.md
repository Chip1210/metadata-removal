# Metadata Removal

Strip metadata from PNG and JPG images. Removes EXIF, XMP, IPTC, ICC profiles, PNG text chunks, embedded thumbnails — everything except the pixels themselves.

Works on macOS, Windows, and Linux. CLI and GUI included.

## Install

### macOS

```bash
git clone https://github.com/Chip1210/metadata-removal.git
cd metadata-removal
./install-mac.sh
```

The installer creates an isolated virtualenv at `~/.local/share/metadata-removal` and symlinks `clean-meta` (CLI) and `clean-meta-gui` (GUI) into `~/.local/bin`. If `~/.local/bin` is not already on your `PATH`, the script prints the line to add to your shell config.

If `clean-meta-gui` complains about Tk, install Tcl/Tk for Python:

```bash
brew install python-tk
```

### Windows

```powershell
git clone https://github.com/Chip1210/metadata-removal.git
cd metadata-removal
.\install-windows.bat
```

The installer creates a virtualenv at `%USERPROFILE%\.metadata-removal\venv` and prints the `Scripts` directory to add to `PATH`.

### From source (any OS)

```bash
pip install .
```

## Usage

### GUI

```bash
clean-meta-gui
```

Pick files or a folder, optionally tick **Keep originals**, click **Clean metadata**.

### CLI

Overwrite a single file in place:

```bash
clean-meta photo.jpg
```

Recurse a directory:

```bash
clean-meta ./vacation-photos
```

Keep the original, write a `*_clean` copy alongside:

```bash
clean-meta --keep-original photo.jpg
```

Set JPEG re-encode quality (default 95, range 1–100):

```bash
clean-meta --quality 90 photo.jpg
```

## What gets stripped

| Format | Removed |
|--------|---------|
| JPG    | EXIF, IPTC, XMP, ICC profile, embedded thumbnail, MakerNotes, GPS |
| PNG    | tEXt / zTXt / iTXt chunks, ICC profile, all other ancillary chunks |

Pixels, dimensions, and color mode are preserved exactly. The tool re-encodes through Pillow, so output is a freshly-written image with no inherited metadata.

## Verify a file is clean

With `exiftool`:

```bash
exiftool photo.jpg
# Should show only filesystem info — no EXIF/XMP/IPTC blocks.
```

With Python:

```bash
python -c "from PIL import Image, ExifTags; img = Image.open('photo.jpg'); print('info:', img.info); print('exif:', img.getexif())"
# info should be {} or near-empty; exif should be empty.
```

## Develop / verify

Clone and install with the dev extra, then run the end-to-end test:

```bash
pip install -e ".[dev]"
python test_run.py
```

The test builds a JPG with fake EXIF/GPS and a PNG with text chunks, runs the cleaner on both, and asserts the metadata is gone and dimensions are intact.

## License

MIT — see [LICENSE](LICENSE).
