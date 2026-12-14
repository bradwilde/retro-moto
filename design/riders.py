"""Retro Moto · original hand-pixeled 24x24 motocross poses.
Run with Python 3 to regenerate GBC tiles and the native and enlarged sheets.
Ink = #, team paint = +, ivory = o. A dot is transparent.
"""
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# The ink and trim carry each kit's identity through every airborne pose.
TEAMS = [
    [(0,0,0), (2,2,4), (31,8,3), (31,30,26)],    # Player
    [(0,0,0), (1,3,7), (0,24,31), (26,31,31)],   # Jet
    [(0,0,0), (4,1,6), (22,10,31), (31,25,30)],  # Vex
    [(0,0,0), (1,4,3), (17,28,1), (31,30,14)],   # Moss
]

# Helmet with a flared peak, goggle lens and chin guard.
HELMET = (
    '..#####...',
    '.#oooo+##.',
    '#oo++++++#',
    '#++######.',
    '#o+#ooo#..',
    '.#+###+#..',
    '..#++oo#..',
    '...####...',
)

# Tyres and hubs. Two spoke positions, same ground contact in both.
WHEEL = (
    '..#####..',
    '.#######.',
    '##.oo+.##',
    '##o.#.o##',
    '##o#+#o##',
    '##o.#.o##',
    '##.+oo.##',
    '.#######.',
    '..#####..',
)
ROLL = (
    '..#####..',
    '.#######.',
    '##.+oo.##',
    '##o#.#o##',
    '##o.+.o##',
    '##o#.#o##',
    '##.oo+.##',
    '.#######.',
    '..#####..',
)
frames = []

def begin():
    frames.append([list("." * 24) for _ in range(24)])

def stamp(x, y, art, opaque=False):
    for j, row in enumerate(art):
        for i, px in enumerate(row):
            if px != '.' or opaque:
                assert 0 <= x+i < 24 and 0 <= y+j < 24, (x,y,i,j,px)
                frames[-1][y+j][x+i] = px

def wheels(x0, y0, x1, y1, spin=0):
    stamp(x0 - 4, y0 - 4, ROLL if spin else WHEEL)
    stamp(x1 - 4, y1 - 4, ROLL if spin else WHEEL)

def ride(spin):
    begin()
    wheels(4,19,19,19,spin)
    stamp(0,9,(
        '...............####.....',
        '..............#oo+#.....',
        '.#####.......##+##......',
        '#+++++########oo+######.',
        '.###o++++++##+oo#+++oo+#',
        '....##ooo++++#..######..',
        '.....##oo##++#..#o#.....',
        '......#####o##...#o#....',
        '.....##o##oo##...#o#....',
        '....#ooo######....#o#...',
        '....+####.###......+....',
    ))
    stamp(6,6+spin,(
        '.....####....',
        '...##o++##...',
        '..#o++##o##..',
        '.#o++##o++###',
        '#o++##.##oo+#',
        '#++###...###.',
    ))
    stamp(6,11,(
        '.#######.',
        '#++ooo++#',
        '#+++##+o#',
        '.####oo#.',
        '...#o+#..',
        '...#oo##.',
        '...#+++#.',
        '....####.',
    ))
    stamp(11,1+spin,HELMET)

ride(0)
ride(1)

# Signature helmets for the two rolling poses. Match the existing chin
# guards where the second row of 8x8 tiles begins. Jet and Moss share the
# player's forward visor tile. Vex wears a longer, angled violet peak.
CRESTS = (
    # Jet's swept-back fin and ice stripe.
    ('........', '...#####', '###+++++', '.#oooooo', '..#+++##', '...#+o#o', '...##+##'),
    # Vex's twin points.
    ('..##..##........', '...#++####......', '...#+++o++###...',
     '...#++++ooooo#..', '...#o+#######...', '...#o+#o++#.....', '...##+###+#.....'),
    # Moss's checked shell.
    ('........', '....####', '...#++oo', '...#++oo', '...#oo##', '...#oo#o', '...##+##'),
)
def kit(team, spin):
    frame = [row[:] for row in frames[spin]]
    for y, line in enumerate(CRESTS[team-1], spin):
        assert len(line) in (8, 16)
        frame[y][8:8+len(line)] = line
    return frame

