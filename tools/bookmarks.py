"""Small company badges. The same emblems are stitched on the book and the field menu."""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image, ImageDraw
from units import Pixels

OUT=Path(__file__).resolve().parents[1]/'art'/'bookmarks.png'
CRESTS=[
"""
.....###.....
..###yyy###..
.#gyybbbyyg#.
.#gbbbWbbbg#.
.#gbbbWbbdg#.
.#gbWWWWWdg#.
.#gbbbWbddg#.
..#gbbWddg#..
..#gbbbddg#..
...#gbddg#...
....#gdg#....
.....#g#.....
......#......
""",
"""
.........###.
........#iW#.
.......#iWL#.
......#iWL#..
..#..#iWL#...
.#y##iWL#....
..#y#WL#.....
...#yg#......
..#rhgy#.....
.#rr#.#y#....
#g##...#.....
#y#..........
.#...........
""",
"""
.............
......####...
....##aWWW#..
...#aWUUUWW#.
..#aWUc###W#.
..#WUcb#..##.
.#Wacb#...#..
.#Wacb#......
#aaccbb#...##
#aacccbb###U#
#cccbbccUUac#
.##bbddbccb#.
...########..
""",
"""
....#####....
...#yWWyg#...
..#yWygyog#..
.#yWygggoo#..
.#Wyggyyoo#..
.#yggyygoo#..
.#ggyygoor#..
.#ygggooor#..
.#gggooorh#..
..#gooorh#...
...#gorh#....
....#####....
.............
""",
"""
.........###.
......###iv#.
....##iivvj#.
...#iivvv#j#.
..#ivvvv#jj#.
..#vvvv#vvj#.
..#vvv#vvj#..
..#vv#vvvj#..
..#v#jjjj#...
..##jjj##....
.#j####......
.##..........
.............
""",
"""
........##...
.......#WL#..
.#####..##...
.#ygg#..###..
.#Wa#...#y#..
.#Wa#####h#..
.#bbcbbbbb#..
.#bbbyggyhg#.
.#dbbdbbd#...
#gggggggggy#.
.#ML#..#ML#..
.#MS#..#MS#..
..##....##...
""",
"""
.........###.
.......##Wi#.
.....##iWWL#.
....#iiWWL#..
...#iiWL###..
..#iWWWLML#..
..#iWLLMM#...
.#iWLL###....
.#WLLLMM#....
#LLLMM##.....
#MML##.......
.###.........
.............
""",
"""
.....###.....
...##gyg##...
..#yyWWWyg#..
.#hgggggggh#.
.#RRoRyoRER#.
#RRRyygyoRER#
#RRgyyWyoRER#
.#ERgygoRhR#.
.#hgggggggh#.
..#gyyyyg#...
...###g##....
.....#o#.....
.....#r#.....
""",
"""
.............
..###...###..
.#RWR#.#RRE#.
#RWRRE#REEEC#
#WRRREEEEEEC#
#RREEEEEECCC#
#REEEEEECCCC#
.#EEEECCCCA#.
..#ECCCCCA#..
...#CCCCA#...
....#CCA#....
.....#A#.....
......#......
"""
]
DYES=[
    ('#abf6ff','#60c8fe','#3772bd'),
    ('#ffe3b4','#fb986c','#c54b41'),
    ('#cbfff2','#56e4d4','#228d9a'),
    ('#fff3b7','#ffbf62','#d57b3c'),
    ('#eeffbf','#a2df78','#4e9e77'),
    ('#f1deff','#ab9eed','#6852a5'),
    ('#ffe1ce','#ff9a95','#d24d66'),
    ('#fcdfac','#fe7144','#a82443'),
    ('#fff1bf','#efdfbc','#b27379')
]
INK='#261c37'
GOLD=('#fff5c2','#ffcf41','#d77627')
FADED=('#ebd2ad','#ceab88','#94655d')


def tab(k,state):
    # 25px-wide brass clasp, one-pixel selvedge. No texture resampling.
    tint=GOLD if state==1 else (FADED if state==2 else ('#ffd676','#253666','#161a3d'))
    a=Image.new('RGBA',(26,26))
    d=ImageDraw.Draw(a)
    for j in range(24):
        end=24-max(0,4-min(j,23-j))
        d.line((0,j+1,end,j+1),INK)
        d.line((0,j,end,j),INK)
        if 0<j<23:
            shade=tint[0 if j==1 else (2 if j>19 else 1)]
            d.line((1,j,end-1,j),shade)
            if 3<=j<20: d.point((end-1,j),tint[2])
            d.point((2,j),tint[2])
            if j%4<2: d.point((3,j),tint[0] if state else '#997258')
            if not state and j in (2,3,20,21): d.point((end-3,j),tint[0])
    d.line((5,2,18,2),tint[0] if state else '#4662a1')
    if not state:
        d.line((1,2,1,20),'#b96a3a')
        d.line((22,5,22,18),DYES[k][1])
    d.line((5,19,20,19),tint[2])
    d.line((6,20,20,20),tint[1] if state else '#44619a')
    if not state: d.line((2,22,19,22),'#cd894e')
    return a


def atlas():
    sheet=Image.new('RGBA',(len(CRESTS)*26,94))
    keys=set()
    for k,art in enumerate(CRESTS):
        shape=art.split()
        assert len(shape)==13 and all(len(row)==13 for row in shape), (k,shape)
        a=Pixels(0,0,size=(16,16,8))
        a.stamp(-6,-6,art)
        assert not a.overflow
        keys.add(a.im.tobytes())
        sheet.paste(a.im,(k*26,78))
        for state in range(3):
            t=tab(k,state)
            t.alpha_composite(a.im,(6,3))
            sheet.paste(t,(k*26,26*state))
    assert len(keys)==len(CRESTS)==len(DYES)
    return sheet


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    board=atlas()
    if args.check:
        with Image.open(OUT) as f:
            assert f.size==board.size and f.tobytes()==board.tobytes()
        print(f'{len(CRESTS)} company badges and {len(CRESTS)*3} parchment bookmarks match')
    else: board.save(OUT)
    if args.proof:
        bg=Image.new('RGB',board.size,'#39264a')
        bg.paste(board,(0,0),board)
        bg.resize((board.width*4,376),Image.Resampling.NEAREST).save(args.proof)
