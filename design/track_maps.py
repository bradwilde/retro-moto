"""Draw the README course cards with the game's own type, icons and skies.

Run with Python 3 and Pillow after updating the packed courses and artwork.
"""
from pathlib import Path
import re

from PIL import Image, ImageDraw

from courses import BOOK, CELLS, VENUES
import horizons


HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "plugins/moto/engine/src/states"
WIDTH, HEIGHT = 512, 212
NIGHT, PANEL, STRIPE, RULE = "#0b1126", "#172442", "#131f39", "#314262"
CREAM, MINT, GOLD, CORAL, DIM = "#fff6db", "#56f3dc", "#ffbd39", "#ff6844", "#53688b"
PARTS = [
    ("k", "KICKER", CREAM), ("T", "TABLE", CREAM), ("W", "WHOOPS", CREAM),
    ("s", "SPLIT", GOLD), ("w", "BUMPS", GOLD), ("~", "MUD", CORAL),
    (">", "COOLER", MINT), ("o", "LOOP", MINT),
]
COLORS = {part: color for part, _, color in PARTS}
COLORS.update({".": DIM, "F": CREAM})


def array(file, key):
    """Read the explicit values of a C byte array, excluding comments."""
    body = (SRC / file).read_text().split(key, 1)[1].split("{", 1)[1].split("};", 1)[0]
    body = re.sub(r"//.*", "", body)
    return bytes(int(n, 0) for n in re.findall(r"0x[0-9a-f]+|\d+", body))


def masks(data):
    # High bitplane contains the face of the glyph, without the drop shadow.
    return [Image.frombytes("1", (8, 8), data[i+1:i+16:2]) for i in range(0, len(data), 16)]


FACE = masks(array("terrain.inc", "face[]"))
ICONS = dict(zip(CELLS, masks(array("garage.c", "icons[]"))))
ICONS["F"] = FACE[ord("@") - 32]
TIMES = array("moto.c", "seconds[]")


def mark(card, x, y, char):
    card.paste(COLORS[char], (x, y, x+8, y+8), ICONS[char])


def text(card, x, y, label, color, size=1):
    w = 8 * size
    for char in label.upper():
        tile = FACE[ord(char)-32]
        if size > 1:
            tile = tile.resize((w, w), Image.Resampling.NEAREST)
        card.paste(color, (x, y, x+w, y+w), tile)
        x += w
    assert x <= WIDTH and y+w <= HEIGHT


def circuit(card, index, y):
    d = ImageDraw.Draw(card)
    label, accent = ("OPEN", MINT) if index < 5 else ("PRO", GOLD)
    rows = ["".join(ln.split()) for ln in BOOK[index].strip().splitlines()]
    n = len(rows[0])
    assert len(rows) == 4 and all(len(row) == n and row[0] == "F" for row in rows)
    d.polygon([(10, y), (59, y), (53, y+12), (10, y+12)], accent)
    text(card, 16, y+3, label, NIGHT)
    text(card, 66, y+3, "START  >>>", "#94a8c9")
    text(card, 318, y+3, "2 LAPS / BRONZE", CREAM)
    text(card, 446, y+3, f"0:{TIMES[index]:02}.00", accent)
    for lane, row in enumerate(rows):
        top = y+16+12*lane
        d.rectangle((10, top, 501, top+11), PANEL if lane % 2 == 0 else STRIPE)
        text(card, 12, top+2, str(lane+1), CREAM)
        for col, cell in enumerate(row):
            x = 22 + int((col+.5)*480/n) - 4
            if col and col % 4 == 0:
                d.line((22+round(col*480/n), top, 22+round(col*480/n), top+11), RULE)
            mark(card, x, top+2, cell)


def card_for(index):
    card = Image.new("RGB", (WIDTH, HEIGHT), NIGHT)
    d = ImageDraw.Draw(card)
    card.paste(horizons.images[index], (256, 0))
    for x, color in [(279, GOLD), (273, NIGHT), (266, CORAL), (260, NIGHT)]:
        d.polygon([(x-23, 0), (x, 0), (x-20, 39), (x-43, 39)], color)
    text(card, 10, 6, "@@ ", GOLD)
    text(card, 32, 6, f"COURSE 0{index+1}", MINT)
    text(card, 9, 19, VENUES[index], CREAM, 2)
    d.line((0, 40, 511, 40), RULE)
    circuit(card, index, 48)
    circuit(card, index+5, 120)
    d.line((10, 192, 501, 192), RULE)
    x = 10
    for key, name, color in PARTS:
        mark(card, x, 200, key)
        text(card, x+11, 200, name, color)
        x += 23 + 8*len(name)
    return card.resize((WIDTH*3, HEIGHT*3), Image.Resampling.NEAREST)


def main():
    rows = [line for lane in BOOK for line in lane.strip().splitlines()]
    packed = b"".join(bytes(CELLS.index(c) for c in "".join(row.split())) for row in rows)
    assert packed == array("courses.c", "circuits[")
    assert set(CELLS) == set(ICONS) == set(COLORS)
    assert len({mask.tobytes() for mask in ICONS.values()}) == len(CELLS)
    for draw in (horizons.desert, horizons.pine, horizons.pier, horizons.ember, horizons.stadium):
        draw()
    out = HERE / "maps"
    out.mkdir(exist_ok=True)
    for index, name in enumerate(VENUES):
        card_for(index).save(out / (name.lower().replace(" ", "-") + ".png"))
    print(f"Verified {len(packed)} lane cells against the packed course data.")


if __name__ == "__main__":
    main()