# Lift. The rear tyre stays on the baseline as the rider shifts weight back.
begin()
wheels(4,19,19,15)
stamp(0,6,(
    '..............####......',
    '.............#ooo#..###.',
    '.............#oo+###oo+#',
    '............#+o#++++###.',
    '.........###++##o###....',
    '..#######++++#.#o#......',
    '.#+++ooo#++###..#o#.....',
    '..###ooo##oo##...#o#....',
    '.....######++#....#o#...',
    '......####oo##.....+....',
    '......#o#####...........',
    '.....#oo##..............',
    '....#oo##...............',
    '....+##.................',
))
stamp(5,5,(
    '....####......',
    '...#o++######.',
    '..#o++##oo+++.',
    '.#o++##.####..',
    '#o++##.####...',
    '#++###ooo+#...',
    '#+++oo##+o#...',
    '.######oo#....',
    '....#o+#......',
    '....#oo###....',
    '....#++oo#....',
    '......####....',
))
stamp(8,0,HELMET)

begin()
wheels(5,19,18,11)
stamp(0,2,(
    '..................##...',
    '.............#####+#...',
    '............#oo+#o#....',
    '...........#oo##+#.....',
    '...........#++o##......',
    '..........#++###o#.....',
    '.........#++#..#o#.....',
    '........#++#....#o#....',
    '.......#++##.....#o#...',
    '.##...#++oo#......+....',
    '.#+###++#oo##..........',
    '..#+++oo####...........',
    '...##oo#oo#............',
    '.....##oo#.............',
    '......#o#..............',
    '......#o#..............',
    '.....#o#...............',
    '.....+#................',
))
stamp(5,4,(
    '..###...####....',
    '.#o+##oo+#......',
    '.#o++##oo#......',
    '#o+++ooo#.......',
    '#o++######......',
    '#++####oo+#.....',
    '#+++oo#++o#.....',
    '.#####oo##......',
    '.....#o+###.....',
    '......#ooo#.....',
    '.......###......',
))
stamp(2,0,HELMET)
stamp(9,4,('#','#','#'))

# Drop. Stand up on the foot pegs, stretch back toward the tail.
begin()
wheels(4,15,19,19)
stamp(0,6,(
    '##......................',
    '#+##....................',
    '.#++##........####......',
    '..#+++####...#oo+#......',
    '...##oooo#####+o#.......',
    '.....##oo++++#oo##......',
    '......######+#oo+##.....',
    '......#oo#oo###+ooo###..',
    '.....#oo###o#.##++++++#.',
    '....+###.####..#o#####..',
    '................#o#.....',
    '.................#o#....',
    '..................#o#...',
    '...................+....',
))
stamp(5,4,(
    '.....####.....',
    '...##o+++##...',
    '.##o++++oo##..',
    '#o++####+o+#..',
    '#++##...#o+##.',
    '#++####..#oo+#',
    '.#+++oo#..###.',
    '..###++#......',
    '....#o+#......',
    '....#o+#......',
    '....#oo##.....',
    '....#+++#.....',
    '.....###......',
))
stamp(13,0,HELMET)

begin()
wheels(5,11,18,19)
stamp(0,3,(
    '.##.....................',
    '.#+#....................',
    '..#+##..................',
    '...#++##................',
    '....#+++##..............',
    '.....##ooo##............',
    '......##ooo##...........',
    '......#o##++##..####....',
    '.....+oo#.#++###ooo#....',
    '......##..#oo##oo+#.....',
    '..........#oo##oo##.....',
    '...........###++#+##....',
    '..............##o#+o##..',
    '...............#o##+++##',
    '................#o####+#',
    '.................#o#..#.',
    '..................+.....',
))
stamp(5,3,(
    '...########.....',
    '..#oooooooo##...',
    '.#o++++++#oo##..',
    '.#++######oo+#..',
    '.#++##...##o+#..',
    '..#+++#...#o+##.',
    '...#+++#...#oo+#',
    '....#++#....###.',
    '....#o+#........',
    '....#o+#........',
    '....#oo##.......',
    '.....#+++#......',
    '......###.......',
))
stamp(14,1,HELMET)

