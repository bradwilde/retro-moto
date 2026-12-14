"""Capture the jumps and ridges during a real Sunspoke time trial."""
from pathlib import Path
from io import BytesIO
from pyboy import PyBoy
from PIL import Image
from sys import argv
root=Path(__file__).resolve().parents[1]
def run(path, times=()):
    game=PyBoy(BytesIO(path.read_bytes()),window='null',sound_emulated=False)
    game.set_emulation_speed(0)
    try:
        game.tick(180)
        for key in ['start','start']:
            game.button(key,delay=4)
            game.tick(18)
        game.button_press('a')
        ticks=0
        snaps=[]
        for t in [int(s) for s in times] or [184,228,281,376,453,804]:
            game.tick(t-ticks)
            ticks=t
            snaps.append(game.screen.image.convert("RGB").copy())
        return snaps
    finally:
        game.stop(save=False)
if __name__=='__main__':
    args=argv[1:]
    rom=Path(args.pop(0)) if args and args[0].lower().endswith('.gbc') else root/'build'/'RetroMoto.gbc'
    snaps=run(rom,args)
    rows=(len(snaps)+1)//2
    result=Image.new('RGB',(324,148*rows-4),'#0d1123')
    for j,img in enumerate(snaps):
        result.paste(img,(164*(j%2),148*(j//2)))
    result.resize((result.width*3,result.height*3),Image.Resampling.NEAREST).save(root/'design'/'terrain-run.png')
