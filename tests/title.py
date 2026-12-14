"""Verify the title loop and both routes to the menu on the actual cartridge."""
from io import BytesIO
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from pyboy import PyBoy
from persistence import expect, press

root = Path(__file__).resolve().parents[1]
path = Path(sys.argv[1]) if len(sys.argv)>1 else root/'build/RetroMoto.gbc'
game = PyBoy(BytesIO(path.read_bytes()), window='null', sound_emulated=False)
game.set_emulation_speed(0)

def sample():
    return game.screen.image.convert('RGB').copy()


def check_loop(reference):
    # Only pixels within the spoke disks may change. Check the native output
    # every frame so that even a one-frame palette flash or stray OAM shows up.
    y, x = np.ogrid[:144, :160]
    # A one-pixel margin covers rounding at the tips of the 9/11px spokes.
    wheels = [(x-cx)**2 + (y-cy)**2 <= radius**2
              for cx, cy, radius in [(46, 110, 10), (121, 87, 12)]]
    fixed = ~(wheels[0] | wheels[1])
    history = []
    phases = {}
    for i in range(129):
        rgb = game.screen.ndarray[:, :, :3]
        changed = fixed & np.any(rgb != reference, axis=2)
        if changed.any():
            row, col = np.argwhere(changed)[0]
            raise AssertionError(f'Frame {i}: title changed outside spokes at ({col}, {row})')
        pair = tuple(rgb[mask].tobytes() for mask in wheels)
        if pair not in phases:
            phases[pair] = sample()
        history.append(pair)
        if i < 128:
            game.tick()
    assert history[-1] == history[0], 'title loop did not close'
    for wheel in range(2):
        states = [pair[wheel] for pair in history]
        assert len(set(states)) == 4, f'Wheel {wheel}: expected four distinct phases'
        assert states[16:] == states[:-16], f'Wheel {wheel}: inconsistent rotation'
        assert all(states[i] != states[i+4] for i in range(125)), 'stalled wheel'
    assert len(phases) == 4, 'front and rear spokes changed out of sync'
    return phases


try:
    game.tick(180)
    reference = game.screen.ndarray[:, :, :3].copy()
    phases = check_loop(reference)
    press(game, 'start')
    expect(game, 0, 'RETRO MOTO')
    press(game, 'b')
    assert check_loop(reference).keys() == phases.keys(), 'wheel poses changed on title re-entry'
    press(game, 'a')
    expect(game, 0, 'RETRO MOTO')
    # Capture the complete path from the home screen to course selection.
    game.tick(6)
    menus = Image.new('RGB',(504,152),'#10182a')
    for i, label in enumerate(('RETRO MOTO','RACE','TIME TRIAL')):
        if i:
            press(game,'a')
            game.tick(6)
        expect(game, 0, label)
        menus.paste(sample(),(4+i*168,4))
    menus.resize((1512,456), Image.Resampling.NEAREST).save(root/'design/menus.png')
    # Each four-frame pose lasts about 67 ms on the handheld.
    frames = [f.resize((640,576),Image.Resampling.NEAREST) for f in phases.values()]
    frames[0].save(root/'design/title.gif',save_all=True,append_images=frames[1:],
                   duration=[70,60,70,70],loop=0,disposal=1)
    print('Four spoke phases, 128 stable frames on both title visits, and A/Start passed.')
finally:
    game.stop(save=False)
