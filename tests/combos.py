"""Play a three-kicker circuit with isolated saves and ordinary PyBoy input."""
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
import sys

from pyboy import PyBoy

from edge import ROOT, line, press


@contextmanager
def kickers(rom, ramps=3):
    gb = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    gb.set_emulation_speed(0)
    try:
        gb.tick(180)
        # Track Builder starts at column 1 with a kicker selected. Place the
        # three ramps in columns 2, 7 and 12, leaving a long, flat run-out.
        press(gb, "start", "up", "up", "a", "right", "a")
        for _ in range(ramps-1):
            press(gb, *["right"] * 5, "a")
        press(gb, "start", "a")
        gb.tick(155)
        assert "LAP 1/2" in line(gb), line(gb)
        progress(gb, 0)
        gb.button_press("a")
        yield gb
    finally:
        gb.stop(save=False)


def progress(gb, count):
    # Read only the three rendered progress markers, never game state.
    tiles = list(gb.memory[0x9C04:0x9C07])
    assert tiles == [222]*count + [220]*(3-count), (count, tiles, line(gb))


def jump(gb, count, tilt=0):
    flying = False
    for _ in range(230):
        gb.tick()
        # The pair of shadow sprites appears at takeoff and disappears on
        # landing. Detect it independently of the dash and chain counter.
        if (gb.get_sprite(9).tile_identifier, gb.get_sprite(10).tile_identifier) == (108, 109):
            if not flying:
                assert "64 KMH" in line(gb), line(gb)
                flying = True
                if tilt:
                    gb.button("right", delay=tilt)
        elif flying:
            progress(gb, count)
            if count:
                label = "TRIPLE BOOST!" if count == 3 else "CLEAN LANDING"
                assert label in line(gb), line(gb)
            return line(gb)
    raise AssertionError(("Missing jump", count, line(gb)))


def boost(rom, turbo):
    with kickers(rom) as gb:
        for count in (1, 2, 3):
            jump(gb, count)
        if turbo:
            gb.button_press("b")
        # At full speed the wheel pose changes every four pixels. Count it
        # even while the boost announcement is covering the speedometer.
        poses = []
        for frame in range(60):
            if frame:
                gb.tick()
            progress(gb, 3)
            assert line(gb, 0x9C20)[7:13] == "$$$$$$", (frame, line(gb, 0x9C20))
            poses.append(gb.get_sprite(0).tile_identifier)
        changes = sum(a != b for a, b in zip(poses, poses[1:]))
        # 104 km/h covers 3.25 pixels per frame, about 48 changes in 59 steps.
        assert 47 <= changes <= 48, changes
        gb.tick()
        progress(gb, 0)
        if turbo:
            # Ordinary B must heat the engine again as soon as the free
            # second ends. The first colored sliver represents five frames.
            gb.tick(6)
            assert "104 KMH" in line(gb), line(gb)
            assert line(gb, 0x9C20)[7:13] == "%$$$$$", line(gb, 0x9C20)
            gb.button_release("b")
        gb.tick(50)
        assert "64 KMH" in line(gb), line(gb)
        progress(gb, 0)
        print("Triple boost with", "A+B" if turbo else "A", "passed, wheel changes", changes)


def interrupted(rom):
    # Two frames of nose-down tilt miss the perfect window without a thud.
    # Seven frames trigger a hard landing and 16 cause a nose-first crash.
    for tilt, label in ((2, "64 KMH"), (7, "HARD LANDING!"), (16, "TAP A OR HOLD B!")):
        with kickers(rom) as gb:
            jump(gb, 1)
            status = jump(gb, 0, tilt)
            assert label in status, status
            if tilt == 16:
                gb.tick(82)  # Let the rider return to the bike.
            jump(gb, 1)
    with kickers(rom) as gb:
        jump(gb, 1)
        jump(gb, 2)
        gb.button_release("a")
        press(gb, "start", "down", "a")  # Restart from the pause menu.
        gb.tick(155)
        progress(gb, 0)
        gb.button_press("a")
        jump(gb, 1)
    # Leave the entire straight after the first jump clear. The cutout
    # itself must break the chain, rather than a second jump or spill.
    with kickers(rom, ramps=1) as gb:
        jump(gb, 1)
        gb.button_press("b")
        gb.tick(170)
        progress(gb, 1)
        gb.tick(15)
        assert "ENGINE COOLING" in line(gb), line(gb)
        progress(gb, 0)
    print("Imperfect landing, hard landing, crash, restart and cutout broke the chain.")


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/RetroMoto.gbc").read_bytes()
    boost(rom, False)
    boost(rom, True)
    interrupted(rom)
