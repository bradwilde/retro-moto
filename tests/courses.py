"""Play full Retro Moto races through PyBoy buttons with no on-disk save.

Usage: python tests/courses.py [build/RetroMoto.gbc]
Requires PyBoy 2.x and Pillow. Only the displayed text tiles are read for
assertions. No save states, RAM edits or debugger inputs are used.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageDraw
from pyboy import PyBoy

HERE = Path(__file__).resolve().parent
VENUES = ('SUNSPOKE', 'PINECREST', 'NEON PIER', 'EMBER PASS', 'SKYWAY')


class RaceTest:
    def __init__(self, rom):
        self.gb = PyBoy(BytesIO(rom), window='null', sound_emulated=False)
        self.gb.set_emulation_speed(0)
        self.results = []
        self.gb.tick(180)

    def row(self, y):
        # The menu font occupies BG tile IDs 192..255. Drop the bank bit.
        chars = [(self.gb.tilemap_background[x, y] - 160) & 255 for x in range(20)]
        return ''.join(chr(c) if 32 <= c < 96 else ' ' for c in chars).strip()

    def expect(self, y, label):
        assert label in self.row(y), (self.gb.frame_count, label, self.row(y))

    def overview(self, title, first, labels, selected):
        self.expect(0, title)
        for i, label in enumerate(labels):
            row = self.row(first + i * 2)
            assert label in row and ('>' in row) == (i == selected), (title, label, row)

    def home(self, selected=0):
        self.overview('RETRO MOTO', 8, ('RACE', 'TRACK BUILDER', 'RIDER GUIDE'), selected)

    def modes(self, selected=0):
        self.overview('RACE', 7, ('TIME TRIAL', 'RIVAL RACE', 'MOTO CUP', 'TWO PLAYER'), selected)

    def key(self, key='a'):
        self.gb.button(key, delay=3)
        self.gb.tick(18)

    def photo(self, name):
        self.results.append((name, self.gb.screen.image.convert('RGB').copy()))

    def race(self, label, venue, turbo=True, lane=None):
        self.key()
        self.gb.tick(105)
        self.gb.button_press('a')
        # Start in lane three. Pulse B for 72 frames, cool for 78 frames.
        # Check frequently to avoid a fresh B press on a result screen.
        for frame in range(0, 6000, 6):
            if venue in self.row(0):
                break
            if lane and frame == 24:
                self.gb.button(lane, delay=4)
            if turbo and frame % 150 == 0:
                self.gb.button('b', delay=72)
            self.gb.tick(6)
        else:
            raise AssertionError((label, 'race timed out', self.row(0)))
        self.gb.button_release('a')
        self.gb.tick(84)
        self.expect(0, venue)
        self.photo(label)
        # Standalone Rival Race reserves an extra row for the winner.
        offset = int("PLACE" in self.row(7))
        print(f'{label:18}', self.row(7), self.row(9+offset), self.row(10+offset))
        if 'WINS' not in self.row(7) and 'DRAW' not in self.row(7):
            self.expect(11+offset, 'LAP 1')
            self.expect(12+offset, 'LAP 2')
        return self.row(9+offset).split()[-1]

    def play(self):
        self.key('start')
        self.home()
        self.key()
        self.modes()
        self.key()
        for series in ('OPEN', 'PRO'):
            if series == 'PRO':
                self.key('down')
                self.key('right')
            for i, venue in enumerate(VENUES):
                if i:
                    self.key('right')
                self.expect(0, 'TIME TRIAL')
                self.expect(7, venue)
                self.expect(9, series)
                result = self.race(f'{series} {venue}', venue)
                self.key('b')
                self.expect(12, result)
        self.key('b')
        self.modes()
        self.key('down')
        self.key('down')
        self.key()
        self.expect(9, 'OPEN CUP')
        for venue in VENUES:
            self.race('CUP '+venue, venue)
            self.expect(16, 'NEXT')
        self.key()
        self.expect(0, 'CUP COMPLETE')
        self.expect(9, '5 ROUNDS CLEARED')
        self.photo('CUP COMPLETE')
        print('Cup',self.row(7),self.row(11))
        self.key()
        self.modes(2)
        self.key('down')
        self.key()
        self.expect(0, 'TWO PLAYER')
        first = self.race('PLAYER ONE', VENUES[0], turbo=False)
        self.expect(16, 'PASS TO PLAYER 2')
        self.key()
        self.expect(8, 'PASS TO PLAYER 2')
        self.expect(11, first)
        self.photo('HANDOFF')
        self.race('PLAYER TWO', VENUES[0])
        self.expect(9, first)
        self.expect(7, 'PLAYER 2 WINS')
        assert self.row(10).split()[-1] < first
        self.key('b')
        self.expect(0, 'TWO PLAYER')

        self.key('b')
        self.modes(3)
        self.key('up')
        self.key('up')
        self.key()
        self.expect(0, 'RIVAL RACE')
        self.race('RIVAL SUNSPOKE', VENUES[0])
        self.key('b')
        self.expect(0, 'RIVAL RACE')

    def sheet(self, digest):
        image = Image.new('RGB', (5*166+6, 4*164+24), '#10182a')
        pen = ImageDraw.Draw(image)
        for i, (label, frame) in enumerate(self.results):
            x, y = 6+166*(i%5), 3+164*(i//5)
            pen.text((x,y),label,fill='#69eed5')
            image.paste(frame,(x,y+15))
        pen.text((6,660),'ROM SHA256  '+digest,fill='#f8f8ff')
        image.save(HERE/'runs.png')


def main():
    rom = (Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'build/RetroMoto.gbc').read_bytes()
    digest = sha256(rom).hexdigest()
    print('ROM SHA256', digest)
    game = RaceTest(rom)
    try:
        game.play()
        game.sheet(digest)
    finally:
        game.gb.stop(save=False)


if __name__ == '__main__':
    main()
