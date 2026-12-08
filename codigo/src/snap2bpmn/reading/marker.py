"""The click marker SnapProcess draws on each screenshot, and how to remove it before the OCR.

SnapProcess stamps the point clicked with a pure red ring and cross, 51 x 51 px around the point
(measured on the 2026-12-07 recordings: the same 603 pixels of (255, 0, 0) on every click). The
stamp splits the text under the click, so the OCR returns pieces ("Nue" for "Nuevo pedido") and
the anchored readers lose the right candidate (#31 report). ``uncross`` paints the stamp's pixels
with the colour of the nearest unstamped pixels around them. Only the OCR gets the cleaned image:
the vision models keep the marker, which tells them where the click was.
"""

from __future__ import annotations

from PIL import Image

REACH = 25  # px from the click to the end of the cross arms
RED = (200, 60)  # a stamp pixel has red >= 200 and green, blue <= 60
ARM = 1  # the cross arms are 3 px wide: up to 1 px from the click's row or column
HALO = 3  # px of the white outline around the ring
WHITE = 230  # an outline pixel has every channel >= 230


def _stamped(pixel: tuple[int, ...]) -> bool:
    return pixel[0] >= RED[0] and pixel[1] <= RED[1] and pixel[2] <= RED[1]


def _white(pixel: tuple[int, ...]) -> bool:
    return min(pixel[:3]) >= WHITE


def stamp_mask(image: Image.Image, point: tuple[float, float], reach: int = REACH) -> set[tuple[int, int]]:
    """Pixels of the click marker: the red ones within ``reach`` of the click and their white outline.

    The ring is outlined in white, ``HALO`` px on each side. On a light background the outline is
    invisible, but it has wiped the letters under it all the same, so it is painted again too.
    """
    px, (w, h) = image.load(), image.size
    cx, cy = round(point[0]), round(point[1])
    red = {
        (x, y)
        for y in range(max(0, cy - reach), min(h, cy + reach + 1))
        for x in range(max(0, cx - reach), min(w, cx + reach + 1))
        if _stamped(px[x, y])
    }
    ring = [(x, y) for x, y in red if abs(x - cx) > ARM and abs(y - cy) > ARM]  # the arms have no outline
    halo = {
        (x + dx, y + dy)
        for x, y in ring
        for dy in range(-HALO, HALO + 1)
        for dx in range(-HALO, HALO + 1)
        if 0 <= x + dx < w and 0 <= y + dy < h and _white(px[x + dx, y + dy])
    }
    return red | halo


def uncross(image: Image.Image, point: tuple[float, float], reach: int = REACH) -> Image.Image:
    """Copy of ``image`` without the click marker.

    Each stamp pixel takes the mean of the first unstamped pixel in each of the four directions,
    weighted by the inverse of its distance. Across a 3 px stroke the near side wins, so the
    background and the letter strokes on both sides are joined again; what the stroke covered is
    lost, but the word is no longer split in two.
    """
    rgb = image.convert("RGB")
    mask = stamp_mask(rgb, point, reach)
    if not mask:
        return rgb
    clean, src, (w, h) = rgb.copy(), rgb.load(), rgb.size
    out = clean.load()
    for x, y in mask:
        total, weight = [0.0, 0.0, 0.0], 0.0
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for step in range(1, 2 * reach + 2):
                nx, ny = x + dx * step, y + dy * step
                if not (0 <= nx < w and 0 <= ny < h):
                    break
                if (nx, ny) not in mask:
                    for i in range(3):
                        total[i] += src[nx, ny][i] / step
                    weight += 1 / step
                    break
        if weight:
            out[x, y] = tuple(round(t / weight) for t in total)
    return clean
