"""PyBoy controller regression for menus, pausing, cup retries and records.

Run python tests/menus.py [build/RetroMoto.gbc]. No disk-backed save used.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from pyboy import PyBoy

from courses import RaceTest, VENUES


class Menus(RaceTest):
    def round_points(self):
        # The live place sits above the time medal. Cup points still
        # depend on the qualifying time, independently of who finished first.
        assert 'PLACE' in self.row(6), self.row(6)
        return {'BRONZE MEDAL': 1, 'SILVER MEDAL': 2, 'GOLD MEDAL': 3}[self.row(7)]

    def keys(self, *buttons):
        for button in buttons:
            self.key(button)

    def navigation(self):
        self.key('start')
        self.home()
        self.key('down')
        self.home(1)
        self.key('down')
        self.home(2)
        self.keys('down', 'a')
        for i, title in enumerate(('TIME TRIAL', 'RIVAL RACE', 'MOTO CUP', 'TWO PLAYER')):
            if i:
                self.key('down')
            self.modes(i)
            self.key()
            self.expect(0, title)
            self.key('b')
            self.modes(i)
        self.key('b')
        self.home()

        # Start on Race bypasses the mode and venue selectors.
        self.key('start')
        status = ''.join(chr(t - 160) for t in self.gb.memory[0x9c40:0x9c54] if t >= 192)
        assert 'READY' in status, status
        self.key('start')
        self.expect(0, 'PAUSED')
        self.expect(3, 'SUNSPOKE')
        self.keys('up', 'a')
        self.expect(0, 'TIME TRIAL')
        self.expect(7, 'SUNSPOKE')
        self.expect(9, 'OPEN')
        self.key('b')
        self.modes()
        self.key('b')
        self.home()
        print('Home, race modes, selection on return and quick start passed.')

    def menus(self):
        self.keys('up', 'a')
        self.expect(2, '01 / THROTTLE')
        self.key('left')
        self.expect(2, '05 / RIVALS')
        self.expect(4, 'JET')
        self.expect(8, 'VEX')
        self.expect(12, 'MOSS')
        self.keys('b', 'a')
        for page in ['01 / THROTTLE', '02 / BALANCE', '03 / RACE LINE', '04 / DASH', '05 / RIVALS']:
            self.expect(2, page)
            self.key()
        self.home(2)
        self.keys('b', 'start', 'a', 'a', 'left', 'up')
        self.expect(7, 'SKYWAY')
        self.expect(9, 'PRO')
        self.keys('right', 'select')
        self.expect(7, 'SUNSPOKE')
        self.expect(9, 'OPEN')
        self.expect(12, '-:--.--')
        self.keys('a', 'start')
        self.expect(0, 'PAUSED')
        self.expect(13, '0:00.00')
        self.key('b')
        self.gb.tick(180)
        self.key('start')
        self.expect(0, 'PAUSED')
        clock = self.row(13)
        self.gb.tick(360)
        self.expect(13, clock)
        self.keys('a', 'start')
        self.expect(0, 'PAUSED')
        resumed = self.row(13).split()[-1]
        assert clock.split()[-1] < resumed < '0:02.00', (clock, resumed)
        self.keys('down', 'a', 'start')
        self.expect(13, '0:00.00')
        self.keys('up', 'a')
        self.expect(0, 'TIME TRIAL')
        self.keys('b', 'down', 'down', 'a')
        print('Guide, selectors, pause, timed resume, restart and leave passed.')

    def cup(self):
        self.expect(9, 'OPEN CUP')
        self.key('right')
        self.expect(9, 'PRO CUP')
        self.key('left')
        opener = self.race('CUP OPENER', VENUES[0])
        self.expect(16, 'NEXT')
        points = self.round_points()
        self.key()
        # Lose the second round on purpose, then retry without losing round 1.
        self.gb.tick(2800)
        self.gb.button('a', delay=3300)
        self.gb.tick(3400)
        self.expect(0, VENUES[1])
        self.expect(7, 'NO MEDAL')
        self.expect(16, 'AGAIN')
        failed = self.row(9).split()[-1]
        for i in range(1, 5):
            result = self.race('CUP ROUND ' + str(i + 1), VENUES[i])
            self.expect(16, 'NEXT')
            if i == 1:
                assert result < failed
                self.expect(14, 'PERSONAL BEST')
            points += self.round_points()
        self.key()
        self.expect(0, 'CUP COMPLETE')
        self.expect(11, f'{points:02}/15')
        self.expect(13, '01')
        self.key()
        self.modes(2)
        print('Failed round, retry, cup points and trophy count passed.')
        return opener

    def pro_cup(self):
        self.keys('a', 'right')
        self.expect(9, 'PRO CUP')
        points = 0
        for i, venue in enumerate(VENUES):
            for lane in [None, 'down', 'up']:
                self.race('PRO ' + venue, venue, lane=lane)
                if 'NEXT' in self.row(16):
                    points += self.round_points()
                    break
                self.expect(7, 'NO MEDAL')
                self.expect(16, 'AGAIN')
            else:
                raise AssertionError('No qualifying route at ' + venue)
        self.key()
        self.expect(0, 'CUP COMPLETE')
        self.expect(11, f'{points:02}/15')
        self.expect(13, '02')
        self.key('b')
        self.modes(2)
        print('All five Pro Cup venues and two-Cup count passed.')

    def versus(self):
        self.keys('down', 'a')
        first = self.race('PLAYER 1', VENUES[0])
        self.expect(16, 'PASS TO PLAYER 2')
        self.key()
        self.expect(11, first)
        self.race('PLAYER 2', VENUES[0], turbo=False)
        self.expect(7, 'PLAYER 1 WINS')
        self.expect(9, first)
        self.key('b')
        self.expect(12, first)
        print('Pass-and-play win and slower second run preserving record passed.')
        self.race('TIE FIRST', VENUES[0])
        self.keys('a', 'a', 'start', 'down')
        self.race('TIE RESTART', VENUES[0])
        self.expect(7, 'DRAW')
        self.expect(9, first)
        self.expect(10, first)
        self.race('REMATCH', VENUES[0])
        self.expect(16, 'PASS TO PLAYER 2')
        self.keys('a', 'b')
        self.expect(0, 'TWO PLAYER')
        self.expect(12, first)
        print('Player-2 restart, draw, rematch and handoff cancellation passed.')
        return first


def main(rom):
    print('ROM SHA256', sha256(rom).hexdigest())
    game = Menus(rom)
    battery = BytesIO()
    try:
        game.navigation()
        game.menus()
        rivals = game.cup()
        game.pro_cup()
        solo = game.versus()
    finally:
        game.gb.stop(ram_file=battery)
    battery.seek(0)
    game.gb = PyBoy(BytesIO(rom), ram_file=battery, window='null', sound_emulated=False)
    game.gb.set_emulation_speed(0)
    try:
        game.gb.tick(180)
        game.keys('start', 'a', 'a')
        game.expect(12, solo)
        game.key('select')
        game.expect(12, '-:--.--')
        game.keys('b', 'down', 'a')
        game.expect(12, rivals)
        print('Solo and rival records restored in separate classes after a cold boot.')
    finally:
        game.gb.stop(save=False)


if __name__ == '__main__':
    default = Path(__file__).resolve().parents[1] / 'build' / 'RetroMoto.gbc'
    main((Path(sys.argv[1]) if len(sys.argv) > 1 else default).read_bytes())
