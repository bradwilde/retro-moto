"""Drive a fresh cartridge with ordinary inputs, check hazards, and record a race."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from sys import argv
from PIL import Image
from pyboy import PyBoy
import numpy as np

root=Path(__file__).resolve().parents[1]
rom=Path(argv[1] if len(argv)>1 else root/'build/RetroMoto.gbc').read_bytes()
print(sha256(rom).hexdigest())
gb=PyBoy(BytesIO(rom),window="null",sound_emulated=True)
gb.set_emulation_speed(0)
def tap(*buttons):
    for button in buttons:
        gb.button(button,delay=4)
        gb.tick(18)

def capture():
    return gb.screen.image.convert('RGB').copy()
def line(y):
    start=0x9c00+32*y
    return ''.join(chr(t-160) if t>=192 else ' ' for t in gb.memory[start:start+20]).strip()
def ride(n):
    statuses=set()
    for i in range(n):
        gb.tick()
        statuses.add(line(2))
    print({s for s in statuses if not s.startswith("LAP ")})
    return statuses
def check_audio(n):
    a=[]
    for i in range(n):
        gb.tick(1,True,True)
        a.append(gb.sound.ndarray[:800].copy())
    signal=np.concatenate(a)
    print('Sound span',signal.min(),signal.max(),'standard deviation',signal.std())
    assert signal.std()>.5
def main():
    gb.tick(160)
    title=capture()
    check_audio(60)
    tap('start','a','down','a','a')
    gb.tick(45)
    start=capture()
    gb.tick(50)
    gb.button_press('a')
    frames=[]
    # One clean lap. Wheelie through the twin ridges, take the low
    # line over the rollers and cut turbo in time to land on the rings.
    shown=set()
    for i in range(975):
        if i==32: gb.button('b',delay=113)
        if i==228: gb.button('left',delay=32)
        if i==510: gb.button('b',delay=77)
        if i==552: gb.button('down',delay=6)
        if i==670: gb.button('up',delay=5)
        gb.tick()
        # The leading four tiles now show live position during Rival Race.
        shown.add(line(2)[4:].strip())
        if not i%3:
            frames.append(capture().resize((480,432),Image.Resampling.NEAREST))
    required={'ENGINE COOLED','WHEELIE','CLEAN LANDING','SKIMMING WHOOPS','LOOP BONUS','SPEED BOOST'}
    assert required<=shown, required-shown
    assert 'TAP A OR HOLD B!' not in shown and 'HARD LANDING!' not in shown
    assert any(s.startswith('FINAL ') for s in shown)
    print('Clean lap with wheelie, cooling strip, skim and loop boost.')
    check_audio(24)
    gb.button_release("a")
    tap("start","up","a","b","up","a","a")
    gb.tick(112)
    gb.button_press('b')
    s=ride(720)
    assert 'ENGINE COOLED' in s and 'ENGINE COOLING' in s
    gb.button_release('b')
    tap('start','down','a')
    gb.tick(114)
    gb.button_press('a')
    gb.button('left',delay=100)
    assert 'TAP A OR HOLD B!' in ride(140)
    gb.button_release('a')
    tap('start','up','a','right','right','a')
    gb.tick(112)
    gb.button_press("a")
    s=ride(468)
    assert {'LOOP BONUS','SPEED BOOST'}<=s
    gb.button_release("a")
    tap('start','up','a','b','b','down','a')
    # Kicker on 2, tabletop on 8 and a six-roller line on 13-14.
    tap('right','a',*(['right']*6),'select','a')
    tap('left','left','left','up','select','a','down','select','a')
    tap(*(['right']*6),'select','a','down','a','right','select','a')
    tap('right','up','select','a','right','a')
    shop=capture()
    reel=root/'design'/'RetroMoto.gif'
    frames[0].save(reel,save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=1)
    gallery=Image.new('RGB',(160*3+8*4,144+16),'#0d1123')
    for i,img in enumerate((title,start,shop)):gallery.paste(img,(8+i*168,8))
    gallery.resize((gallery.width*2,gallery.height*2),Image.Resampling.NEAREST).save(root/'design'/'screens.png')
    print('Verified overheating, cooling, crash, loop and sound output.')
try:
    main()
finally:
    gb.stop(save=False)
