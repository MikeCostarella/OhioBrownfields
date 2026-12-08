"""Draw the link-preview picture (react-app/public/og-image.png, 1200x630).

The picture is the app's own data: Ohio's county outlines with every site in
react-app/src/data/sites.json as a dot, beside the title and the counts.
Re-run it when the EPA ACRES pull is refreshed.

    PowerShell or cmd:  cd C:\\projects\\OhioBrownfields; python tools\\make-og-image.py

Needs Pillow (pip install pillow).
"""
import json
import math
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "react-app" / "public" / "og-image.png"
W, H, S = 1200, 630, 2  # drawn at 2x and reduced, for smooth lines
BG = (26, 42, 58)       # the fleet's theme colour, #1a2a3a
SOFT = (200, 214, 232)
DIM = (140, 160, 190)


def font(size, bold=False):
    names = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size * S)
        except OSError:
            continue
    return ImageFont.load_default()


def fit(d, text, size, room=530):
    """The largest bold font, at most `size`, that keeps the title clear of the map."""
    while size > 30 and d.textlength(text, font=font(size, True)) > room * S:
        size -= 2
    return font(size, True)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def outer_rings(geometry):
    polys = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for poly in polys:
        if poly:
            yield poly[0]


def projector(counties):
    """Fit Ohio into the right-hand side of the picture; returns lon/lat -> pixel."""
    lons = [x for f in counties for ring in outer_rings(f["geometry"]) for x, _ in ring]
    lats = [y for f in counties for ring in outer_rings(f["geometry"]) for _, y in ring]
    lon0, lon1, lat0, lat1 = min(lons), max(lons), min(lats), max(lats)
    kx = math.cos(math.radians((lat0 + lat1) / 2))  # east-west shrink at Ohio's latitude
    box = (600 * S, 30 * S, (W - 30) * S, (H - 30) * S)
    scale = min((box[2] - box[0]) / ((lon1 - lon0) * kx), (box[3] - box[1]) / (lat1 - lat0))
    ox = box[0] + ((box[2] - box[0]) - (lon1 - lon0) * kx * scale) / 2
    oy = box[1] + ((box[3] - box[1]) - (lat1 - lat0) * scale) / 2
    return lambda lon, lat: (ox + (lon - lon0) * kx * scale, oy + (lat1 - lat) * scale)


def save(im):
    im.resize((W, H), Image.LANCZOS).save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


DATA = ROOT / "react-app" / "src" / "data" / "sites.json"
COUNTIES = ROOT / "react-app" / "src" / "data" / "ohio-counties.json"
DOT = (240, 150, 40)


def main():
    sites = json.loads(DATA.read_text(encoding="utf-8"))["sites"]
    counties = json.loads(COUNTIES.read_text(encoding="utf-8"))["features"]
    xy = projector(counties)
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im, "RGBA")
    for f in counties:
        for ring in outer_rings(f["geometry"]):
            d.polygon([xy(x, y) for x, y in ring], fill=(40, 62, 84), outline=(96, 124, 150))
    r = 3 * S
    placed = [s for s in sites if s.get("lat") and s.get("lon")]
    for s in placed:
        x, y = xy(s["lon"], s["lat"])
        d.ellipse([x - r, y - r, x + r, y + r], fill=DOT + (215,))

    by_county = Counter(s["county"] for s in sites if s.get("county"))
    d.text((48 * S, 70 * S), "Ohio Brownfields", font=fit(d, "Ohio Brownfields", 64), fill="white")
    d.text((50 * S, 150 * S), "Every EPA ACRES brownfield", font=font(28), fill=SOFT)
    d.text((50 * S, 186 * S), "property in the state, on one map", font=font(28), fill=SOFT)
    total = f"{len(sites):,}"
    d.text((50 * S, 250 * S), total, font=font(54, True), fill="white")
    wnum = d.textlength(total, font=font(54, True))
    d.text((50 * S + wnum + 14 * S, 272 * S), f"sites in {len(by_county)} counties", font=font(26), fill=SOFT)
    y = 340
    for county, n in by_county.most_common(4):
        d.ellipse([52 * S, (y + 8) * S, 72 * S, (y + 28) * S], fill=DOT)
        d.text((88 * S, y * S), f"{n:,}", font=font(28, True), fill="white")
        wn = d.textlength(f"{n:,}", font=font(28, True))
        d.text((88 * S + wn + 10 * S, (y + 4) * S), f"{county} County", font=font(24), fill=SOFT)
        y += 44
    d.text((50 * S, 572 * S), "mikecostarella.github.io/OhioBrownfields", font=font(22), fill=DIM)
    save(im)


if __name__ == "__main__":
    main()