# Over-rotation in both directions.
begin()
wheels(7,19,16,6)
stamp(0,1,(
    '............###.......',
    '.........####+#.......',
    '........#oo#+#........',
    '........#o#+#.........',
    '........#+#oo##.......',
    '........#++##oo#+.....',
    '........#++#.###......',
    '........#o+#..........',
    '.......#oo#...........',
    '.......#o+#...........',
    '......#+++#...........',
    '.....#+#o##...........',
    '....#+##o#............',
    '...#+###o#............',
    '...##..#o#............',
    '.......#o#............',
    '.......#o#............',
    '.......+##............',
))
stamp(1,3,(
    '....##..###.',
    '...#o+##oo#.',
    '..#o++oo##..',
    '.#o++###....',
    '.#o+#..####.',
    '.#++###ooo#.',
    '.#+++oo##+#.',
    '..#####+o#..',
    '......#oo##.',
    '.......#++#.',
    '........##..',
))
stamp(0,0,HELMET)
stamp(7,4,('#','#','#'))
begin()
wheels(7,6,16,19)
stamp(0,1,(
    '...........##...........',
    '..........#+#...........',
    '..........#o#...........',
    '.........#++#...........',
    '........#oo+#...........',
    '.......+o##+#...........',
    '.......###++#...........',
    '..........#o##..........',
    '..........#oo#..........',
    '..........#oo##.........',
    '...........#+###.###....',
    '...........#oo###oo#....',
    '............#oo#oo#.....',
    '.............#o#+#......',
    '..............#o#+#.....',
    '..............#o##o#....',
    '...............#o#+##...',
    '................+##+#...',
    '..................##....',
))
stamp(8,3,(
    '..######........',
    '.#oo+++o##......',
    '.#++###oo+#.....',
    '.#++#..#o++#....',
    '.#++#...#o+#....',
    '.#oo#....#o+#...',
    '.#o+#....#o+#...',
    '.#oo#....#o+#...',
    '.#oo##...#oo##..',
    '..#+++#...#oo#..',
    '...###.....##...',
))
stamp(14,5,HELMET)

# Spilled bike and bent bars.
begin()
wheels(4,19,19,19)
stamp(0,12,(
    '..................##....',
    '.................#+#....',
    '.##.............#o#.....',
    '.#+###...########o##....',
    '..#+++###++o++##oo+#....',
    '...##oo++#oo#oo###o#....',
    '....#oo###oo###+###o#...',
    '....+#ooo####+++#..+....',
    '....###++ooo#oo##.......',
    '......##########........',
    '...........#oo+#........',
    '............###.........',
))

# Strides: heel strike and compressed passing pose.
begin()
stamp(4,10,(
    '..####.###......',
    '.#oo++#o++##....',
    '.#+##++##++#....',
    '.##.#o++##o##...',
    '...#o++#.#oo#...',
    '...#++###.##....',
    '...#++o++##.....',
    '..#o+###oo#.....',
    '.#oo#..##+#.....',
    '.#o#....#o#.....',
    '#++#....#o##....',
    '#oo#....#o++##..',
    '.###.....#ooo#..',
    '..........###...',
))
stamp(10,4,HELMET)
begin()
stamp(4,11,(
    '....####....##..',
    '...#o++##..#+#..',
    '...#++#o###oo#..',
    '..#o++##o++##...',
    '..#o++#.###.....',
    '..#++##.........',
    '...#++##........',
    '.###oo++#.......',
    '#oo++##o#.......',
    '#++##.#o#.......',
    '.##...#o###.....',
    '......#++o#.....',
    '.......###......',
))
stamp(10,5,HELMET)

# Tumble, boots in the air and helmet tucked in.
begin()
stamp(4,6,(
    '.....####..###..',
    '....#o++#.#oo#..',
    '....##oo#.#++#..',
    '....#oo#.#oo#...',
    '...#++###oo#....',
    '...#++oo#+#.....',
    '....#+++##......',
    '...#o+++#..###..',
    '..#o++##.##oo#..',
    '...#oo+##o+##...',
    '....###oo##.....',
    '.......##.......',
))
stamp(10,12,tuple(row[::-1] for row in HELMET[::-1]))

