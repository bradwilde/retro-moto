"""Play through the editor, race and audio settings, then power-cycle PyBoy.

Run with a Python interpreter containing PyBoy. Optionally pass the current
ROM path and then the path of an older ROM with lane-specific ramps. A second
ROM enables a migration test. No save or state files are read or written.
"""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from pyboy import PyBoy


def press(gb, *buttons):
    for button in buttons:
        gb.button(button, delay=4)
        gb.tick(17)


def menu_row(gb, y):
    # Menu text uses uppercase ASCII with a 160-tile offset in the BG map.
    # Reading the displayed rows keeps this independent of WRAM symbols.
    row = 0x9800 + y * 32
    return "".join(chr(t - 160) if t >= 192 else " " for t in gb.memory[row : row + 20])


def expect(gb, y, label, x=0):
    text = menu_row(gb, y)
    assert label in text[x:], f"Row {y}, expected {label!r}, saw {text!r}"


def expect_audio(gb, label):
    """Read the saved setting without cycling it. Start and end on Race."""
    assert label not in menu_row(gb, 16), menu_row(gb, 16)
    press(gb, "up", "a")
    expect(gb, 0, "RIDER GUIDE")
    expect(gb, 13, label)
    press(gb, "b", "down")
    expect(gb, 0, "RETRO MOTO")


def change_audio(gb, label, *, from_builder=False):
    """Advance sound by one option and return to the original home selection."""
    footer = menu_row(gb, 16)
    press(gb, "down" if from_builder else "up", "a", "down", "right")
    expect(gb, 13, label)
    press(gb, "a")
    expect(gb, 13, label)
    press(gb, "b", "up" if from_builder else "down")
    expect(gb, 0, "RETRO MOTO")
    assert menu_row(gb, 16) == footer, menu_row(gb, 16)


def guide_audio(rom):
    """Select is inert. Only confirmed changes in Rider Guide survive reboot."""
    battery = BytesIO(bytes(32768))
    gb = boot(rom, battery)
    try:
        footer = menu_row(gb, 16)
        press(gb, "select")
        assert menu_row(gb, 16) == footer
        press(gb, "up", "a")
        expect(gb, 0, "RIDER GUIDE")
        expect(gb, 13, "MUSIC + FX")
        press(gb, "select")
        expect(gb, 13, "MUSIC + FX")
        press(gb, "down", "right", "select")
        expect(gb, 13, "FX ONLY")
        press(gb, "b")
        expect(gb, 13, "MUSIC + FX")
        press(gb, "down", "left")
        expect(gb, 13, "SOUND OFF")
        press(gb, "a")
        expect(gb, 13, "SOUND OFF")
        gb.tick(100)
        expect(gb, 13, "SOUND OFF")
        press(gb, "down", "right")
        expect(gb, 13, "MUSIC + FX")
        press(gb, "b")
        expect(gb, 13, "SOUND OFF")
    finally:
        battery.seek(0)
        gb.stop(ram_file=battery)
    gb = boot(rom, battery)
    try:
        expect_audio(gb, "SOUND OFF")
        print("Select ignored, guide preview, cancel, save and cold boot passed.")
    finally:
        gb.stop(save=False)


def boot(rom, battery, legacy=False):
    battery.seek(0)
    gb = PyBoy(BytesIO(rom), ram_file=battery, window="null", sound_emulated=False)
    gb.set_emulation_speed(0)
    gb.tick(180)
    press(gb, "start")
    expect(gb, 0, "POCKET MOTO" if legacy else "RETRO MOTO")
    return gb


def editor(gb):
    press(gb, "up", "up", "a")
    expect(gb, 0, "TRACK BUILDER")
    expect(gb, 2, "LANE 3  PART 01/30")


def column(gb, part, expected):
    # Each displayed grid tile ID is the terrain type for one lane.
    x = 3 + (part - 1) % 15
    current = [gb.memory[0x9800 + row * 32 + x] for row in range(4, 8)]
    assert current == expected, f"Part {part}: expected {expected}, saw {current}"


def legacy_battery(legacy):
    battery = BytesIO(bytes(32768))
    gb = boot(legacy, battery, legacy=True)
    try:
        editor(gb)
        press(gb, "a", "up", "select", "a")
        column(gb, 1, [0, 2, 1, 0])
        press(gb, "right", "select", "a", "down", "down", "right", "a")
        press(gb, "left", "select", "select", "select", "select", "a")
        column(gb, 2, [0, 3, 0, 1])
        column(gb, 3, [0, 0, 0, 3])
        press(gb, "start", "down", "down", "a")
        expect(gb, 0, "POCKET MOTO")
    finally:
        battery.seek(0)
        gb.stop(ram_file=battery)
    return battery


def migration(rom, legacy):
    gb = boot(rom, legacy_battery(legacy))
    try:
        editor(gb)
        column(gb, 1, [2] * 4)
        column(gb, 2, [1] * 4)
        column(gb, 3, [0, 0, 0, 3])
        print("Legacy ramps widened from the first jump in each column. Mud stayed local.")
    finally:
        gb.stop(save=False)


