"""Original 160x144 poster. Run with Pillow to pack the two VRAM pages."""
from pathlib import Path
from PIL import Image, ImageDraw
from math import pi,sin,cos
from collections import Counter
from random import Random
root=Path(__file__).resolve().parents[1]
top, bottom = "RETRO", "MOTO"
def c(hex): return tuple(bytes.fromhex(hex))
K=c('090d20') # blue-black
N=c('1548ac')
B=c('2265e5')
T=c('46d8ff')
W=c('fff7d3')
Y=c('ffce2e')
R=c('ff3913')
M=c('ad1848')
G=c('65bdff')
im=Image.new('RGB',(160,144),K)
g=ImageDraw.Draw(im)
def poly(color,*pts): g.polygon(pts,color)
def rect(color,*pts): g.rectangle(pts,color)
def line(color,*pts,w=1): g.line(pts,color,width=w)
def dot(color,x,y,r=0):
    if r:g.ellipse((x-r,y-r,x+r,y+r),fill=color)
    else:g.point((x,y),color)
def bar(color,x,y,width): rect(color,x,y,x+width-1,y)

# Layered sky
rect(N,0,0,159,63)
for x,y,w in [(0,5,44),(2,13,20),(0,18,12),(20,2,24),(136,20,41),(143,17,23)]:
    line(T,x,y,x+w,y-w//7)

rect(B,0,34,159,90)
rect(T,0,52,159,107)
rect(Y,0,76,159,126)
rect(R,0,92,159,124)
dot(Y,86,86,44); dot(W,86,86,39)
for x,y,w in [(0,30,22),(9,28,28),(0,32,30),(109,29,54),(129,27,29),(143,24,18)]:
    bar(B,x,y,w)
for x,y,w in [(3,45,33),(0,48,22),(116,42,44),(137,40,17),(125,46,12),(137,47,24),(131,49,18)]:
    bar(T,x,y,w)
for x,y,w in [(0,62,47),(23,60,29),(30,59,8),(16,66,22),(0,69,48),(7,74,35),(122,66,39),(144,63,18),(132,73,25),(139,71,27)]:
    bar(W if y<67 else Y,x,y,w)

# Flat top buttes
poly(R,0,72,7,72,8,70,12,70,13,73,15,74,17,84,22,85,24,78,27,77,29,84,36,86,44,91,55,95,0,95)
poly(R,122,92,139,77,141,70,143,70,144,65,149,65,150,70,152,68,154,61,159,61,159,106)
for x,y,w in [(0,74,5),(6,76,2),(15,82,2),(24,80,2),(144,67,2),(153,74,1),(156,63,4)]:
    rect(M,x,y,x+w-1,y+8)
poly(M,0,80,8,85,14,89,20,92,29,92,56,112,86,103,100,96,131,94,149,82,159,78,159,126,0,126)
poly(K,0,90,10,95,26,101,61,114,97,111,135,103,159,90,159,129,0,129)
# distant cactus
def cactus(x,y):
    rect(K,x,y-18,x+2,y)
    line(K,x-4,y-12,x-4,y-8,x-2,y-6,x,y-6,w=2)
    line(K,x+6,y-15,x+6,y-10,x+4,y-8,x+1,y-8,w=2)
    bar(K,x+1,y-19,1)
cactus(150,95)
# Rimlight streaks on foreground rocks
poly(R,60,119,115,109,141,101,159,96,159,99,130,105,90,116)
poly(M,82,119,125,110,159,100,159,107,122,115)
poly(M,116,118,156,109,159,111,151,112,143,115)
for x,y,w in [(144,104,11),(107,114,9),(101,116,4),(153,113,5),(148,114,3)]:
    line(R,x,y,x+w,y-1)
# Dust plume
rnd=Random(6)
for i in range(39):
    x=rnd.randrange(0,42)
    y=rnd.randrange(82+x//3,115)
    r=rnd.choice([1,1,1,2,2,3,5])
    dot(K if i<28 else R,x,y,r)
for x,y,w in [(0,80,12),(14,84,10),(0,86,20),(17,93,11),(0,99,20),(9,105,21),(4,110,14)]:
    line(K,x,y,x+w,y+w//3,w=2)
for x,y,w in [(0,93,17),(0,96,25),(5,106,15),(14,114,13)]:
    line(R,x,y,x+w,y+w//3)
for x,y,w in [(4,69,26),(0,74,24),(22,70,17),(0,78,31),(33,66,17)]:
    line(W,x,y,x+w,y-w//5)
for x,y,w in [(128,52,30),(139,56,19),(115,57,14),(121,61,19)]:
    line(W,x,y,x+w,y-w//5)

# Speed lettering cut as polygons on a pitched baseline, then outlined
def word(name,x0,y0,width,height,shade):
    mask=Image.new('1',im.size)
    dr=ImageDraw.Draw(mask)
    def P(*pts,fill=1):
        v=[]
        for x,y in zip(pts[0::2],pts[1::2]):
            xx=round(x0+advance*pos+x*advance/24.5+(20-y)*.31)
            yy=round(y0+y*(height-1)/20-(xx-80)*.038)
            v.append((xx,yy))
        dr.polygon(v,fill)
    advance=width/len(name)
    for pos,ch in enumerate(name):
        if ch=='A':
            P(0,20,0,4,4,0,17,0,20,3,20,20,13,20,13,15,7,15,7,20)
            P(7,5,13,5,13,10,7,10,fill=0)
        if ch=='B':
            P(0,0,17,0,20,3,20,8,17,10,20,12,20,17,17,20,0,20)
            P(7,4,13,4,13,7,7,7,fill=0)
            P(7,12,13,12,13,15,7,15,fill=0)
        if ch=='C':P(4,0,20,0,20,5,9,5,7,7,7,14,8,15,20,15,20,20,3,20,0,17,0,4)
        if ch=='D':
            P(0,0,16,0,20,4,20,16,16,20,0,20)
            P(7,5,12,5,13,6,13,14,12,15,7,15,fill=0)
        if ch=='E':P(0,0,20,0,20,5,7,5,7,8,18,8,18,12,7,12,7,15,20,15,20,20,0,20)
        if ch=='F':P(0,0,20,0,20,5,7,5,7,8,18,8,18,13,7,13,7,20,0,20)
        if ch=='G':P(4,0,20,0,20,5,9,5,7,7,7,15,13,15,13,12,10,12,10,8,20,8,20,20,3,20,0,17,0,4)
        if ch=='I':P(4,0,16,0,16,20,4,20)
        if ch=='J':P(13,0,20,0,20,16,16,20,0,20,0,15,12,15,13,14)
        if ch=='K':P(0,0,7,0,7,8,13,0,20,0,13,10,20,20,12,20,7,12,7,20,0,20)
        if ch=='L':P(0,0,7,0,7,15,20,15,20,20,0,20)
        if ch=='M':P(0,0,6,0,10,8,14,0,20,0,20,20,14,20,14,10,10,16,6,10,6,20,0,20)
        if ch=='N':P(0,0,7,0,14,10,14,0,20,0,20,20,13,20,6,10,6,20,0,20)
        if ch=='P':
            P(0,0,17,0,20,3,20,11,17,14,7,14,7,20,0,20)
            P(7,5,13,5,13,9,7,9,fill=0)
        if ch=='Q':
            P(4,0,18,0,20,2,20,14,18,16,20,20,3,20,0,17,0,4)
            P(8,5,13,5,13,12,10,12,12,15,7,15,7,6,fill=0)
        if ch=='V':P(0,0,7,0,10,13,13,0,20,0,15,20,5,20)
        if ch=='W':P(0,0,6,0,6,10,10,4,14,10,14,0,20,0,20,20,14,20,10,13,6,20,0,20)
        if ch=='X':P(0,0,7,0,10,6,13,0,20,0,14,10,20,20,13,20,10,14,7,20,0,20,6,10)
        if ch=='Y':P(0,0,7,0,10,7,13,0,20,0,14,13,14,20,6,20,6,13)
        if ch=='Z':P(0,0,20,0,20,5,10,15,20,15,20,20,0,20,0,15,10,5,0,5)
        if ch=='R':
            P(0,0,17,0,20,3,20,9,16,13,20,20,12,20,9,14,7,14,7,20,0,20)
            P(7,5,13,5,13,8,12,9,7,9,fill=0)
        if ch=='O':
            P(4,0,18,0,20,2,20,16,16,20,2,20,0,18,0,4)
            P(8,5,13,5,13,14,12,15,7,15,7,6,fill=0)
        if ch=='S':
            P(4,0,20,0,20,5,8,5,7,6,7,7,17,8,20,11,20,16,16,20,0,20,0,15,12,15,13,14,13,13,3,12,0,9,0,4)
        if ch=='T':P(0,0,20,0,20,5,14,5,14,20,6,20,6,5,0,5)
        if ch=='U':P(0,0,7,0,7,15,12,15,13,14,13,0,20,0,20,16,16,20,3,20,0,17)
        if ch=='H':P(0,0,7,0,7,7,13,7,13,0,20,0,20,20,13,20,13,13,7,13,7,20,0,20)
    from PIL import ImageFilter
    border=mask.filter(ImageFilter.MaxFilter(3))
    im.paste(N if shade==W else M,(-1,2,159,146),mask)
    im.paste(K,(0,0,160,144),border)
    im.paste(shade,(0,0,160,144),mask)
    for y in range(64):
        for x in range(160):
            if mask.getpixel((x,y)):
                depth=y+(x-80)*.038-y0
                if shade==W and depth>height-6:dot(T,x,y)
                if shade==R and depth<8:dot(Y,x,y)
# Stepped chrome letters with a dark extrusion. Leave a gap under the
# first line for the face of the second. The plate is cut on the bias.
rect(K,0,0,159,44)
poly(N,0,0,119,0,0,16)
for y,w in [(1,58),(3,28),(6,10),(44,20),(45,11)]:
    bar(T,0,y,w)
for y,w in [(1,19),(5,10),(10,5),(21,15),(23,29)]:
    bar(N,160-w,y,w)
for side in [0,1]:
    for k in range(4):
        x=-10+k*8 if not side else 141+k*8
        y=29 if not side else 25
        poly(R,x,y,x+4,y,x-3,y+16,x-7,y+16)
        poly(Y,x,y,x+4,y,x+3,y+3,x-1,y+3)
word(top,11,5,136,17,W)
word(bottom,18,25,122,16,R)
for x in range(160):
    if 28<x<133:
        y=int(44-(x-80)*.038)
        bar(K,x,y,1)

# Airborne silhouette
landscape=im.copy()
phases=[]
for phase in range(4):
    bg=landscape.copy()
    im=Image.new("RGB",bg.size,(1,2,3))
    g=ImageDraw.Draw(im)
    # Wheels
    def wheel(x,y,r):
        def radial(i,n,d):
            a=2*pi*i/n
            return x+round(d*cos(a)),y+round(d*sin(a))
        for i in range(20):
            u,v=radial(i,20,r-1)
            rect(K,u-1,v-1,u+1,v+1)
        dot(K,x,y,r-1)
        g.arc((x-r+2,y-r+2,x+r-2,y+r-2),201,341,G)
        g.arc((x-r+2,y-r+2,x+r-2,y+r-2),20,145,B)
        dot(R,x,y,r-5)
        dot(K,x,y,r-6)
        dot(G,x,y,r-7)
        for i in range(12):
            u,v=radial(i+phase/4,12,r-6)
            line(K,u,v,x,y)
        dot(W,x,y,5);dot(K,x,y,4);dot(G,x,y,2);dot(K,x,y)
    wheel(46,106,15)
    wheel(121,83,17)

    # Bike skeleton, rear strut, muffler, engine, exhaust
    poly(K,42,89,46,84,62,84,81,76,91,67,97,70,99,83,95,92,83,100,70,101,63,98)
    line(G,53,89,69,95,w=3)
    line(K,46,106,76,95,w=8); line(W,46,105,76,94,w=4)
    line(G,48,107,74,98,w=2)
    line(K,46,106,75,94)
    line(K,46,112,74,101,w=2)
    dot(K,46,106,3); dot(G,46,106,1)
    poly(G,82,83,92,79,96,84,94,89,86,94,79,90)
    line(K,84,85,94,81,w=2)
    line(K,84,89,96,84,w=2)
    line(W,86,94,96,89,97,84,95,79,w=2)
    dot(G,81,91,6); dot(K,81,91,4);dot(G,81,91,2)
    line(K,32,85,59,88,w=8)
    line(G,33,84,55,87,w=4)
    line(W,33,83,55,86)
    line(K,33,84,37,85,w=2)
    # Front fork
    line(K,93,54,121,83,w=9)
    line(W,95,56,120,82,w=5)
    line(G,100,64,118,83,w=2)
    line(K,102,68,109,62,w=2)
    line(K,111,77,116,72,w=2)
    dot(K,121,83,4); dot(W,121,83,2); dot(K,121,83)
    # Front fender
    poly(K,94,66,98,57,118,52,128,55,132,59,119,58,107,63,100,69)
    poly(R,98,63,99,59,117,54,126,56,118,56,108,60)
    line(W,100,59,116,55)
    # Saddle and back fender
    poly(K,24,75,38,74,57,77,75,71,89,61,99,65,97,73,80,80,65,83,47,87,36,82)
    poly(R,29,76,40,76,55,79,74,74,76,77,47,84,37,80)
    line(W,34,77,45,79,53,79)
    poly(W,43,80,62,79,54,88,47,88,42,84)
    poly(K,47,81,56,81,51,87,48,87,51,82,46,82)
    # Tank and cowling
    poly(K,74,73,84,63,97,59,104,65,98,77,86,84,78,79)
    poly(R,76,74,87,64,97,61,101,65,96,75,87,81,81,77)
    poly(W,82,70,91,64,97,64,85,73)
    poly(K,87,77,98,67,95,74)
    # Number plate, bars and brake
    line(K,86,53,96,53,101,62,w=5)
    poly(K,95,52,102,51,113,60,101,66,95,59)
    poly(W,98,54,102,53,110,59,102,63)
    line(K,100,56,104,55,104,60)

    # Rider legs
    poly(K,52,74,58,67,68,68,77,68,83,72,84,76,77,87,81,93,81,96,69,101,63,100,62,95,64,92,68,83,58,82,54,79)
    poly(G,56,73,61,69,77,70,81,73,81,76,75,85,69,83,73,79,60,79,56,77)
    poly(W,58,72,77,71,79,73,70,74,65,76,58,74)
    poly(K,59,78,68,77,75,75,74,79,65,80)
    poly(R,69,85,73,79,79,80,75,87)
    # Buckled boot
    poly(W,69,84,76,87,73,93,78,93,79,95,66,98,65,96)
    line(K,68,89,74,91,w=2)
    line(R,67,91,72,93)
    line(G,66,97,77,94)
    line(K,67,99,80,96,w=2)

    # Jacket
    poly(K,45,65,52,64,54,59,62,54,69,51,79,52,85,56,79,61,72,64,66,73,55,75,50,72,50,70,44,69)
    poly(R,50,66,54,65,56,60,68,53,77,54,78,59,70,62,64,71,56,73,52,70)
    poly(W,55,63,60,58,69,54,70,56,62,60,59,65)
    poly(K,54,69,61,68,70,59,67,66,63,71,57,72)
    # Forearm and gloves
    poly(K,69,54,75,53,80,58,81,60,91,54,94,57,90,61,78,69,73,65,67,60)
    poly(W,70,55,74,55,79,61,77,65,70,60)
    poly(R,69,57,74,57,77,61,74,63,69,59)
    poly(R,79,63,89,57,89,60,79,66)
    line(W,80,63,88,58)
    dot(K,92,55,4); line(R,90,54,93,53,w=2); bar(G,92,56,2)
    # Helmet
    poly(K,71,46,74,41,80,39,87,39,91,42,99,41,96,46,92,47,91,49,94,52,92,55,85,56,82,54,76,55,72,52)
    poly(W,73,46,76,42,81,41,86,41,90,44,94,43,91,45,82,46,82,49,78,53,74,51)
    poly(R,73,48,78,47,85,42,88,43,81,47,76,51,74,51)
    poly(K,78,49,82,45,89,44,85,49,80,51)
    poly(T,84,47,90,46,89,49,86,50)
    bar(W,87,47,2)
    poly(W,82,51,86,52,92,51,91,53,86,54)
    bar(R,77,52,3)
    bar(W,92,43,4)
    bar(R,81,53,3)
    line(G,55,75,68,78)
    line(K,58,76,68,77)
    line(K,56,70,63,71)
    line(G,49,67,54,67)
    line(K,55,69,59,70)
    line(K,50,68,54,68)
    line(G,41,88,52,90)
    line(K,66,80,73,78)
    line(G,63,80,69,79)
    line(G,49,89,59,93)
    line(R,88,56,91,54,w=2)
    bar(W,92,53,2)
    bar(W,76,82,2)
    line(K,111,73,115,71)
    line(G,111,72,116,70)
    line(W,109,69,111,68)
    line(K,106,70,111,67)
    line(G,45,102,56,99)
    line(G,54,108,70,101)
    line(R,34,81,42,84)
    bar(W,43,83,4)
    line(K,46,81,55,81,w=2)
    line(K,53,82,49,86,w=2)
    line(K,101,56,104,55)
    line(K,104,55,105,59)
    line(W,86,87,94,84)
    line(W,86,84,94,81)
    line(G,110,75,118,83)
    line(W,67,96,78,94)
    bar(K,78,95,2)


    chroma=Image.new('1',im.size)
    for y in range(144):
        for x in range(160):
            chroma.putpixel((x,y),int(im.getpixel((x,y))!=(1,2,3)))
    bg.paste(im,(0,4),chroma)
    im=bg
    g=ImageDraw.Draw(im)
    rect(K,72,106,76,107)
    bar(K,92,65,1)
    # Outline the goggles and bill in front of the sun.
    line(K,87,43,91,45,98,44,99,45,95,50,92,51)
    line(K,76,44,81,43,87,43)
    bar(T,85,51,4)
    bar(W,87,51,1)
    line(K,97,56,101,54,108,59)
    line(K,77,59,82,59,87,61,92,58)
    line(R,48,108,62,104)
    line(K,46,110,65,103)
    phases.append(im)
im=phases[0]
g=ImageDraw.Draw(im)
# A rolling lip of dirt.
line(Y,4,87,10,91)
line(R,4,90,21,97)
for a,b in [(9,88),(14,86),(18,87),(29,101),(15,99),(6,104),(22,104),(3,97)]:
    dot(Y,a,b,1)
    bar(K,a-1,b+1,2)
# A high-contrast start prompt with a diagonal race-flag border.
rect(K,0,124,159,143)
for x in range(160):
    if x<30 or x>=130:
        for y in range(14):
            if ((x+y//2)//5 + y//5)%2==0:
                dot(T if y<9 else B,x,127+y)
poly(K,23,127,41,127,35,141,17,141)
poly(K,122,127,140,127,134,141,116,141)
poly(R,36,126,132,126,125,140,29,140)
poly(Y,35,126,131,126,125,138,29,138)
font={'P':'1e11111e101010','R':'1e11111e141211','E':'1f10101e10101f','S':'0f10100e01011e','T':'1f040404040404','A':'0e11111f111111',' ':'00000000000000'}
x=41
for char in 'PRESS START':
    for y,b in enumerate(bytes.fromhex(font[char])):
        for j in range(5):
            if b & (16>>j):bar(K,x+j+(7-y)//3,129+y,2)
    x+=7

# Aligned tile palettes and nearest-color mapping
palettes=[(K,N,W,T),(K,N,R,Y),(K,B,T,W),(K,R,W,G),(K,R,Y,W),(K,M,R,Y),(K,W,M,R),(K,W,Y,R)]
def error(a,b):
    dr,dg,db=(x-y for x,y in zip(a,b))
    return (dr*dr*3+dg*dg*4+db*db*2)
def choose(p,c0):
    return min(range(4),key=lambda i:error(c0,p[i]))
def cost(p,colors):
    return sum(error(c0,p[choose(p,c0)])*n for c0,n in colors.items())
raw=[]; tiles=[];attrs=[]
actual=im.copy()
for y in range(0,144,8):
    for x in range(0,160,8):
        points=[(x+i,y+j) for j in range(8) for i in range(8)]
        colors=Counter(im.getpixel(xy) for xy in points)
        pal=7 if y>=128 and 24<=x<=128 else min(range(7),key=lambda i:cost(palettes[i],colors))
        if y<24: pal=0
        if y==24 and x>=32 and x<=128:pal=4
        if y>=120 and y>=128 and x>=32 and x<=120:pal=7
        p=palettes[pal]
        indices=[]
        for xy in points:
            idx=choose(p,im.getpixel(xy))
            indices.append(idx)
            actual.putpixel(xy,p[idx])
        for i in range(0,64,8):
            for shift in [0,1]:
                raw.append(sum(((v>>shift)&1)<<(7-j) for j,v in enumerate(indices[i:i+8])))
        attrs.append(pal+(8 if len(tiles)>=256 else 0))
        tiles.append(len(tiles)&255)
# Dedicate a second set of tile IDs to the rotating spokes. Keep all
# palettes fixed and swap just the two small map regions on each tick.
spin=[]
maps=[]
for img in phases:
    for left,top_y,size in [(4,12,3),(13,9,4)]:
        for row in range(top_y,top_y+size):
            for col in range(left,left+size):
                cell=row*20+col
                attrs[cell]|=8
                pal=palettes[attrs[cell]&7]
                tile=104+len(spin)//16
                maps.append(tile)
                if img is im: tiles[cell]=tile
                for y in range(row*8,row*8+8):
                    px=[choose(pal,img.getpixel((col*8+i,y))) for i in range(8)]
                    for shift in (0,1):
                        spin.append(sum(((v>>shift)&1)<<(7-j) for j,v in enumerate(px)))
assert len(spin)==100*16
actual.save(root/'design/title_native.png')
actual.save(root/'assets/backgrounds/retro-moto.png')
actual.resize((960,864),Image.Resampling.NEAREST).save(root/'design/title.png')
def array(name,data):
    return 'static const uint8_t '+name+'[] = {\n'+''.join('    '+','.join(map(str,data[i:i+20]))+',\n' for i in range(0,len(data),20))+'};\n'
def rgb(c):
    return 'RGB('+','.join(str(v>>3) for v in c)+')'
def palarr(name,p):
    return 'static const palette_color_t '+name+'[] = {\n'+''.join('    '+','.join(map(rgb,row))+',\n' for row in p)+'};\n'
src="""// Generated from design/title.py
#pragma bank 255
#include <gb/gb.h>
#include <gb/cgb.h>
#include <stdint.h>

"""
src+=array('poster',raw)+array('poster_map',tiles)+array('poster_attr',attrs)
src+=palarr('poster_pal',palettes)
src+=array('spoke_tiles',spin)+array('spoke_map',maps)
src+="""
void splash(void) BANKED {
    set_bkg_palette(0, 8, poster_pal);
    VBK_REG = 0;
    set_bkg_data(0, 128, poster);
    set_bkg_data(128, 128, poster + 2048);
    set_bkg_tiles(0, 0, 20, 18, poster_map);
    VBK_REG = 1;
    set_bkg_data(0, 104, poster + 4096);
    set_bkg_tiles(0, 0, 20, 18, poster_attr);
    set_bkg_data(104, 100, spoke_tiles);
    VBK_REG = 0;
}

// Only the spokes move. Leave the artwork and all eight palettes fixed.
void title_wheels(uint8_t frame) BANKED {
    const uint8_t *map = spoke_map + 25u * ((frame >> 2) & 3u);
    set_bkg_tiles(4, 12, 3, 3, map);
    set_bkg_tiles(13, 9, 4, 4, map + 9);
}
"""
(root/'plugins/moto/engine/src/states/splash.c').write_text(src)
