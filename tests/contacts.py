"""Challenge rivals on a flat custom course with ordinary controller inputs."""
from collections import Counter
from pathlib import Path
import sys

from edge import ROOT, line, press, race, wait_for

BUMP, RIVAL, PLAYER = "BUMP!", "RIVAL DOWN!", "TAP A OR HOLD B!"


def contact(gb, limit):
    """Check the HUD against the displayed rider poses, including who fell."""
    for frame in range(limit):
        gb.tick()
        message = line(gb)[4:].strip()
        if message not in (BUMP, RIVAL, PLAYER):
            continue
        # Pose 8 is the fallen bike. Each rider comprises nine consecutive
        # tiles. The first sprite belongs to the player.
        fallen = [i for i in range(40) if gb.get_sprite(i).tile_identifier == 8 * 9
                  and gb.get_sprite(i).y > 0]
        if message == RIVAL:
            assert len(fallen) == 1 and fallen[0] > 0, (message, fallen)
        else:
            assert fallen == ([0] if message == PLAYER else []), (message, fallen)
        return frame, message
    raise AssertionError(("No contact", line(gb)))


def sideswipe(rom):
    # Measure Jet's lead on screen instead of timing the move from the
    # countdown. Moving up here brings the bikes level as their lanes meet.
    with race(rom, rivals=True) as gb:
        gb.button_press("b")
        for _ in range(125):
            gb.tick()
            if jet_gap(gb) <= 26:
                break
        else:
            raise AssertionError("Jet never came into passing range")
        gb.button("up", delay=4)
        _, outcome = contact(gb, 35)
        assert outcome == BUMP, outcome
        # Within six pixels the bikes are side by side. Even a hard front
        # wheel strike can randomly show BUMP, so also verify the geometry.
        assert abs(jet_gap(gb)) < 7, jet_gap(gb)
        # A single scrape must not turn into repeated hits as we pass.
        cleared = False
        for _ in range(50):
            gb.tick()
            hud = line(gb)
            if BUMP not in hud:
                cleared = True
            if cleared:
                assert "LAP 1/2" in hud, hud
        assert cleared and "104 KMH" in line(gb), line(gb)
        print("Side contact, uninterrupted pass and return to full turbo passed.")


def jet_gap(gb):
    for index in range(9, 32):
        sprite = gb.get_sprite(index)
        if sprite.y > 0 and sprite.attr_palette_number == 1:
            return sprite.x - gb.get_sprite(0).x
    raise AssertionError("Jet missing from the pack")


def impacts(rom, rear=False):
    outcomes = Counter()
    frames = set()
    for delay in range(1, 25):
        with race(rom, rivals=True) as gb:
            # Change only the length of a pause. Every approach starts from
            # the same relative positions at the same speed on a fresh boot.
            press(gb, "start")
            gb.tick(delay)
            press(gb, "start")
            if rear:
                # Pass in lane four, release turbo and return to lane three
                # ahead of the rival, who catches up and clips our rear tire.
                gb.button("down", delay=4)
                gb.button_press("b")
                wait_for(gb, "1/4 ", 200)
                gb.tick(12)  # Clear the last rider before coasting.
                gb.button_release("b")
                gb.tick(10)
                gb.button("up", delay=4)
            else:
                gb.button_press("b")
            frame, outcome = contact(gb, 140)
            frames.add(frame)
            outcomes[outcome] += 1
    print("Rival hits player" if rear else "Player hits rival", dict(outcomes))
    assert len(frames) == 1, frames
    expected = {BUMP, RIVAL} if rear else {BUMP, RIVAL, PLAYER}
    assert set(outcomes) == expected, outcomes


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/RetroMoto.gbc").read_bytes()
    sideswipe(rom)
    impacts(rom)
    impacts(rom, rear=True)
