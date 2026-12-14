"""Pack the terrain, HUD and 5x7 display face for the Retro Moto renderer."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw
from random import Random
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--data-only',action='store_true',help='Skip the optional inspection PNG.')
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
out=root/'plugins/moto/engine/src/states/terrain.inc'
# Each 5 bit row runs left to right, with a 1 pixel offset inline.
letters="""
A 0e11111f111111
B 1e11111e11111e
C 0f10101010100f
D 1e11111111111e
E 1f10101e10101f
F 1f10101e101010
G 0f10101711110f
H 1111111f111111
I 0e04040404040e
J 0702020212120c
K 11121418141211
L 1010101010101f
M 111b1515111111
N 11191915131311
O 0e11111111110e
P 1e11111e101010
Q 0e11111115120d
R 1e11111e141211
S 0f10100e01011e
T 1f040404040404
U 1111111111110e
V 111111110a0a04
W 11111115151b11
X 11110a040a1111
Y 11110a04040404
Z 1f01020408101f
0 0e11131519110e
1 040c040404040e
2 1e01010e10101f
3 1e01010e01011e
4 02060a121f0202
5 1f101e0101011e
6 0e10101e11110e
7 1f010202040808
8 0e11110e11110e
9 0e11110f01010e
- 0000000e000000
+ 0004041f040400
/ 01010204081010
: 00060000000600
. 00000000000606
! 04040404040004
? 0e110102040004
> 080c0e0f0e0c08
< 02060e1e0e0602
= 00001f001f0000
% 19190204081313
# 0a0a1f0a1f0a0a
* 0004150e1f0a00
[ 00040e1f1f0000
] 001f1f0e040000
"""
chars={c:bytes.fromhex(b) for c,b in (r.split() for r in letters.splitlines() if r)}
def pack(img):
    return bytes(sum(((img.getpixel((x,y))>>b)&1)<<(7-x) for x in range(8)) for y in range(8) for b in (0,1))
def glyph(c):
    im=Image.new('P',(8,8))
    for y,v in enumerate(chars.get(c,())):
        for j in range(5):
            if v&(16>>j):
                x=j+1
                im.putpixel((x,y),3)
                im.putpixel((x+1,y),3)
                im.putpixel((x+1,y+1),1)
    d=ImageDraw.Draw(im)
    if c=='@': # checkered flag
        for j in range(4):
            for k in range(4):
                d.rectangle((2*j,2*k,2*j+1,2*k+1),3 if (j+k)&1 else 0)
    if c in '$_&()^':
        d.rectangle((0,0,6,6),1)
        d.rectangle((0,0,6,0),2)
        n={'$':0,'_':1,'&':2,'(':4,')':5,'^':7}[c]
        if n:d.rectangle((0,1,n-1,6),2 if n==7 else 3)
    if c=='"':
        for i in [-4,0,4,8]: d.polygon([(i,0),(i+2,0),(i-2,7),(i-4,7)],3)
    if c==',':
        d.rectangle((0,0,7,7),1)
        d.line((0,0,7,0),3)
    return pack(im)
font=b''.join(glyph(chr(i)) for i in range(32,96))
# A cell is 64 px long. Mesh columns cover the verge and four lanes,
# 88 scanlines in total, and are packed in column order for the GB PPU.
palettes=['ff9c21 845210 422921 ffde9c','ff9c21 7bd621 845210 ffde9c']
ramps={
    1:(0,24,32,56,24), # rise, lip, tail, foot, height
    2:(0,16,40,64,16),
}
# The upper-lane split jump has no downslope. Cap its launch zone
# at the lip height for a complete four-pixel frame step.
ramps[9]=(0,24,27,28,24)
# Four-pixel crests catch even a 4 px/frame crossing at 9, 30 and 52.
def wave(x):
    phase=x if x<21 else x-21 if x<43 else x-43
    return (0,0,0,0,1,2,4,5,6,7,7,7,7,6,5,4,2,1,0,0,0,0)[phase]
def profile(k,x):
    if k==8:return wave(x)
    if k not in ramps:return 0
    a,b,c,d,h=ramps[k]
    return max(0,min(h,(x-a)*h//(b-a),(d-x)*h//(d-c)))
def gradient(k,x):
    h=profile(k,x)
    if not h:return 0
    if k==8:return 0 if h==7 else (8 if wave(x+1)>h else -8)
    if k==9:return 15 if x<24 else 0
    a,b,c,d,_=ramps[k]
    return 15 if x<b else -14 if x>=c else 0
def mesh(k):
    if k == 9:
        im = mesh(0)
        d = ImageDraw.Draw(im)
        # Clear the straw behind the two-lane launch. The bottom lanes
        # and the road beyond the lip keep their regular dirt tiles.
        d.rectangle((0,8,31,22),1)
        for x in range(28):
            top = 24-profile(k,x)
            # Twin cream bands follow the grade across the dirt.
            for j in range(32):
                y = top+j
                color = 2 if y<24 else 1
                if 4 <= j%16 <= 10: color=3
                if j%16 in (11,12): color=0
                d.point((x,y),color)
            if top:
                d.point((x,top-1),2)
            if x:
                d.line((x,top+32,x,55),2)
                if x>4: d.point((x,top+35),1)
        d.line((27,0,27,55),2)
        d.line((25,36,25,53),1)
        return im
    im=Image.new('P',(64,88),1)
    d=ImageDraw.Draw(im)
    # Low field behind the racing surface, with individual straw blocks.
    for x in range(0,64,16):
        d.line((x,0,x+15,0),2)
        d.line((x+4,3,x+8,3),3)
        d.line((x+10,6,x+11,6),2)
        d.line((x+2,8,x+4,8),3)
        if k:continue
        d.rectangle((x+1,18,x+12,21),2)
        d.rectangle((x+2,12,x+11,19),2)
        d.rectangle((x+3,12,x+10,17),0)
        d.line((x+4,11,x+9,11),0)
        d.line((x+3,13,x+10,13),3)
        for j in [x+5,x+9]:d.line((j,12,j,18),2)
    d.line((0,23,63,23),2)
    for x in range(64):
        h=profile(k,x)
        s=gradient(k,x)
        back=24-h
        near=85-h
        if k==8 and h:d.line((x,15,x,back-1),1)
        # Dark takeoff, flat crown and sun-facing downslope. A hard edge
        # across the front exposes the compacted layers of dirt underneath.
        color=1 if s>0 else 3 if s<0 else 0
        d.line((x,back,x,near-1),color)
        if h:
            d.point((x,max(0,back-1)),2)
            if s>0: d.line((x,back,x,23),2)
        if h and s==0:
            d.point((x,back),3)
        for i in range(1,4):
            y=back+i*16
            if x%8<5:
                d.point((x,y),2 if y>=24 or s<=0 else 3)
                if s==0 and y>=24: d.point((x,y+1),1)
            if h and x%8==5 and s:
                d.point((x,y),2 if y>=24 or s<=0 else 3)
        d.line((x,near,x,87),2)
        d.point((x,near),1 if s<0 else 2)
        if h>=3:d.point((x,near+2),1)
        if h>=7 and x%8<5:d.point((x,near+6),1)
        if h>=12 and x%16<10:d.point((x,near+10),1)
        if h>=16 and x%16>11:d.point((x,near+16),1)
        if h==0 or s==0:
            for lane in range(4):
                y=back+lane*16
                if x%32 in (6,7,8):d.point((x,y+6),1)
                if x%32 in (22,23):d.point((x,y+10),3)
                if x%32 in (12,13) and y+11>=24:d.point((x,y+11),1)
        elif (x%8==3):
            for i in range(4):d.point((x,back+6+16*i),0 if s<0 else 2)
    return im
def obstacle(k):
    im=Image.new('P',(64,16),0)
    d=ImageDraw.Draw(im)
    for x in range(0,64,8):d.line((x,0,x+4,0),2)
    if k==3:
        # Dark, torn-up ruts and clumps with a few warm reflected pixels.
        rng=Random(7)
        for x in range(7,57):
            y=abs(x-32)//7
            t=y+rng.randrange(2,6)
            b=16-y-rng.randrange(3)
            d.line((x,t,x,b),2)
            if x%4==1:d.point((x,t-2),1)
        for x,y in [(14,9),(22,6),(25,11),(33,8),(39,5),(44,10),(51,8)]:
            d.line((x-3,y,x+4,y),1);d.line((x-1,y,x+2,y),0)
        for x,y in [(4,11),(11,4),(17,13),(19,3),(29,4),(41,14),(54,5),(58,9)]:
            d.line((x,y,x+1,y),2)
    if k==4:
        # Three slanted chevrons stencilled straight onto the dirt.
        for x in (12,26,40):
            d.polygon([(x-2,2),(x+7,2),(x+14,8),(x+7,14),(x-2,14),(x+4,8)],2)
            d.polygon([(x+1,3),(x+6,3),(x+12,8),(x+6,12),(x+1,12),(x+6,8)],1)
            d.line((x+1,3,x+5,3),3)
    # Piece 9 within this small overlay bank is a stacked bump. The split
    # jump is drawn from the independent surface bank, never this bank.
    if k in (5,9):
        for x in (8,40):
            d.rectangle((x,0,x+15,15),0)
            d.rectangle((x+1,0,x+6,15),1)
            d.rectangle((x+7,0,x+9,15),0)
            d.rectangle((x+10,0,x+14,15),3)
            d.line((x+1,0,x+1,15),2)
            d.line((x+15,0,x+15,15),1)
            if k==9:continue
            for u in range(1,16):
                h=min(6,u,16-u)
                d.line((x+u,16-h,x+u,15),2)
                if u<7 or u>=10:d.point((x+u,15-h),1)
                if u in [7,8,9]:d.line((x+u,1,x+u,2),2)
    if k==6:
        for x in (16,32,48):
            d.ellipse((x-6,2,x+6,14),fill=2)
            d.ellipse((x-4,4,x+4,12),outline=1,width=2)
            d.rectangle((x+2,8,x+4,10),2)
            d.polygon([(x+1,7),(x+5,7),(x+3,10)],1)
    if k in (10,11):
        # Top of a narrow ridge projects back into the previous row.
        if k==11:im=mesh(0).crop((0,8,64,24))
        else:im=mesh(0).crop((0,24,64,40))
        d=ImageDraw.Draw(im)
        for x in (8,40):
            for u in range(1,16):
                h=min(6,u,16-u)
                c=(2 if k==11 else 1) if u<7 else 0 if u<10 else 3
                d.line((x+u,16-h,x+u,15),c)
                d.point((x+u,15-h),2)
    if k==7:
        for x in range(0,16,4):
            for y in range(0,16,4):
                d.rectangle((x,y,x+3,y+3),2 if (x+y)&4 else 3)
        d.line((16,0,16,15),2)
    return im
def data(name,raw,w=16,typ='uint8_t'):
    return 'static const '+typ+' '+name+'[] = {\n'+''.join('    '+','.join(str(k) for k in raw[i:i+w])+',\n' for i in range(0,len(raw),w))+'};\n'

tiles={}; tiledata=[]
def register(arr,p):
    raw=pack(arr)
    for fl,preview in [(0,arr),(32,arr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)),(64,arr.transpose(Image.Transpose.FLIP_TOP_BOTTOM)),(96,arr.transpose(Image.Transpose.ROTATE_180))]:
        pat=pack(preview)
        if pat in tiles:
            i=tiles[pat]
            break
    else:
        i=len(tiles);tiles[raw]=i;tiledata.append(raw);fl=0
    if i<96: return 160+i,p|fl
    if i>=172: return 16+i-172,8|p|fl
    # Bank 1: leave 108..111 for dust, 128..131 for the light sequence.
    return 112+(i-96)+(4 if i>=112 else 0),8|p|fl
def draw_preview(im,p):
    out=im.copy()
    out.putpalette(bytes.fromhex(palettes[p-4]))
    return out.convert('RGB')
def tile(im,c,r): return im.crop((c*8,r*8,c*8+8,r*8+8))
surfaces=[]; shades=[]; pieces=[]; ink=[]
full=Image.new('RGB',(5*64,120))
for j,k in enumerate((0,1,2,8,9)):
    im=mesh(k)
    full.paste(draw_preview(im,4),(j*64,0))
    full.paste(draw_preview(im,5).crop((0,0,64,24)),(j*64,0))
    for c in range(8):
        for r in range(11):
            a,b=register(tile(im,c,r),5 if r<3 else 4)
            surfaces.append(a);shades.append(b)
assert len(surfaces)==len(shades)==5*8*11
print('mesh',len(tiles))
pieces=[0]*192;ink=[0]*192
for k in [0,3,4,5,6,7,9,10,11,1,2,8]:
    if k==1:assert len(tiles)<=172, 'race tile overflow'
    if k==0: im=mesh(0).crop((0,40,64,56))
    elif k<=2 or k==8:
        im=Image.new('P',(64,16),0)
        d=ImageDraw.Draw(im)
        for x in range(64):
            h=profile(k,x) if k==8 else profile(k,x)//2
            d.line((x,14-h,x,15),2)
            if h:d.line((x,14-h,x,15-h),3)
            if h>3:d.line((x,17-h,x,14),1)
    else:im=obstacle(k)
    p=5 if k in (4,6,11) else 4
    if 1<=k<=8:full.paste(draw_preview(im,p),((k-1)%4*64,88+(k-1)//4*16))
    for r in range(2):
        for c in range(8):
            a,b=register(tile(im,c,r),p)
            i=16*k+8*r+c;pieces[i]=a;ink[i]=b
    print(k,len(tiles))
if not args.data_only:
    full.resize((full.width*4,full.height*4),Image.Resampling.NEAREST).save(root/'design/terrain.png')
assert 112<len(tiles)<=240
raw=b''.join(tiledata[:172])
# Editor thumbnails can reuse the racing sprite space in VRAM bank 1.
preview=b''.join(tiledata[172:]) or bytes(16)
if len(tiles)>112:raw=raw[:112*16]+bytes(64)+raw[112*16:]
out.write_text('/* Generated with design/track.py */\n'+data('face',font)+data('dirt',raw)+data('thumb',preview)+data('surface',surfaces,11)+data('shade',shades,11)+data('terrain',pieces)+data('tint',ink))
elevation=[];angles=[]
for k in range(10):
    for x in range(64):
        h=profile(k,x)
        if k==5: h=max(0,6-abs((x%32)-16))
        elevation.append(h)
        angles.append(gradient(k,x))
out.with_name('elevation.inc').write_text(data('hill',elevation,32)+data('slope',angles,32,'int8_t'))
