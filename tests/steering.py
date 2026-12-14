"""Trace the lead rider in a flat editor course with normal button input."""
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image
from pyboy import PyBoy

root=Path(__file__).resolve().parents[1]
path=Path(sys.argv[1]) if len(sys.argv)>1 else root/'build/RetroMoto.gbc'
game=PyBoy(BytesIO(path.read_bytes()),window="null",sound_emulated=False)
game.set_emulation_speed(0)
shots=[]
def step(n,key=None,hold=0):
    if key: game.button(key,delay=hold)
    trace=[]
    for _ in range(n):
        game.tick()
        trace.append(game.get_sprite(0).y)
        shots.append(game.screen.image.convert('RGB').resize((480,432),Image.Resampling.NEAREST))
    return trace

def differences(t):
    return [b-a for a,b in zip(t,t[1:])]

try:
    game.tick(180)
    for k in ('start','up','up','a','start','a'):
        game.button(k,delay=4)
        game.tick(18)
    game.button_press('a')
    game.tick(180)
    base=step(10)[-1]
    def glide(key, start, end, hold):
        sweep = abs(end-start)>16
        trace = step(80 if sweep else 34, key, hold)
        direction = 1 if end>start else -1
        delta = [direction*(y-start) for y in trace]
        assert delta[-1] == abs(end-start) and min(differences(delta))>=0, trace
        assert max(differences([0]+delta)) == 1, trace
        # Subpixel motion repeats a pixel occasionally. There must be no
        # braking or pause in the middle, even when crossing a lane center.
        assert all(delta[i+2] > y for i,y in enumerate(delta[:-2])
                   if 3<=y<abs(end-start)-3), trace
        arrival = trace.index(end)+1
        print('Held' if sweep else 'Tap', key, start, 'to', end, arrival, 'frames')
        assert (64 <= arrival <= 73 if sweep else 22 <= arrival <= 30), trace
        return arrival

    top, bottom = base-32, base+16
    single=glide('down',base,bottom,4)
    up=glide('up',bottom,top,76)
    down=glide('down',top,bottom,76)
    assert abs(up-down)<=1
    # Even a longer tap should still move a single lane.
    back=glide('up',bottom,base,16)
    assert abs(single-back)<=1
    turn=step(11,'up',8)+step(36,'down',3)
    assert turn[-1]==base and base-16 < min(turn) < base,turn
    assert max(map(abs,differences(turn)))==1
    print('Single taps, held sweep, reversal and one-pixel limit passed.')
    frames=shots[::2]
    frames[0].save(root/'design/steering.gif',save_all=True,append_images=frames[1:],
                   duration=([30,30,40]*len(frames))[:len(frames)],loop=0,disposal=1)
finally:
    game.stop(save=False)
