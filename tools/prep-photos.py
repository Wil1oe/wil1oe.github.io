#!/usr/bin/env python3
"""Get photos in assets/photography ready for the web.

Drop photos into assets/photography/<type>/ and run:

    python3 tools/prep-photos.py

For every photo in a type folder it:
  - turns it the right way up (camera rotation),
  - shrinks it so the long edge is at most MAX_EDGE pixels,
  - saves it as a JPEG with all metadata removed (GPS location, camera
    serials, dates), keeping only the colour profile,
  - makes a small grid thumbnail in <type>/thumbs/.

Photos that are already web-ready JPEGs are left alone, so it is safe to
run again. Converted files REPLACE the originals in assets/photography, so
keep your full-size originals somewhere else.

Needs Pillow (python3 -m pip install Pillow).
"""

import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is not installed. Run: python3 -m pip install Pillow")

# Photos come from your own camera, not the internet, so allow very large ones.
Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parent.parent / "assets" / "photography"
MAX_EDGE = 2400        # long edge of the full-size photo, in pixels
QUALITY = 85           # JPEG quality of the full-size photo
THUMB_EDGE = 800       # long edge of the grid thumbnail
THUMB_QUALITY = 78
MAX_BYTES = 2_000_000  # re-encode JPEGs bigger than this even if small enough
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".tif", ".tiff", ".heic"}


def clean_stem(stem):
    """'IMG_1275 Edit (1)' -> 'img_1275-edit-1'"""
    s = re.sub(r"[^a-z0-9_-]+", "-", stem.lower()).strip("-")
    return s or "photo"


def is_web_ready(path, im):
    if path.suffix.lower() not in (".jpg", ".jpeg"):
        return False
    if max(im.size) > MAX_EDGE or path.stat().st_size > MAX_BYTES:
        return False
    if len(im.getexif()) > 0:
        return False
    return path.name == clean_stem(path.stem) + ".jpg"


def to_rgb(im):
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (0, 0, 0))
        bg.paste(im, mask=im.getchannel("A"))
        return bg
    return im.convert("RGB")


def save_jpeg(im, dest, edge, quality, icc):
    im = im.copy()
    im.thumbnail((edge, edge), Image.LANCZOS)
    extra = {"icc_profile": icc} if icc else {}
    im.save(dest, "JPEG", quality=quality, optimize=True, progressive=True, **extra)


def unique_dest(folder, stem, src):
    dest = folder / f"{stem}.jpg"
    n = 2
    while dest.exists() and dest.resolve() != src.resolve():
        dest = folder / f"{stem}-{n}.jpg"
        n += 1
    return dest


def process_type(folder):
    converted = thumbs_made = 0
    thumbs = folder / "thumbs"
    photos = []
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.name.startswith((".", "_")):
            continue
        ext = path.suffix.lower()
        if ext == ".gif":
            photos.append(path)  # animated GIFs are left as they are
            continue
        if ext not in IMAGE_EXTS:
            continue
        with Image.open(path) as im:
            if is_web_ready(path, im):
                photos.append(path)
                continue
            icc = im.info.get("icc_profile")
            rgb = to_rgb(im)
        dest = unique_dest(folder, clean_stem(path.stem), path)
        save_jpeg(rgb, dest, MAX_EDGE, QUALITY, icc)
        if dest.resolve() != path.resolve():
            path.unlink()
        before = path.name
        print(f"  {before} -> {dest.name} ({dest.stat().st_size / 1e6:.2f} MB)")
        photos.append(dest)
        converted += 1

    # Thumbnails
    keep = set()
    for photo in photos:
        if photo.suffix.lower() == ".gif":
            continue
        thumb = thumbs / f"{photo.stem}.jpg"
        keep.add(thumb.name)
        if thumb.exists() and thumb.stat().st_mtime >= photo.stat().st_mtime:
            continue
        thumbs.mkdir(exist_ok=True)
        with Image.open(photo) as im:
            icc = im.info.get("icc_profile")
            save_jpeg(to_rgb(im), thumb, THUMB_EDGE, THUMB_QUALITY, icc)
        thumbs_made += 1

    # Remove thumbnails whose photo was deleted
    if thumbs.is_dir():
        for t in thumbs.iterdir():
            if t.is_file() and t.name not in keep:
                t.unlink()
                print(f"  removed old thumbnail {t.name}")
        if not any(thumbs.iterdir()):
            thumbs.rmdir()

    return len(photos), converted, thumbs_made


def main():
    if not ROOT.is_dir():
        sys.exit(f"No folder at {ROOT}")
    total = 0
    for folder in sorted(p for p in ROOT.iterdir() if p.is_dir()):
        if folder.name.startswith((".", "_")):
            continue
        print(f"{folder.name}/")
        count, conv, th = process_type(folder)
        total += count
        print(f"  {count} photos, {conv} converted, {th} thumbnails made")
    size = sum(f.stat().st_size for f in ROOT.rglob("*") if f.is_file())
    print(f"\n{total} photos, {size / 1e6:.1f} MB in assets/photography")


if __name__ == "__main__":
    main()
