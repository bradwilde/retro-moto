"""Retro Moto circuit book. Run with Python 3 to repack the ROM arrays.

Read each four-row block left to right, from the far lane to the near lane.
Spaces group four 64-pixel cells for editing. Every circuit closes on itself.
F start/finish     . dirt       k kicker       T tabletop
~ mud              > cooling    w bumps        o flip pad
W full-width whoops (three rollers per cell)
s split jump (upper pair only, ride through on either lower lane)
"""
from pathlib import Path

CELLS = '.kT~>woFWs'
WIDTH = 48
VENUES = ('Sunspoke', 'Pinecrest', 'Neon Pier', 'Ember Pass', 'Skyway')

BOOK = [
    # Sunspoke. Learn the short jump before the tabletop and optional flip.
    """
    F.k. ..~. ..s. ..>. T..w WW.. .>k. ....
    F>k. .~.. w.s. .... T..w WW>. ..k. ....
    F.k. .>.. w... ..>. T... WW~. ..k. .>..
    F.k. .... .... ..~. T..> WWo. w.k. ....
    """,
    # Pinecrest. A muddy traverse before the six rollers.
    """
    F..k ...T ..>w .~s. ..T. .>WW o.wT ...k ..>.
    F.wk ...T ..>w .>s. ..T. .~WW .>wT ...k ....
    F.wk ...T ..~. >... ..T. .>WW ..>T ..wk ..>.
    F.>k ...T .... ~... ..T. .>WW ..>T ..wk ....
    """,
    # Neon Pier. A fast opening double and a flip before the pier.
    """
    F.~k ...T ..>w ..>s .... ..T. .>.k ..~W W..w T...
    F.>k ...T ...w .~.s ..>w ..T. .o.k ..>W W..w T...
    F.>k ...T ..>. o... ..~w .>T. .w.k ..>W W..> T...
    F.~k ...T ..>. .>.. ...o ..T. .w.k ..>W W..> T...
    """,
    # Ember Pass. Twin mud pits before the central tabletop.
    """
    F..W w>.. s..~ ~T.. .k.. .>.W W... T..> k... T..> .k..
    F..W w.>. s..w .T.. >k.. .~wW W..> T... k..> T..o .k..
    F..W >.~. ...w .T.. >k.. w.wW W... T..~ k..> T... wk..
    F..W .... ...> .T.. .k.. wo.W W..> T... k..~ T..> wk..
    """,
    # Skyway. A quick double up front and a pair of late tabletops.
    """
    F.>k ...k ..wW .>.T ...s ..>o ..k. .>WW ..wT ...T ...> ....
    F.~k ...k ..wW >..T ..>s ..w. .>k. .~WW ..wT ..>T ..wo ....
    F..k ...k ..~W ...T ..>. ..w. >.k. .wWW ~..T ..>T ..w. .>..
    F.>k ...k ..>W ...T ..~. ..>. ..k. .wWW >..T ...T ..>. ....
    """,
    # Sunspoke Pro. A tabletop-to-kicker double between two jump walls.
    """
    F..T ..>k ..>T ...s ...W Ww.w T..> k...
    F.~T ..wk ..>T ...s ...W Ww.w T..> k...
    F>.T ..wk ..wT ..>. ..~W W.~. T..> k...
    F.>T ..>k ..wT ..>. ...W W>o. T..> k...
    """,
    # Pinecrest Pro. Three spaced crests before two bridge crossings.
    """
    F>k. ..T. .wT. .~k. .>k. ..WW .>.T ..w. .s..
    F>k. .>T. .wT. .wk. .~k. .>WW w..T ..w> .s..
    F.k. ..T. .>T. .wk. .~k. ..WW w>wT ..~. ....
    F>k. ..T. .~T. .>k. .>k. ..WW o.wT ...> ....
    """,
    # Neon Pier Pro. Side-by-side bumps interrupt three stunt lines.
    """
    F>.T ..ww k..> W.o. T..~ s..> WW.. .k.. >T.. >k..
    F.>T ..ww k..~ Ww>. T..> s..w WW~o .k.. .T.. .k..
    F.~T ..~. k..w Wwo. T..> ...w WW~> .k.. ~T.. wk..
    F..T ..>. k..w W.~. T..> ...> WW.~ .k.. >T.. wk..
    """,
    # Ember Pass Pro. Two doubles between alternating mud chicanes.
    """
    F.k. .>w~ T... W>.w T... k..~ T..> s..w WW.. ~T.. .k..
    F>k. ..w~ T..> Ww~w T..w k..> T..~ s..w WWo. wT.. >k..
    F.k. .>.~ T... Ww.> T..w k..w T..~ .... WW>. wT.. ~k..
    F.k. ..>. T..~ W.o. T... k..w T..> .... WW~. >T.. .k..
    """,
    # Skyway Pro. Early jump rows, a late double, and one last switch.
    """
    F>.k ..wT ...s ...T ...k ..w> k..w T..~ k... WWw. >T.. .k..
    F.~k ..wT ..>s ..>T ..wk ..w> k..w T..w k..~ WWww .T.. >k..
    F.>k ..~T .... ...T ..wk ..o. k..> T..w k..> WW~w .T.. wk..
    F..k ..>T .... ..>T ...k ..>. k..~ T..> k... WW.> .T.. wk..
    """,
]

