"""Check rear-wheel recoveries on Sunspoke with unmodified PyBoy inputs.

Run python tests/landings.py [build/RetroMoto.gbc]. Vary menu dwell only.
Each boot uses a fresh in-memory cartridge, with no state restoration or saves.
"""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]
CRASH, SAVE, CLEAN = "TAP A OR HOLD B!", "HARD LANDING!", "CLEAN LANDING"


def press(game, *keys):
    for key in keys:
        game.button(key, delay=4)
        game.tick(18)


def status(game):
    return "".join(chr(t-160) if t >= 192 else " "
                   for t in game.memory[0x9C40:0x9C54]).strip()


def jump(game, lean):
    game.button_press("a")
    game.tick(188, False, False)  # Skip drawing the grid and run-up.
    flight = []
    for _ in range(120):
        game.tick()
        # Shadow sprites replace dust only while the rider is airborne.
        if (game.get_sprite(9).tile_identifier, game.get_sprite(10).tile_identifier) == (108, 109):
            if not flight:
                assert "64 KMH" in status(game), status(game)
                if lean:
                    game.button(lean, delay=16)
            rider = game.get_sprite(0)
            flight.append((rider.y, rider.tile_identifier // 9))
        elif flight:
            # Left must have been released before touchdown. A wheelie on
            # the ground cannot produce the result measured on this frame.
            assert len(flight) > 20, flight
            pose = flight[-1][1]
            assert pose in {"left": (6,), "right": (7,), None: (0, 1)}[lean], flight
            game.button_release("a")
            return status(game), tuple(flight)
    raise AssertionError(("First kicker not found", status(game)))


def check(rom):
    fresh, retries = Counter(), Counter()
    reference = None
    for delay in range(1, 25):
        game = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
        game.set_emulation_speed(0)
        try:
            game.tick(180, False, False)
            press(game, "start")
            game.tick(delay)
            press(game, "start")
            result, flight = jump(game, "left")
            reference = reference or flight
            assert flight == reference, ("Flight changed", delay, flight)
            fresh[result] += 1

            if delay <= 16:
                game.tick(6)
                press(game, "start", "down", "a")  # Pause and restart.
                lean = "left" if delay <= 8 else "right" if delay <= 12 else None
                result, flight = jump(game, lean)
                if lean == "left":
                    assert flight == reference, flight
                    retries[result] += 1
                else:
                    assert result == (CRASH if lean else CLEAN), (lean, result)
        finally:
            game.stop(save=False)

    print("Identical nose-up flights of", len(reference), "frames")
    print("Fresh boots", dict(fresh), "restarts", dict(retries))
    print("All four nose-down crashes and four neutral clean landings passed.")
    assert set(retries) <= {CRASH, SAVE}, retries
    assert set(fresh) == {CRASH, SAVE}, fresh


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / "build/RetroMoto.gbc").read_bytes()
    print("ROM SHA256", sha256(rom).hexdigest())
    check(rom)
