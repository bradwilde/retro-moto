"""Draw and pack the five looping, 32-tile race panoramas. Run with Pillow."""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'plugins/moto/engine/src/states/horizons.c'
W, H = 256, 40
images, data = [], []

def rgb(hexcode):
    return tuple(int(hexcode[i:i+2],16)>>3 for i in (0,2,4))

def start(colors, sets):
    global rng, d, pic, values, palettes
    rng = Random(198)
    values = list(map(rgb,colors.split()))
    palettes = [[int(i,16) for i in group] for group in sets.split()]
    pic = Image.new('L',(W,H))
    d = ImageDraw.Draw(pic)

def line(c,*a):
    for dx in (-256,0,256):
        d.line([(x+dx,y) for x,y in zip(a[::2],a[1::2])],fill=c)
def rect(c,x,y,r,b):
    for dx in (-256,0,256):
        d.rectangle((x+dx,y,r+dx,b),fill=c)
def poly(c,*a):
    for dx in (-256,0,256):
        d.polygon([(x+dx,y) for x,y in zip(a[::2],a[1::2])],fill=c)
def oval(c,x,y,r,b):
    for dx in (-256,0,256):
        d.ellipse((x+dx,y,r+dx,b),fill=c)
def dot(c,x,y):
    d.point((x%256,y),fill=c)