def cooling_line(lanes, n):
    """Check that a clean route can connect pads at most eight cells apart.

    This checks topology, independent of physics and opponents. Start in lane
    three. Allow a single lane change per cell, lock the takeoff lane for two
    more cells, and do not rely on collecting a pad during flight. A roller
    section holds the lane until the first cell past the last roller.
    """
    reachable = {(2, 0, 0)}
    for step in range(2*n):
        i = step % n
        outgoing = set()
        for lane, flight, gap in reachable:
            for dest in range(4):
                if abs(dest - lane) > 1 or ((not step or flight) and dest != lane):
                    continue
                cell = lanes[dest][i]
                if cell == 'W' and dest != lane:
                    continue
                if cell in '~w':
                    continue
                next_gap = 0 if cell == '>' and not flight else gap + 1
                if next_gap <= 8:
                    lock = 2 if cell in 'kTos' else max(0, flight - 1)
                    outgoing.add((dest, lock, next_gap))
        reachable = outgoing
    return bool(reachable)


def pack():
    target = Path(__file__).resolve().parents[1] / 'plugins/moto/engine/src/states/courses.c'
    lines = ['''// Generated from design/courses.py, which contains the editable lane charts.
#pragma bank 255
#include <gb/gb.h>
#include <string.h>

extern uint8_t track[4][48];
extern uint8_t span;

static const uint8_t circuits[10][4][48] = {''']
    assert len(set(BOOK)) == 10
    for index, source in enumerate(BOOK):
        name = VENUES[index % 5] + (' Pro' if index >= 5 else '')
        n = 32 + 4*(index%5)
        lanes = [''.join(row.split()) for row in source.strip().splitlines()]
        assert len(lanes)==4
        lines.append('    { // %s (%d cells)' % (name,n))
        for lane,row in enumerate(lanes):
            assert len(row)==n and row[0]=='F' and row[-1]=='.' and row.count('F')==1, (name,lane,row)
            for i,c in enumerate(row):
                if c in 'kTs':
                    assert row[i+1:i+3] == '..', (name, lane, i, 'needs two flat landing cells')
                if c == 'o':
                    assert row[i+1] == '.', (name, lane, i, 'needs flip landing space')
            lines.append('        {' + ','.join(str(CELLS.index(c)) for c in row) + '},')
        # Regular ramps span the road. A split ramp leaves a level bypass.
        jumps = []
        split = []
        rollers = []
        paired = singles = 0
        for i, col in enumerate(zip(*lanes)):
            if 'k' in col or 'T' in col:
                assert len(set(col)) == 1, (name, i, 'split jump')
                jumps.append(i)
            if 's' in col:
                assert ''.join(col) == 'ss..', (name, i, 'keep lower two lanes clear')
                assert all(row[i+1:i+3] == '..' for row in lanes)
                split.append(i)
                jumps.append(i)
            if 'W' in col:
                assert len(set(col)) == 1, (name, i, 'split whoops')
                rollers.append(i)
            if 'w' in col:
                if col.count('w') == 1:
                    singles += 1
                else:
                    assert col.count('w') == 2 and 'ww' in ''.join(col), (name, i, 'paired bumps')
                    paired += 1
        # Treat each cluster of rollers as one terrain feature. Leave three
        # whole cells between sections in both classes, including the lap seam.
        profile = lanes[0]
        for i, cell in enumerate(profile):
            if cell not in 'kTWs' or (cell == 'W' and profile[i+1] == 'W'):
                continue
            for gap in (1, 2, 3):
                assert profile[(i+gap) % n] not in 'kTWs', (name, i, 'terrain spacing')
        assert len(split) == 1, (name, split)
        assert paired >= 2 and singles <= 2
        assert any(i + 1 in rollers for i in rollers), (name, 'needs six rollers')
        assert len(jumps) in (range(4, 8) if index < 5 else range(6, 11))
        assert n <= WIDTH
        if index == 0:
            assert split == [10]
            assert lanes[2][20:22] == 'WW'
            assert lanes[2][2] == 'k' and lanes[2].index('>') == 5
        if index == 2:
            assert lanes[2][12] == 'o'
        assert cooling_line(lanes,n), name
        assert all('>' in row for row in lanes)
        print(name, 'jumps',jumps,'split',split,'whoops',rollers,'bump pairs',paired,'cooling',[row.count('>') for row in lanes])
        lines.append('    },')
    lines.append('''};

void layout(uint8_t index) BANKED {
    if (index >= 10) index = 0;
    span = 32 + ((index < 5 ? index : index - 5) << 2);
    memcpy(track, circuits[index], sizeof track);
}
''')
    target.write_text('\n'.join(lines))

if __name__=='__main__':
    pack()
