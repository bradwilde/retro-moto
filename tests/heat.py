"""Exercise turbo, warning hysteresis, cutout and recovery with controller inputs.

Run python tests/heat.py [build/RetroMoto.gbc] with PyBoy 2.x, NumPy and Pillow.
The sound test uses a flat custom circuit and FX only. The GIF records a
separate fresh boot of the same ROM on the built-in Sunspoke Time Trial.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw
from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]


def row(gb, n, base=0x9C00, length=20):
    start = base + 32 * n
    return "".join(chr(t - 160) if t >= 192 else " "
                   for t in gb.memory[start:start + length])


def banner(gb, label):
    # The top background row scrolls past column 31 before wrapping.
    return label in row(gb, 2, 0x9800, 32) * 2


def exercise(gb):
    shots = []
    peaks = []

    def temperature_bg():
        # The corner beside the TEMP lettering remains clear of all glyphs.
        return int(gb.screen.ndarray[120, 64, 0])

    def hot():
        return temperature_bg() > 48

    def gauge():
        # Each tile ends with one pixel of steel trim. Exclude it even as
        # the bezel flashes red, then measure all 42 columns of the bar.
        rgb = gb.screen.ndarray[129:135, 56:104, :3].astype(int)
        rgb = rgb.reshape(6, 6, 8, 3)[:, :, :7, :]
        red = int(np.sum(rgb[..., 0] - rgb[..., 1] > 45))
        green = int(np.sum(rgb[..., 1] - rgb[..., 0] > 45))
        assert red + green == 42 * 6, (red, green)
        return red, green

    def photo(label):
        shot = gb.screen.image.convert("RGB").copy()
        shots.append((label, shot))
        print(label, "red/green pixels", gauge(), "TEMP background R", temperature_bg())

    def ride(frames):
        for _ in range(frames):
            gb.tick(1, True, True)
            assert row(gb, 0)[8:12] == "TEMP", row(gb, 0)
            samples = gb.sound.ndarray[:, 0].astype(float)
            spectrum = abs(np.fft.rfft(samples - samples.mean()))
            peaks.append(round(spectrum.argmax() * gb.sound.sample_rate / len(samples)))

    def until(condition, timeout=220):
        for _ in range(timeout):
            ride(1)
            if condition():
                return
        raise AssertionError([row(gb, n) for n in range(3)])

    def warning(audible):
        start = len(peaks)
        until(hot)
        flash = len(peaks)
        # Four full cells out of six mark the first flash at 120/180.
        assert row(gb, 1)[7:13] == "****$$", row(gb, 1)
        ride(12)
        # Isolate the two notes from rendered audio, without inspecting WRAM.
        notes = [tone for f in peaks[start:] for tone in (1560, 1170)
                 if abs(f - tone) < 70]
        if audible:
            onset = next((f for f in range(start, len(peaks))
                          if abs(peaks[f] - 1560) < 70), None)
            assert onset == flash - 1, (onset, flash)
            assert notes.count(1560) >= 2 and notes.count(1170) >= 2, notes
            assert notes == sorted(notes, reverse=True), notes
        else:
            assert not notes, notes
        print("Warning", "sounded" if audible else "suppressed", notes)
        return flash

    gb.tick(180)
    # Save FX ONLY in Rider Guide, then open the adjacent Track Builder.
    for key in ("start", "up", "a", "down", "right", "a"):
        gb.button(key, delay=4)
        gb.tick(18)
    assert "FX ONLY" in row(gb, 13, 0x9800)
    for key in ("b", "up", "a", "start", "a"):
        gb.button(key, delay=4)
        gb.tick(18)
    gb.tick(150)
    cold = gauge()
    assert cold[0] == 0 and cold[1] > 100, cold
    gb.button_press("b")
    ride(68)
    photo("01   Turbo")
    warm = gauge()
    assert not hot() and 0 < warm[0] < warm[1] < cold[1], warm
    # The red section must start at the left and green must remain on the right.
    pixels = gb.screen.ndarray[129:135, 57:103, :3]
    assert pixels[:, :8, 0].max() > pixels[:, :8, 1].max()
    assert pixels[:, -8:, 0].max() < pixels[:, -8:, 1].max()

    # One frame of input/display latency precedes the first heated frame.
    first_flash = warning(True)
    assert first_flash - 1 == 120, first_flash
    print("Chime and flash at 120/180 TEMP")
    photo("02   Heat warning")
    phase = temperature_bg()
    red, green = gauge()
    assert red > warm[0] and 0 < green < warm[1], (red, green)
    until(lambda: hot() and temperature_bg() != phase, 10)
    photo("03   Second flash phase")

    # Dip below the 120 warning threshold without cooling below 96.
    gb.button_release("b")
    ride(27)
    assert not hot()
    gb.button_press("b")
    warning(False)

    # Cool below 96 to rearm the chime.
    gb.button_release("b")
    ride(51)
    assert not hot()
    gb.button_press("b")
    flash = warning(True)

    until(lambda: "ENGINE COOLING" in row(gb, 2), 60)
    assert row(gb, 1)[7:13] == "*" * 6, row(gb, 1)
    gb.button_release("b")
    gb.button_press("a")
    cutout = len(peaks)
    assert cutout - flash == 60, (flash, cutout)
    print("Warning to cutout: 60 frames")
    until(lambda: banner(gb, "OVER HEAT"), 16)
    ride(2)
    assert hot()
    photo("04   Engine cutout")
    full = gauge()
    ride(43)
    assert banner(gb, "OVER HEAT")
    photo("05   Cooling")
    partial = gauge()
    assert full[0] > partial[0] > 0 and full[1] < partial[1], (full, partial)
    until(lambda: banner(gb, "GO") and "ENGINE COOLING" not in row(gb, 2), 110)
    assert len(peaks) - cutout == 94, (cutout, len(peaks))
    print("Cutout to GO: 94 frames")
    # The stall's second pulse is an F4, far below the two warning pitches.
    assert sum(abs(f - 349) < 36 for f in peaks[cutout:cutout + 14]) >= 2
    ride(24)  # Let the GO fanfare finish and ride back from the shoulder.
    assert not hot() and row(gb, 1)[7:13] == "$" * 6, row(gb, 1)
    assert gauge() == cold, gauge()
    assert banner(gb, "GO")
    photo("06   Back on track")
    gb.button_release("a")
    gb.button_press("b")
    warning(True)
    return shots


def sheet(shots):
    board = Image.new("RGB", (504, 332), "#0d1123")
    pen = ImageDraw.Draw(board)
    for i, (title, shot) in enumerate(shots):
        x, y = 6 + (i % 3) * 166, 3 + (i // 3) * 164
        pen.text((x, y), title, fill="#ffefc8")
        board.paste(shot, (x, y + 13))
    board.resize((1512, 996), Image.Resampling.NEAREST).save(ROOT / "design/heat.png")


def sunspoke(gb):
    gb.tick(180)
    for key in ("start", "start"):
        gb.button(key, delay=4)
        gb.tick(18)
    gb.tick(96)
    gb.button_press("b")
    frames = []
    stall = shoulder = recovered = None
    for i in range(360):
        if i == 34:
            gb.button("down", delay=4)  # Bypass the lane-three cooling strip.
        gb.tick()
        if stall is None and "ENGINE COOLING" in row(gb, 2):
            stall = i
            gb.button_release("b")
            gb.button_press("a")
        # This route cuts out just above a ridge. The leading player sprite
        # must actually reach the shoulder before the recovery banner.
        if stall is not None and shoulder is None and gb.get_sprite(0).y < 33:
            shoulder = i
        if stall is not None and recovered is None and banner(gb, "GO"):
            recovered = i
        if i % 3 == 0:
            shot = gb.screen.image.convert("RGB")
            frames.append(shot.resize((480, 432), Image.Resampling.NEAREST))
    assert stall and shoulder and recovered, (stall, shoulder, recovered)
    assert stall < shoulder < recovered < 346 and gb.get_sprite(0).y >= 39
    print("Sunspoke cutout, shoulder and recovery at frames", stall, shoulder, recovered)
    frames[0].save(ROOT / "design/heat.gif", save_all=True,
                   append_images=frames[1:], duration=50, loop=0, disposal=1)


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/RetroMoto.gbc").read_bytes()
    print("ROM SHA256", sha256(rom).hexdigest())
    for task in (exercise, sunspoke):
        game = PyBoy(BytesIO(rom), window="null", sound_emulated=task is exercise)
        game.set_emulation_speed(0)
        try:
            if task is exercise:
                sheet(exercise(game))
            else:
                sunspoke(game)
        finally:
            game.stop(save=False)
