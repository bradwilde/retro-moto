"""Race the same custom whoops section twice, using only buttons and the HUD."""
from io import BytesIO
from pathlib import Path
import sys

from pyboy import PyBoy


def run(rom, button):
    gb = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    gb.set_emulation_speed(0)

    def press(*keys):
        for key in keys:
            gb.button(key, delay=4)
            gb.tick(18)

    def text(row, base=0x9800):
        start = base + 32 * row
        return "".join(chr(t - 160) if t >= 192 else " "
                       for t in gb.memory[start:start + 20]).strip()

    try:
        gb.tick(180)
        press("start", "up", "up", "a")
        assert "TRACK BUILDER" in text(0), text(0)
        # A straight run-up, adjacent whoops at 3 and 4, cooler in lane 3 at 6.
        press("right", "right", *(["select"] * 6), "a", "right", "a")
        assert text(12).split() == ["WHOOPS", "WHOOPS"], text(12)
        press("right", "right", *(["select"] * 5), "a")
        assert text(12).split() == ["COOLER", "COOLER"], text(12)
        press("start", "a")
        gb.button_press(button)
        seen = {}
        for frame in range(600):
            gb.tick()
            status = text(2, 0x9C00)
            if status in ("WHOOPS", "SKIMMING WHOOPS", "ENGINE COOLED", "ENGINE COOLING"):
                seen.setdefault(status, frame)
            # Six two-color tiles span 196 (all green) through 202 (all red).
            gauge = gb.memory[0x9C27:0x9C2D]
            if status == "SKIMMING WHOOPS":
                assert 202 in gauge, gauge
                assert 196 in gauge, gauge
            if status == "ENGINE COOLED":
                assert list(gauge) == [196] * 6, gauge
                gb.tick(2)  # Let the window change reach the framebuffer.
                assert "TEMP" in text(0, 0x9C00)
                pixels = gb.screen.ndarray[129:135, 57:103, :3].astype(int)
                assert (pixels[:,:,1] - pixels[:,:,0] > 50).sum() > 100
                assert not (pixels[:,:,0] - pixels[:,:,1] > 50).any()
                break
        print(button.upper(), seen)
        expected = ["WHOOPS"]
        if button == "b":
            expected.append("SKIMMING WHOOPS")
        assert list(seen) == expected + ["ENGINE COOLED"], (button, seen)
        return seen["ENGINE COOLED"] - seen["WHOOPS"]
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    default = Path(__file__).resolve().parents[1] / "build/RetroMoto.gbc"
    rom = (Path(sys.argv[1]) if len(sys.argv) > 1 else default).read_bytes()
    normal = run(rom, "a")
    turbo = run(rom, "b")
    assert 0 < turbo < normal, (normal, turbo)
    print(f"Whoops to cooler in {normal} frames with A and {turbo} with B.")
