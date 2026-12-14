"""Check both audio channels, the preview and persistence with a private save."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from pyboy import PyBoy

from persistence import press, expect

ROOT = Path(__file__).resolve().parents[1]


def boot(rom, battery):
    battery.seek(0)
    gb = PyBoy(BytesIO(rom), ram_file=battery, window="null", sound_emulated=True)
    gb.set_emulation_speed(0)
    gb.tick(180)
    return gb


def sound(gb, label, active, frames=38):
    samples = []
    for _ in range(frames):
        gb.tick(1, True, True)
        samples.append(gb.sound.ndarray[:800].copy())
    levels = np.concatenate(samples).astype(float).std(axis=0)
    print(label, *np.round(levels, 3))
    assert len(levels) == 2
    assert (np.all(levels > .5) if active else np.all(levels == 0)), (label, levels)


def check(rom):
    print("ROM SHA256", sha256(rom).hexdigest())
    battery = BytesIO(bytes([255]) * 32768)
    panel = Image.new("RGB", (324, 144), "#18112b")
    gb = boot(rom, battery)
    try:
        sound(gb, "Title", True)
        press(gb, "start", "select", "select")
        sound(gb, "Select on Home", True)
        press(gb, "up", "a", "select")
        expect(gb, 13, "MUSIC + FX")
        sound(gb, "Select in guide", True)
        panel.paste(gb.screen.image, (0, 0))
        press(gb, "down", "left", "select")
        expect(gb, 13, "SOUND OFF")
        sound(gb, "Mute preview", False)
        press(gb, "b")
        sound(gb, "Cancel mute", True)
        press(gb, "down", "left", "a", "b")
        expect(gb, 14, "SOUND OFF")
        sound(gb, "Saved mute", False)
    finally:
        battery.seek(0)
        gb.stop(ram_file=battery)
    gb = boot(rom, battery)
    try:
        sound(gb, "Saved mute after reboot", False)
        press(gb, "start", "select", "select")
        expect(gb, 14, "SOUND OFF")
        press(gb, "up", "a", "down", "left")
        expect(gb, 13, "FX ONLY")
        panel.paste(gb.screen.image, (164, 0))
        gb.tick(30)
        sound(gb, "Idle with FX only", False)
        gb.button("a", delay=4)
        sound(gb, "FX confirmation chime", True, 12)
        press(gb, "down", "left", "a", "b", "down")
        sound(gb, "Music restored", True)
        press(gb, "start")
        sound(gb, "Race grid", True)
        gb.tick(125)
        gb.button_press("a")
        sound(gb, "Racing", True)
    finally:
        gb.stop(save=False)
    panel.resize((972, 432), Image.Resampling.NEAREST).save(ROOT / "design/sound.png")


if __name__ == "__main__":
    check((Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/RetroMoto.gbc").read_bytes())