def finish(name):
    # Score each affordable tile palette by weighted RGB error after quantizing to RGB555.
    colors = [tuple((j<<3)|(j>>2) for j in color) for color in values]
    def err(a,b):
        return sum(w*(x-y)**2 for x,y,w in zip(values[a],values[b],(3,4,2)))
    tables = [[min((err(idx,b),j) for j,b in enumerate(p)) for idx in range(len(colors))] for p in palettes]
    out = Image.new('RGB',(256,40))
    tiles, tmap, attrs = [], [], []
    for y in range(0,40,8):
        for x in range(0,256,8):
            ink = pic.crop((x,y,x+8,y+8)).tobytes()
            k = min(range(4),key=lambda k:sum(tables[k][n][0] for n in ink))
            attrs.append(k)
            pix = [tables[k][p][1] for p in ink]
            for i,v in enumerate(pix):
                out.putpixel((x+i%8,y+i//8),colors[palettes[k][v]])
            pattern = bytes(sum(((v>>bit)&1)<<(7-i) for i,v in enumerate(pix[r:r+8]))
                            for r in range(0,64,8) for bit in range(2))
            if pattern not in tiles:
                tiles.append(pattern)
            tmap.append(tiles.index(pattern))
    assert len(tiles)<=160
    print(name,len(tiles),'tiles')
    images.append(out)
    data.append((name,bytes().join(tiles), tmap, attrs, [values[i] for p in palettes for i in p]))

def cloud(x,y,s=1,col=3,shade=2):
    # Asymmetrical, wind-swept cumulus with a scalloped shadow underneath.
    rect(shade,x-8,y-1,x+30*s,y)
    oval(shade,x-1,y-6,x+11,y)
    oval(shade,x+10,y-8*s,x+10+13*s,y)
    oval(shade,x+16*s,y-5*s,x+25*s,y)
    rect(col,x-3,y-2,x+23*s,y-2)
    oval(col,x+1,y-7,x+9,y-3)
    oval(col,x+6,y-5*s,x+14,y-3)
    oval(col,x+10,y-9*s,x+10+12*s,y-3)
    oval(col,x+16*s,y-6*s,x+24*s,y-3)
    rect(col,x+19*s,y-3,x+27*s,y-3)
    line(shade,x+29*s,y-2,x+31*s,y-2)
    line(col,x-7,y-2,x-5,y-2)
    line(shade,x+6,y+1,x+16*s,y+1)

def desert():
    start('105CDA 318DFF 85D9FF FFFBDC FFC74A F3652B B23325 632537 19274A 248467',
          '0123 2456 4568 4589')
    rect(1,0,6,255,39)
    for x,y,n in [(0,12,1),(64,15,2),(160,11,1),(213,16,1)]: cloud(x,y,n)
    line(2,45,7,62,7); line(3,52,6,57,6)
    line(2,113,14,134,14); line(2,126,12,143,12)
    line(2,191,4,214,4); line(3,194,3,205,3)
    rect(2,0,16,255,39)
    for x in [0,31,70,97,172,221]:
        line(3,x,18,x+17,18)
    rect(4,0,27,255,39)
    for x,w,y in [(4,19,23),(49,12,25),(80,16,22),(93,7,21),(163,11,24),(182,6,22),(208,15,21),(248,11,24)]:
        poly(4,x-5,27,x,y,x+w,y,x+w+4,27)
    def mesa(x,y,w,h):
        z=y+h
        poly(5,x-9,z,x-4,z-4,x-2,z-5,x,y+1,x+w,y+1,x+w+2,z-6,x+w+8,z)
        poly(6,x+w-3,y+2,x+w,y+2,x+w+2,z-6,x+w+8,z,x+w-2,z,x+w-5,z-7)
        line(4,x,y,x+w,y)
        line(4,x+1,y+1,x+w-4,y+1)
        line(4,x,y+2,x-1,z-6,x-5,z-3)
        line(4,x+2,y+2,x+2,z-8)
        for j in range(4,w-3,4):
            top=y+rng.randint(2,4)
            line(6,x+j,top,x+j,z-5)
        line(4,x,y+5,x+w//2,y+5)
        line(6,x-3,z-3,x+w-3,z-3)
        line(5,x-7,z-1,x+w,z-1)
        line(6,x+w-3,z-4,x+w,z-1)
    mesa(16,18,20,13); mesa(39,21,5,10)
    mesa(120,18,7,13); mesa(132,16,12,15); mesa(151,20,6,11)
    mesa(215,19,17,12)
    rect(5,0,31,255,39)
    for x in range(0,256,9):
        y=rng.choice([30,32,33,35])
        line(6,x,y,x+rng.randint(2,8),y)
    for x,h in [(0,5),(46,2),(89,7),(137,4),(156,6),(215,2),(243,5)]:
        poly(6,x-28,39,x-9,39-h+1,x+1,39-h,x+12,39-h+2,x+19,39)
    rect(6,0,37,255,39)
    for x,h in [(5,10),(53,14),(62,8),(105,10),(175,15),(196,9),(232,11)]:
        y = 39-h
        rect(8,x,y,x+2,39)
        rect(8,x-4,y+3,x-3,y+6); rect(8,x-3,y+6,x+1,y+7)
        rect(8,x+5,y+2,x+6,y+5); rect(8,x+2,y+5,x+5,y+6)
        dot(8,x-3,y+3)
    for x in range(0,256,4):
        rect(8,x,39-rng.randint(0,1),x+4,39)
    finish('Sunspoke')

def pine():
    start('235DCE 50BCFC AEECFF FFFEE8 4D83BA 275399 08766C 092642 41E883 25C7B3 102943',
          '0123 1345 5678 6792')
    rect(1,0,4,255,39)
    for x,y in [(21,12),(79,8),(150,12),(202,9),(247,13)]: cloud(x,y)
    line(2,53,4,69,4); line(3,55,3,67,3)
    rect(4,0,21,255,39)
    def mountain(x,y,w):
        poly(4,x-w,26,x-w//2,y+7,x-6,y+5,x,y,x+3,y+3,x+6,y+4,x+w,26)
        poly(5,x,y,x+11,y+9,x+13,y+9,x+w,26,x+3,26,x-1,y+9,x+2,y+8)
        poly(3,x-13,y+10,x-6,y+4,x-5,y+4,x,y,x+2,y+2,x+6,y+4,x+9,y+8,x+3,y+5,x+2,y+6,x,y+3,x-4,y+10,x-4,y+6)
        line(3,x-2,y+4,x-9,y+11)
        line(3,x+1,y+3,x+2,y+7)
    for x,y,w in [(6,12,23),(24,8,27),(56,13,23),(102,10,28),(118,7,29),(170,12,22),(202,10,26),(220,14,27)]:
        mountain(x,y,w)
    for x in range(0,256,3):
        y = rng.randint(18,23)
        poly(6,x-3,26,x,y,x+1,y+2,x+4,26)
    rect(6,0,25,255,27)
    rect(9,0,28,255,39)
    for x in range(0,256,4):
        y = rng.randint(29,38)
        line(rng.choice([6,2]),x,y,x+rng.randint(1,8),y)
    line(2,0,28,255,28)
    for x in [4,66,155,225]:
        poly(7,x-24,32,x,25,x+24,32)
        for i in range(-20,20,4):
            y = 26-rng.randint(2,6)
            ox = x+i
            poly(6,ox-5,29,ox,y,ox+5,29)
        for i,h in [(-14,9),(-8,13),(0,17),(8,12),(15,9)]:
            if x==155 and i==-8: h+=3
            if x==225: h-=2
            if x==4 and i==15: h+=3
            if x==66 and i==8: h+=3
            ox=x+i
            y=32-h
            for j in range(0,h-2,3):
                w=1+j//3
                poly(7,ox-w,y+j+4,ox,y+j,ox+w,y+j+4)
                line(8,ox-1,y+j+2,ox-w,y+j+4)
                line(6,ox,y+j+3,ox-w+1,y+j+4)
                line(7,ox-w,y+j+5,ox+w,y+j+5)
            rect(7,ox-1,31,ox+1,33)
            line(6,ox-1,34,ox+3,34)
            line(6,ox-3,36,ox+2,36)
            line(9,ox,35,ox+5,35)
    finish('Pinecrest')
def pier():
    start('09123E 172E85 4453CC 70FFFF FF629A FFE457 489EFF 090C25',
          '0123 1237 1247 7435')
    rect(1,0,8,255,39)
    rect(2,0,16,255,39)
    for x in range(1,256,4):
        dot(rng.choice([1,2,2,3]),x,rng.randint(0,13))
    oval(3,79,3,91,15)
    oval(0,77,1,87,11)
    line(2,67,14,82,14); line(2,83,13,101,13)
    for x in range(0,256,6):
        y=rng.randint(12,22)
        rect(1,x,y,x+rng.randint(3,8),32)
    # two bays of the suspension bridge
    rect(7,50,25,122,26)
    for x in [56,81,106]:
        rect(7,x,15,x+2,32)
        line(4,x,16,x,25)
        dot(4,x+1,14)
        if x>100: continue
        line(7,x+1,16,x+7,21,x+12,22,x+18,21,x+25,16)
        for i in range(3,25,3):
            y = 22-(12-i)**2//24
            line(7,x+i,y,x+i,25)
            dot(5,x+i,y)
            dot(4,x+i,25)
    for x,w,y in [(0,9,12),(10,5,17),(16,10,9),(23,6,15),(32,15,12),(43,9,18),(50,6,22),
                  (109,5,21),(114,9,17),(120,11,11),(132,7,14),(140,9,19),
                  (151,9,9),(160,9,13),(175,7,19),(209,13,16),(224,7,12),(232,8,9),(240,10,17),(249,6,20)]:
        accent = 3 if x//8%3==0 else 4
        rect(7,x,y,x+w,32)
        line(1,x+1,y+1,x+1,31)
        line(accent,x,y,x+w-1,y)
        if y<14:
            rect(7,x+2,y-3,x+w-2,y-1)
            line(7,x+4,y-6,x+4,y-1)
            dot(accent,x+4,y-6)
            line(accent,x+2,y-3,x+3,y-3)
        if w>8:
            line(accent,x+w-2,y,x+w-2,23)
        for j in range(y+3,29,3):
            for i in range(x+2,x+w-2,3):
                if rng.randrange(5)<3: line(accent,i,j,i+1,j)
    # Pier's illuminated Ferris wheel.
    oval(7,177,7,203,33); oval(2,178,8,202,32)
    for a,b in [(0,13),(5,12),(9,9),(12,5),(13,0),(12,-5),(9,-9),(5,-12)]:
        line(1,190+a,20+b,190-a,20-b)
        for s in (-1,1):
            rect(4,190+s*a-1,20+s*b,191+s*a,21+s*b)
    oval(4,188,18,192,22)
    line(7,184,32,190,20,196,32)
    rect(7,0,30,255,31)
    for x in range(0,256,4):
        dot(5,x,30);dot(5,x+1,30)
    rect(7,0,32,255,39)
    for x in range(0,256,4):
        accent = rng.choice([3,4,5,7])
        for y in range(32,rng.randint(34,40),2):
            i=x+rng.randrange(4)
            line(accent,i,y,i+rng.randrange(4),y)
    finish('Neon Pier')

def ember():
    start('48307F B63867 FF6640 FFA733 FFF57C 712D52 422146 241732 D73742',
          '0123 2345 2356 3678')
    rect(1,0,4,255,39)
    rect(2,0,8,255,39)
    rect(3,0,16,255,39)
    for x in range(0,256,36):
        y=rng.randint(4,10)
        line(1,x,y,x+14,y)
        line(1,x+4,y-1,x+24,y-1)
        line(2,x+1,y+3,x+29,y+3)
    oval(4,72,9,93,30)
    line(2,63,16,78,16);line(2,89,19,104,19)
    line(3,68,13,80,13);line(3,88,14,93,14)
    line(3,43,11,58,11);line(3,192,9,208,9)
    for x in range(0,256,8):
        y=rng.randint(18,24)
        poly(2,x-11,28,x,y,x+12,28)
    for x in range(0,256,14):
        y=rng.randint(22,27)
        poly(5,x-14,30,x,y,x+15,30)
    def cone(x,y):
        for i in range(6):
            z=4+i
            oval(0,x+i*4-z,y-i*2-4-z,x+i*4+z,y-i*2-3+z)
            oval(1,x+i*4-z,y-i*2-z,x+i*4+z,y-i*2+z)
        poly(5,x-38,32,x-13,y+6,x-7,y+1,x+6,y+1,x+15,y+8,x+43,32)
        poly(6,x-21,32,x-7,y+6,x-4,y+4,x-6,y+1,x+5,y+1,x+9,y+5,x+5,y+4,x+19,32)
        line(2,x-12,y+6,x-4,y,x+5,y,x+13,y+7)
        line(3,x-7,y,x+6,y)
        line(3,x-5,y+1,x+2,y+1)
        line(3,x-4,y+2,x-7,y+5,x-5,y+5,x-16,y+14)
        line(2,x+2,y+1,x+5,y+5,x+4,y+6,x+10,y+13)
        line(2,x+3,y+1,x+6,y+5)
        line(3,x+2,y+2,x+4,y+5,x+3,y+7,x+12,y+15)
        line(3,x-12,y+10,x-19,y+14)
        line(2,x-3,y+2,x-5,y+4,x-4,y+5,x-8,y+9)
        line(2,x+5,y+2,x+9,y+8,x+15,y+12)
        for i in range(9):
            dot(3,x+rng.randint(-10,10),y-rng.randint(1,6))
    cone(25,11); cone(144,10); cone(233,16)
    rect(6,0,30,255,39)
    for x in range(0,256,7):
        y=rng.randint(25,31)
        poly(6,x-8,33,x,y,x+8,32)
    for y in (32,33,36,38):
        for x in range(0,256,17):
            ix=x+rng.randint(1,10)
            line(8,ix,y,ix+rng.randint(3,22),y)
            line(3,ix+2,y,ix+rng.randint(3,7),y)
    for x in range(0,256,13):
        y=rng.randint(32,38)
        poly(7,x-10,39,x-4,y,x+3,y,x+7,39)
    finish('Ember Pass')
def stadium():
    start('1E69DE 48AEFD B0DEFF FFFFF1 143E92 FF4625 FFE047 46859D',
          '0123 1345 1347 3456')
    rect(1,0,0,255,39)
    line(2,49,1,62,1);line(2,145,2,168,2);line(3,150,1,164,1)
    for x,y in [(12,13),(104,14),(170,11),(212,14),(232,13)]: cloud(x,y)
    # Racing dirigible
    rect(1,56,0,95,15)
    poly(5,83,8,90,2,92,2,91,11,93,13,89,13)
    oval(4,58,2,87,12)
    oval(3,58,2,87,10)
    line(5,58,7,86,7);line(5,60,8,85,8)
    line(5,87,7,93,7)
    line(4,68,13,74,13)
    line(4,69,14,73,14)
    line(3,66,12,74,12)
    line(4,71,4,69,6);line(4,74,4,72,6);line(4,77,4,75,6)
    line(3,93,5,105,5);line(3,98,7,101,7)
    # floodlights
    for x in (0,40,128,160,208):
        rect(4,x+7,9,x+8,29)
        rect(4,x+1,6,x+14,13)
        line(7,x+2,5,x+13,5)
        for i in range(2,14,3):
            for j in (7,10):
                rect(3,x+i,j,x+i+1,j+1)
    for x in (24,96,184,232):
        line(4,x,11,x,24)
        poly(5,x+1,11,x+11,13,x+1,16)
        line(3,x+1,13,x+5,13)
    # Seat banks with aisles, crowd, and race banners.
    rect(4,0,20,255,39)
    for x in range(0,256,2):
        y= rng.randint(18,21)
        rect(4,x,y,x+1,20 if y<=20 else 21)
        dot(rng.choice([3,4,5]),x,y)
    for x in range(0,256,3):
        for y in (22,25,28):
            i=x+rng.randrange(2)
            col=rng.choice([3,5,6,4,4])
            line(col,i,y,i+1,y)
            dot(col,i,y+1)
    for x in range(0,256,40):
        rect(7,x,20,x+3,30)
        for y in range(21,31,2):
            line(3,x,y,x+3,y)
    line(3,0,31,255,31)
    rect(3,0,33,255,38)
    for x in range(0,256,32):
        for j in range(0,15,3):
            for k in (33,36):
                if (j+k)%2: rect(4,x+j,k,x+j+2,k+2)
        for j in (0,5,10):
            poly(5,x+15+j,38,x+18+j,33,x+21+j,33,x+18+j,38)
    finish('Skyway')

def export():
    out = Image.new('RGB',(256,5*44-4),'#171025')
    for i,im in enumerate(images): out.paste(im,(0,44*i))
    out.resize((1024,out.height*4),Image.Resampling.NEAREST).save(HERE/'horizons.png')
    with SRC.open('w') as f:
        def emit(s): print(s,file=f)
        def table(name, numbers, width=16):
            emit('static const uint8_t '+name+'[] = {')
            for i in range(0,len(numbers),width):
                emit('    '+','.join(map(str,numbers[i:i+width]))+',')
            emit('};')
        emit("""// Generated from design/horizons.py. Rebuilds use prepacked native 2bpp tiles.
#pragma bank 255
#include <gb/gb.h>
#include <gb/cgb.h>
""")
        for i,(name,tiles,tmap,attrs,pal) in enumerate(data):
            emit('// '+name)
            table('vista%d'%i, tiles)
            table('scene_map%d'%i, tmap, 32)
            table('scene_attr%d'%i, attrs, 32)
            emit('static const palette_color_t tint%d[] = {'%i)
            for j in range(0,16,4):
                emit('    '+', '.join('RGB(%d,%d,%d)'%color for color in pal[j:j+4])+',')
            emit('};\n')
        emit("""static void display_vista(uint8_t y, uint8_t count, const uint8_t *tiles,
                          const uint8_t *map, const uint8_t *attrs, const palette_color_t *colors) {
    set_bkg_palette(0, 4, colors);
    VBK_REG = 0;
    set_bkg_data(0, count, tiles);
    set_bkg_tiles(0, y, 32, 5, map);
    VBK_REG = 1;
    set_bkg_tiles(0, y, 32, 5, attrs);
    VBK_REG = 0;
}

void horizon(uint8_t course, uint8_t y) BANKED {
    switch (course) {""")
        for i,(_,tiles,*_) in enumerate(data):
            label='default' if i==0 else 'case %d'%i
            emit('        %s: display_vista(y, %d, vista%d, scene_map%d, scene_attr%d, tint%d); break;'%(label,len(tiles)//16,i,i,i,i))
        emit('    }\n}')

if __name__ == '__main__':
    desert()
    pine()
    pier()
    ember()
    stadium()
    export()