def run(rom):
    print(f"ROM SHA-256 {sha256(rom).hexdigest()}")
    battery = BytesIO(bytes(32768))
    gb = boot(rom, battery)
    try:
        expect_audio(gb, "MUSIC + FX")
        editor(gb)
        expect(gb, 12, "FLAT", 11)
        expect(gb, 9, "4 LANES")
        press(gb, "a")
        column(gb, 1, [1] * 4)
        press(gb, "right", "select", "a")
        expect(gb, 12, "TABLE", 11)
        column(gb, 2, [2] * 4)
        press(gb, "select", "a")
        expect(gb, 9, "1 LANE")
        expect(gb, 12, "MUD", 11)
        column(gb, 2, [0, 0, 3, 0])
        press(gb, "up", "select", "select", "a")
        expect(gb, 12, "BUMPS", 11)
        column(gb, 2, [0, 5, 3, 0])
        press(gb, "select", "select", "select", "select", "select", "a")
        column(gb, 2, [2] * 4)
        press(gb, "b")
        column(gb, 2, [0] * 4)
        press(gb, "a", "left", "left", "select", "a")
        expect(gb, 2, "LANE 2  PART 30/30")
        expect(gb, 12, "MUD", 11)
        column(gb, 30, [0, 3, 0, 0])
        print("Full-width jumps, clearing, and independent lane painting passed.")
        press(gb, "start", "down")
        expect(gb, 6, "> TEST RIVALS")
        press(gb, "a")
        gb.tick(150)
        gb.button("a", delay=60)
        gb.tick(70)
        press(gb, "start")
        expect(gb, 0, "PAUSED")
        expect(gb, 3, "CUSTOM")
        press(gb, "up", "a")
        expect(gb, 12, "MUD", 11)
        print("Custom rival race, pause, and exit to editor passed.")

        # A second edit must survive the explicit Save + Exit path.
        press(gb, "right", "down", "right", "b")
        expect(gb, 12, "FLAT", 11)
        column(gb, 2, [0] * 4)
        press(gb, "select", "select", "select", "a")
        expect(gb, 12, "LOOP PAD", 11)
        press(gb, "right", "select", "a", "right", "a")
        expect(gb, 9, "4 LANES")
        expect(gb, 12, "WHOOPS", 11)
        column(gb, 3, [8] * 4)
        column(gb, 4, [8] * 4)
        press(gb, "b")
        column(gb, 3, [8] * 4)
        column(gb, 4, [0] * 4)
        press(gb, "a", "select", "right", "a")
        expect(gb, 12, "SPLIT")
        column(gb, 5, [9, 9, 0, 0])
        press(gb, "b")
        column(gb, 5, [0, 0, 0, 0])
        press(gb, "a", "select")
        expect(gb, 12, "KICKER")
        column(gb, 4, [8] * 4)
        press(gb, "start", "down")
        expect(gb, 8, "> SAVE + EXIT")
        press(gb, "a")
        expect(gb, 0, "RETRO MOTO")
        expect(gb, 10, ">")
        change_audio(gb, "FX ONLY", from_builder=True)
        # Return to Track Builder after changing sound in Rider Guide.
        press(gb, "a")
        expect(gb, 0, "TRACK BUILDER")
        print("Erase, repaint, save, and audio toggle passed.")
    finally:
        battery.seek(0)
        gb.stop(ram_file=battery)

    # Boot a new emulator, without state restoration or memory injection.
    assert len(battery.getvalue()) == 32768
    gb = boot(rom, battery)
    try:
        expect_audio(gb, "FX ONLY")
        editor(gb)
        expect(gb, 12, "KICKER", 11)
        column(gb, 1, [1] * 4)
        press(gb, "right")
        expect(gb, 12, "LOOP PAD", 11)
        column(gb, 2, [0, 0, 6, 0])
        column(gb, 3, [8] * 4)
        column(gb, 4, [8] * 4)
        column(gb, 5, [9, 9, 0, 0])
        press(gb, "right")
        expect(gb, 12, "WHOOPS", 11)
        press(gb, "left")
        print("Consecutive four-lane whoops survived the cold boot.")
        press(gb, "left", "up", "left")
        expect(gb, 2, "LANE 2  PART 30/30")
        expect(gb, 12, "MUD", 11)
        column(gb, 30, [0, 3, 0, 0])
        press(gb, "start")
        expect(gb, 6, "> TEST RIVALS")
        print("Fresh boot restored the track on both pages, rival preference and FX ONLY.")
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    default = Path(__file__).resolve().parents[1] / "build" / "RetroMoto.gbc"
    rom = (Path(sys.argv[1]) if len(sys.argv) > 1 else default).read_bytes()
    run(rom)
    guide_audio(rom)
    if len(sys.argv) > 2:
        migration(rom, Path(sys.argv[2]).read_bytes())
