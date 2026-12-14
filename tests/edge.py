"""Drive a flat Track Builder circuit with PyBoy inputs and isolated saves."""
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
import sys

from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]


def line(gb, start=0x9C40):
    return "".join(chr(t-160) if t >= 192 else " " for t in gb.memory[start:start+20])


def press(gb, *keys):
    for key in keys:
        gb.button(key, delay=4)
        gb.tick(18)


@contextmanager
def race(rom, rivals=False, ramp=False):
    gb = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    gb.set_emulation_speed(0)
    try:
        gb.tick(180)
        press(gb, "start", "up", "up", "a")
        if ramp:
            press(gb, *(["select"] * 7), "a")
        press(gb, "start")
        if rivals:
            press(gb, "down")
        press(gb, "a")
        gb.tick(155)
        assert "LAP 1/2" in line(gb), line(gb)
        yield gb
    finally:
        gb.stop(save=False)


def wait_for(gb, label, limit):
    for frame in range(limit):
        gb.tick()
        if label in line(gb):
            return frame
    raise AssertionError((label, line(gb)))


def recovery(rom, action):
    with race(rom) as gb:
        gb.button_press("a")
        gb.button_press("left")
        wait_for(gb, "HOLD B", 120)
        gb.button_release("left")
        if action == "tap A":
            gb.button_release("a")
            for i in range(110):
                if i % 6 == 1:
                    gb.button("a", delay=2)
                gb.tick()
                if "LAP 1/2" in line(gb):
                    return i
            raise AssertionError(line(gb))
        if action == "hold B":
            gb.button_press("b")
        return wait_for(gb, "LAP 1/2", 110)


def traffic(rom):
    with race(rom, rivals=True) as gb:
        gb.button_press("b")
        # The first hard contact can now leave either or both riders upright.
        # Even with a crash and recovery, holding B must lead to a cutout.
        wait_for(gb, "ENGINE COOLING", 410)
        gb.button_release("b")
        press(gb, "start")
        frozen = line(gb, 0x9800 + 13*32)
        assert "TIME" in frozen, frozen
        gb.tick(600, False, False)
        assert frozen == line(gb, 0x9800 + 13*32)
        press(gb, "start")
        assert "ENGINE COOLING" in line(gb)
        gb.button_press("a")
        wait_for(gb, "LAP 1/2", 120)
        gb.tick(100)
        assert "64 KMH" in line(gb), line(gb)


def lap_cutout(rom):
    with race(rom) as gb:
        # Time turbo so the rider rolls across halfway during engine cutout.
        gb.button_press("a")
        gb.tick(760)
        gb.button_press("b")
        wait_for(gb, "ENGINE COOLING", 220)
        gb.button_release("b")
        wait_for(gb, "FINAL LAP", 165)
        split = line(gb).split()[-1]
        assert split.startswith("0:16."), split
        wait_for(gb, "LAP 2/2", 95)
        gb.tick(1150)
        assert "CUSTOM" in line(gb, 0x9800)
        assert split in line(gb, 0x9800 + 11*32)


def throttle(rom):
    with race(rom) as gb:
        def speed(frames, target):
            # Check every displayed speed for overshoot or unexpected braking.
            trace = [int(line(gb).split()[-2])]
            for _ in range(frames):
                gb.tick()
                trace.append(int(line(gb).split()[-2]))
            assert trace == sorted(trace, reverse=target < trace[0]), trace
            assert trace[-5:] == [target] * 5, trace

        start = gb.get_sprite(0).y
        gb.button_press("a")
        speed(80, 64)
        gb.button_press("b")
        gb.button("up", delay=4)
        speed(40, 104)
        assert gb.get_sprite(0).y == start - 16
        gb.button_release("b")  # A stays down.
        speed(56, 64)
        gb.button_release("a")
        speed(78, 0)
        gb.button_press("b")  # Turbo alone from a complete stop.
        gb.button("down", delay=4)
        speed(72, 104)
        assert gb.get_sprite(0).y == start
        gb.button_release("b")
        speed(125, 0)


def long_idle(rom):
    with race(rom) as gb:
        # The ten-minute display limit must never lock the drivetrain.
        gb.tick(36100, False, False)
        gb.button_press("a")
        gb.tick(128)
        assert "64 KMH" in line(gb), line(gb)
        gb.button_release("a")
        gb.button("b", delay=84)
        gb.tick(244)
        assert "00 KMH" in line(gb), line(gb)


def slow_split(rom):
    with race(rom, ramp=True) as gb:
        lane_three = gb.get_sprite(0).y
        gb.button("up", delay=4)
        # Let the slower lane change settle before using lane two as the baseline.
        gb.tick(32)
        initial = gb.get_sprite(0).y
        assert initial == lane_three - 16
        gb.button("a", delay=53)
        heights = []
        for _ in range(160):
            gb.tick()
            heights.append(gb.get_sprite(0).y)
        assert initial - min(heights) == 24 and heights[-1] == initial
        assert max(b-a for a, b in zip(heights, heights[1:])) <= 4


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / "build/RetroMoto.gbc").read_bytes()
    slow, tapped, fast = (recovery(rom, action) for action in ("hold A", "tap A", "hold B"))
    assert 0 < fast < slow and 0 < tapped < slow, (slow, tapped, fast)
    print("Wheelie crash recovery in frames (hold A, tap A, hold B)", slow, tapped, fast)
    for check in (throttle, traffic, slow_split, lap_cutout, long_idle):
        check(rom)
        print(check.__name__, "passed")
