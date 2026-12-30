#!/usr/bin/env python3
"""Generate the site's raster images from the single source photo.

To change the picture everywhere:
  1. Replace lucas_ams.jpeg in the repo root with the new photo
     (square-ish works best; it is centre-cropped).
  2. Push. The GitHub Action in .github/workflows/generate-images.yml
     reruns this script and commits the regenerated images.
     (Or run it locally:  python3 tools/make_images.py)

Generated files (do not edit by hand):
  og-image.png         1200x630 share card (photo + name + role)
  favicon-192.png      raster favicon fallback
  apple-touch-icon.png 180x180 home-screen icon

The header photo, favicon.svg and structured-data image reference
lucas_ams.jpeg directly, so they need no regeneration.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PHOTO = ROOT / "lucas_ams.jpeg"

PAPER = (250, 248, 244)
INK = (28, 26, 23)
TEAL = (23, 94, 84)
MUTED = (107, 102, 94)

# Fonts: first existing path wins. DejaVu ships with most Linux
# runners; Liberation is a common local alternative.
SERIF_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
SANS_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
SANS_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def font(candidates, size):
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def fit_font(candidates, size, text, max_width):
    """Largest font at or below size whose text fits max_width.

    Font metrics differ between machines (DejaVu on Linux runners is
    wider than Liberation), so fixed sizes can run under the photo.
    """
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 10:
        f = font(candidates, size)
        if probe.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(candidates, size)


def circle_photo(size):
    photo = Image.open(PHOTO).convert("RGB")
    photo = ImageOps.fit(photo, (size, size))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size, size], fill=255)
    return photo, mask


def make_icon(size, filename):
    img = Image.new("RGB", (size, size), PAPER)
    inset = round(size * 0.07)
    photo, mask = circle_photo(size - 2 * inset)
    img.paste(photo, (inset, inset), mask)
    draw = ImageDraw.Draw(img)
    draw.ellipse(
        [inset, inset, size - inset, size - inset],
        outline=TEAL,
        width=max(2, round(size * 0.016)),
    )
    img.save(ROOT / filename)


def make_og_image():
    img = Image.new("RGB", (1200, 630), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 18, 630], fill=TEAL)

    photo, mask = circle_photo(360)
    img.paste(photo, (760, 135), mask)
    draw.ellipse([760, 135, 1120, 495], outline=TEAL, width=6)

    x = 90
    draw.text((x, 150), "Lucas Gether-", font=fit_font(SERIF_CANDIDATES, 92, "Lucas Gether-", 640), fill=INK)
    draw.text((x, 255), "Rønning", font=fit_font(SERIF_CANDIDATES, 92, "Lucas Gether-", 640), fill=INK)
    draw.text(
        (x, 395),
        "Software Engineer at Booking.com",
        font=fit_font(SANS_BOLD_CANDIDATES, 40, "Software Engineer at Booking.com", 640),
        fill=TEAL,
    )
    draw.text(
        (x, 455),
        "Fintech · Amsterdam · MSc Software Engineering",
        font=fit_font(SANS_CANDIDATES, 34, "Fintech · Amsterdam · MSc Software Engineering", 640),
        fill=MUTED,
    )
    draw.text((x, 545), "lucgr.github.io", font=font(SANS_CANDIDATES, 30), fill=MUTED)
    img.save(ROOT / "og-image.png")


if __name__ == "__main__":
    make_og_image()
    make_icon(192, "favicon-192.png")
    make_icon(180, "apple-touch-icon.png")
    print("Generated og-image.png, favicon-192.png, apple-touch-icon.png")
