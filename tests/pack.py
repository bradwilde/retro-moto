"""Exercise slipstreaming and race standings with real buttons and isolated saves."""
from pathlib import Path
import sys

from PIL import Image

from courses import RaceTest
from edge import ROOT, line, press, race, wait_for

PLACES = ("1ST", "2ND", "3RD", "4TH")


def position(hud):
    assert hud[:4] in ("1/4 ", "2/4 ", "3/4 ", "4/4 "), hud
    return int(hud[0])


def road(gb):
    # The road moves at the bike's actual speed even when a notice hides KMH.
    # Read a scanline below the split with the slower scrolling skyline.
    return gb.screen.tilemap_position_list[81][0]


def check_grid(gb):
    # Each upright rider has nine sprites. The first tile is 0 or 9 for
    # the two spoke positions. Their next two tiles contain the helmets.
    bikes = {}
    helmets = set()
    for i in range(32):
        sprite = gb.get_sprite(i)
        if sprite.y > 0 and sprite.tile_identifier in (0, 9):
            bikes[sprite.attr_palette_number] = sprite.x
            helmets.add(tuple(gb.get_sprite(i+j).tile_identifier for j in (1, 2)))
    assert set(bikes) == {0, 1, 2, 3} and len(helmets) == 4, (bikes, helmets)
    assert position(line(gb)) == 1 + sum(x > bikes[0] for x in bikes.values()), bikes


def slipstream(rom):
    for pull_out in (False, True):
        with race(rom, rivals=True) as gb:
            assert position(line(gb)) == 4
            gb.button_press("a")
            gb.button("b", delay=65)
            build = wait_for(gb, "DRAFT", 110)
            assert "READY" not in line(gb)
            charge = wait_for(gb, "DRAFT READY", 36) + 1
            # The 24 logic ticks can span additional display frames when
            # the game also updates the dashboard and scrolling tiles.
            assert 23 <= charge <= 34, (build, charge)
            if pull_out:
                gb.button("down", delay=4)
                wait_for(gb, "SLINGSHOT!", 26)
            # Compare 30 frames of motion with and without the pass. Both
            # runs have long since released B, and there are no speed pads.
            start = road(gb)
            for _ in range(30):
                gb.tick()
                if not pull_out:
                    assert "SLINGSHOT" not in line(gb)
            travel = (road(gb) - start) % 256
            if pull_out:
                assert travel >= 85, travel
                assert position(line(gb)) < 4
                gb.tick(64)
                assert "SLINGSHOT" not in line(gb)
                print("Draft built, held and released. Road pixels in 30 frames", control, travel)
            else:
                control = travel
                assert control <= 74, control
    with race(rom) as gb:
        gb.button_press("a")
        gb.button("b", delay=65)
        for f in range(180):
            if f == 105:
                gb.button("down", delay=4)
            gb.tick()
            hud = line(gb)
            assert "LAP 1/2" in hud and "/4" not in hud and "DRAFT" not in hud, hud
        assert "64 KMH" in hud, hud
        print("Solo control had no race position, slipstream or bonus.")


def sunspoke(rom):
    """Pass the leader on the standard course after the first cooler."""
    game = RaceTest(rom)
    gb = game.gb
    try:
        press(gb, "start", "a", "down", "a", "a")
        gb.tick(80)
        gb.button_press("a")
        gb.button("b", delay=67)  # Release B about half a second after GO.
        frames = []
        ready = None
        ranks = []
        for f in range(394):
            gb.tick()
            hud = line(gb)
            if ready is None and "DRAFT READY" in hud:
                ready = f
            if ready is not None and f == ready + 12:
                gb.button("down", delay=4)
            if f > 135 and f % 2 == 0:
                frames.append(gb.screen.image.convert("RGB").resize((480, 432), Image.Resampling.NEAREST))
                if not ranks or ranks[-1] != position(hud):
                    ranks.append(position(hud))
            if ready is not None and f == ready + 25:
                assert "SLINGSHOT!" in hud, hud
        assert ready is not None and ranks[:4] == [4, 3, 2, 1], (ready, ranks)
        print("Sunspoke Open, first jump through the slingshot", ranks)
        frames[0].save(ROOT / "design/sunspoke.gif", save_all=True, append_images=frames[1:],
                       duration=[60 if i % 3 == 0 else 70 for i in range(len(frames))],
                       loop=0, disposal=1)
    finally:
        gb.stop(save=False)


def early_exit(rom):
    with race(rom, rivals=True) as gb:
        gb.button_press("a")
        gb.button("b", delay=65)
        wait_for(gb, "DRAFT", 110)
        gb.button("down", delay=4)
        for _ in range(45):
            gb.tick()
            assert "SLINGSHOT" not in line(gb), line(gb)
        assert "DRAFT" not in line(gb), line(gb)
        gb.button_release("a")
        press(gb, "start", "down", "a")
        assert position(line(gb)) == 3 and "READY" in line(gb), line(gb)
        check_grid(gb)
        print("Early exit canceled drafting and restart reset the order.")


def standings(rom, cup=False, delay=0):
    game = RaceTest(rom)
    gb = game.gb
    try:
        press(gb, "start", "a", *(["down"] * (2 if cup else 1)), "a", "a")
        assert position(line(gb)) == 3 and "READY" in line(gb), line(gb)
        check_grid(gb)
        gb.tick(105 + delay)
        gb.button_press("a")
        places = set()
        for f in range(5000):
            if "SUNSPOKE" in game.row(0):
                break
            if f % 150 == 0:
                gb.button("b", delay=72)
            hud = line(gb)
            if "/4" in hud:
                last = position(hud)
                places.add(last)
            gb.tick()
        else:
            raise AssertionError("Rider never finished")
        gb.tick(40)
        result = game.row(6 if cup else 7)
        medal = game.row(7 if cup else 8)
        assert result == PLACES[last - 1] + " PLACE", (last, result)
        if delay:
            # The delayed rider still qualifies but the pack beats them.
            # A time medal must never be mistaken for the finish order.
            assert last == 4 and "SILVER" in medal, (last, medal)
        else:
            assert len(places) >= 2 and last == 1, (places, last)
            assert "GOLD" in medal, medal
        if not cup:
            if last == 1:
                game.expect(6, "YOU WIN!")
            else:
                assert game.row(6) in ("JET WINS", "VEX WINS", "MOSS WINS"), game.row(6)
        print("Cup" if cup else "Rival Race", sorted(places), result, medal)
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/RetroMoto.gbc").read_bytes()
    slipstream(rom)
    sunspoke(rom)
    early_exit(rom)
    standings(rom)
    standings(rom, delay=300)
    standings(rom, cup=True)
