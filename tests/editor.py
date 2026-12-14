"""Exercise editor boundaries, migration and recovery on isolated cartridges.

Run python tests/editor.py [current.gbc] [legacy.gbc] with PyBoy 2.x.
The optional old ROM creates an authentic lane-specific custom record.
Save corruption tests mutate only byte copies of a test battery in memory.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from persistence import boot, change_audio, column, editor, expect, expect_audio, press

ROOT = Path(__file__).resolve().parents[1]
SPLIT = [9, 9, 0, 0]
EMPTY = [0] * 4


def fresh():
    return BytesIO(bytes(32768))


def power_off(gb, battery):
    battery.seek(0)
    gb.stop(ram_file=battery)


def brush_test(rom):
    battery = fresh()
    gb = boot(rom, battery)
    try:
        editor(gb)
        for name in ("TABLE", "MUD", "COOLER", "BUMPS", "LOOP PAD", "WHOOPS", "SPLIT"):
            press(gb, "select")
            expect(gb, 12, name)
        expect(gb, 9, "TOP TWO")
        press(gb, "a", "select")
        column(gb, 1, SPLIT)
        expect(gb, 12, "KICKER")
        expect(gb, 12, "SPLIT", 11)
        press(gb, "down")
        expect(gb, 2, "LANE 4")
        expect(gb, 12, "SPLIT", 11)
        press(gb, "down", "up", "right", "a", "left")
        expect(gb, 2, "LANE 4  PART 01")
        expect(gb, 12, "SPLIT", 11)
        press(gb, "b")
        expect(gb, 12, "FLAT", 11)
        column(gb, 1, EMPTY)
        column(gb, 2, [1]*4)
        press(gb, *(["select"]*7), "a", "right", "a")
        column(gb, 1, SPLIT)
        column(gb, 2, SPLIT)
        press(gb, "select", "select", "select", "a")
        column(gb, 1, SPLIT)
        column(gb, 2, [0, 0, 0, 3])
        press(gb, "left", "up", "start", "b")
        expect(gb, 12, "SPLIT", 11)
        press(gb, "start", "down", "down", "a")
    finally:
        power_off(gb, battery)
    gb = boot(rom, battery)
    try:
        editor(gb)
        column(gb, 1, SPLIT)
        expect(gb, 12, "SPLIT", 11)
        column(gb, 2, [0, 0, 0, 3])
    finally:
        gb.stop(save=False)
    print("Brush cycle, lower-lane split preview, replacement, erase and reboot passed.")


def page_test(rom):
    gb = boot(rom, fresh())
    try:
        editor(gb)
        press(gb, "left", "a", "right")
        expect(gb, 2, "LANE 3  PART 01")
        column(gb, 1, EMPTY)
        # Paint a single lane across the page boundary with held buttons.
        press(gb, *(["right"]*13), "select", "select")
        expect(gb, 2, "PART 14")
        gb.button_press("a")
        gb.tick(4)
        gb.button_press("right")
        gb.tick(24)
        gb.button_release("right")
        gb.button_release("a")
        gb.tick(12)
        expect(gb, 2, "PART 17")
        mud = [0, 0, 3, 0]
        column(gb, 16, mud)
        column(gb, 17, mud)
        column(gb, 18, EMPTY)
        column(gb, 30, [1]*4)
        press(gb, "left", "b", "left")
        column(gb, 13, EMPTY)
        column(gb, 14, mud)
        column(gb, 15, mud)
        press(gb, "right")
        column(gb, 16, EMPTY)
        column(gb, 17, mud)
    finally:
        gb.stop(save=False)
    print("Column wrap and held painting across both pages passed.")


def recovery_test(rom):
    battery = fresh()
    gb = boot(rom, battery)
    try:
        # Canceled previews and unchanged confirmations must not advance
        # the serial. Exactly 256 changed settings should wrap it to zero.
        press(gb, "up", "a", "down", "right", "b", "down", "a")
        expect(gb, 13, "MUSIC + FX")
        for _ in range(254):
            press(gb, "down", "right", "a")
        expect(gb, 13, "SOUND OFF")
        press(gb, "b", "down")
        change_audio(gb, "MUSIC + FX")
        change_audio(gb, "FX ONLY")
    finally:
        power_off(gb, battery)
    gb = boot(rom, battery)
    try:
        expect_audio(gb, "FX ONLY")
        change_audio(gb, "SOUND OFF")
    finally:
        power_off(gb, battery)
    # SRAM bank 3, cartridge address AC00. After serial rollover,
    # the second of the two 180-byte records contains the latest save.
    a, b = 0x6C00, 0x6CB4
    data = battery.getvalue()
    assert data[a+2] == 0 and data[b+2] == 1
    for offsets, expected in (([], "SOUND OFF"), ([b], "FX ONLY"),
                              ([b+55], "FX ONLY"), ([a, b], "MUSIC + FX")):
        copy = bytearray(data)
        for off in offsets:
            copy[off] ^= 1
        gb = boot(rom, BytesIO(copy))
        try:
            expect_audio(gb, expected)
        finally:
            gb.stop(save=False)
    print("Serial wrap, missing commit, corrupt checksum and both slots invalid passed.")


def record_test(rom, source, legacy):
    battery = fresh()
    gb = boot(source, battery, legacy=legacy)
    try:
        editor(gb)
        press(gb, "a", "start", "a")
        gb.button_press("a")
        gb.tick(3600)
        gb.button_release("a")
        gb.tick(30)
        expect(gb, 0, "CUSTOM")
        press(gb, "b", "start")
        expect(gb, 12, "0:", 11)
    finally:
        power_off(gb, battery)
    gb = boot(rom, battery)
    try:
        editor(gb)
        column(gb, 1, [1]*4)
        press(gb, "a", "start")  # Same paint must preserve a valid personal best.
        expect(gb, 12, "-:--.--" if legacy else "0:", 11)
        press(gb, "b", "select", "a", "start")
        expect(gb, 12, "-:--.--", 11)
    finally:
        gb.stop(save=False)
    print("Changed legacy record cleared." if legacy else "Same paint kept PB, different paint cleared PB.")


if __name__ == "__main__":
    rom = (Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"build/RetroMoto.gbc").read_bytes()
    print("ROM SHA256", sha256(rom).hexdigest())
    page_test(rom)
    recovery_test(rom)
    record_test(rom, rom, False)
    brush_test(rom)
    if len(sys.argv)>2:
        record_test(rom, Path(sys.argv[2]).read_bytes(), True)