def tiles(frame):
    """Nine row-major 8x8 objects per frame, GBC low plane first."""
    for y in range(0, 24, 8):
        for x in range(0, 24, 8):
            bits = []
            for line in frame[y:y+8]:
                codes = ['.#+o'.index(ch) for ch in line[x:x+8]]
                for plane in (0, 1):
                    bits.append(sum(((c >> plane) & 1) << (7-i) for i,c in enumerate(codes)))
            yield bits

def pack():
    # Keep every pose's first tile ID for the player and fallen-rider
    # detection. Reuse strictly transparent duplicates for the new art.
    pool = [t for frame in frames for t in tiles(frame)]
    assert len(pool) == 108 and not any(pool[0])
    spare = [i for i, tile in enumerate(pool) if i % 9 and not any(tile)]
    index = [[0 if i in spare else i for i in range(p, p+9)]
             for p in range(0, len(pool), 9)]
    outfits = [kit(team, spin) for team in range(1,4) for spin in (0,1)]
    for i, frame in enumerate(outfits):
        ids = index[i % 2].copy()
        for j, tile in enumerate(tiles(frame)):
            if tile == pool[ids[j]]:
                continue
            if tile not in pool:
                assert spare, 'No more rider tile slots'
                pool[spare.pop()] = tile
            ids[j] = pool.index(tile)
        index.append(ids)
    for frame, ids in zip(frames + outfits, index):
        assert [pool[n] for n in ids] == list(tiles(frame))
    return pool, index

def export():
    pool, index = pack()
    dest = ROOT.parent/'plugins/moto/engine/src/states'
    lines = ['// Generated by design/riders.py. Base poses 0..11, then two per rival.',
             'static const uint8_t rider_tiles[18][9] = {']
    lines += ['    {' + ','.join(map(str, ids)) + '},' for ids in index]
    (dest/'rivals.inc').write_text('\n'.join(lines) + '\n};\n')
    c = ['''// Generated by design/riders.py. Tile order is mapped by rivals.inc.
#pragma bank 255
#include <gb/gb.h>
#include <gb/cgb.h>

static const palette_color_t kits[] = {''']
    for team in TEAMS:
        c.append('    ' + ', '.join('RGB(%d,%d,%d)' % col for col in team) + ',')
    c += ['};', '', 'static const uint8_t bikes[] = {']
    for tile in pool:
        c.append('    ' + ','.join('0x%02x' % v for v in tile) + ',')
    c += ['''};

void riders_load(void) BANKED {
    VBK_REG = 1;
    set_sprite_data(0, 108, bikes);
    VBK_REG = 0;
    set_sprite_palette(0, 4, kits);
}
''']
    (dest/'riders.c').write_text('\n'.join(c))

def write_png(path, rows, scale):
    def chunk(name, data):
        return struct.pack('>I', len(data))+name+data+struct.pack('>I', zlib.crc32(name+data))
    w, h = len(rows[0])*scale, len(rows)*scale
    raw = b''.join((b'\0'+b''.join(bytes(c)*scale for c in row))*scale for row in rows)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' +
                     chunk(b'IHDR', struct.pack('>2I5B',w,h,8,6,0,0,0)) +
                     chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

def preview():
    # Native-resolution companion PNGs use the sprite palette as displayed.
    sheet = [[(220,158,90,255)] * 104 for _ in range(104)]
    native = [[(0,0,0,0)] * 96 for _ in range(72)]
    for n, frame in enumerate(frames + [frames[0]] + [kit(i,0) for i in range(1,4)]):
        sx, sy = n%4, n//4
        team = TEAMS[sx if sy == 3 else 0]
        for y,row in enumerate(frame):
            for x,ch in enumerate(row):
                if ch == '.': continue
                rgba = tuple(round(v*255/31) for v in team['.#+o'.index(ch)]) + (255,)
                sheet[sy*26+y+1][sx*26+x+1] = rgba
                if n < 12:
                    native[sy*24+y][sx*24+x] = rgba
    write_png(ROOT/'rider-view.png',sheet,8)
    write_png(ROOT/'riders.png',native,1)

if __name__ == '__main__':
    export()
    preview()
