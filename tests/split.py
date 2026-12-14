"""Show an airborne run and the level bypass at 64 km/h on one split jump."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from sys import argv

from PIL import Image
from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]


def run(rom, upper):
    gb = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    gb.set_emulation_speed(0)
    try:
        gb.tick(180)
        # Start at part 1 in lane three, place SPLIT at 3, then Test Solo.
        for key in ("start", "up", "up", "a", "right", "right",
                    *(["select"] * 7), "a", "start", "a"):
            gb.button(key, delay=4)
            gb.tick(18)
        gb.button_press("a")
        gb.tick(150)
        if upper:
            gb.button("up", delay=4)

        frames = []
        air = []
        heights = []
        for tick in range(151, 306):
            gb.tick()
            if tick < 214:
                continue
            heights.append(gb.get_sprite(0).y)
            # The airborne bike casts a two-tile shadow instead of kicking dirt.
            if (gb.get_sprite(9).tile_identifier, gb.get_sprite(10).tile_identifier) == (108, 109):
                air.append(tick)
            if tick in (214, 257):
                hud = "".join(chr(v-160) for v in gb.memory[0x9c40:0x9c54] if v >= 192)
                assert "64 KMH" in hud, hud
                frames.append(gb.screen.image.convert("RGB").copy())

        if upper:
            assert 257 in air and heights[0] - min(heights) > 24, (air, heights)
        else:
            assert not air and len(set(heights)) == 1, (air, heights)
        assert heights[-1] == heights[0]
        print("Lane", 2 if upper else 3, "air frames", len(air),
              "rise", heights[0] - min(heights), "px")
        return frames
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    rom = (Path(argv[1]) if len(argv)>1 else ROOT/"build/RetroMoto.gbc").read_bytes()
    print("ROM SHA256", sha256(rom).hexdigest())
    sheet = Image.new("RGB", (324, 292), "#10182a")
    for row, upper in enumerate((True, False)):
        for col, frame in enumerate(run(rom, upper)):
            sheet.paste(frame, (164*col, 148*row))
    sheet.resize((972, 876), Image.Resampling.NEAREST).save(ROOT/"design/split.png")
