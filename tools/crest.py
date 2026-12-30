"""Draw the launcher crest on an original 32-cell grid."""
from pathlib import Path
from PIL import Image, ImageDraw
from units import COLORS

PLUME = """
........#########....
......##caaaaaacc##..
....##bccaVVVVVUaac#.
...#bccaUUccccccUUac#
..#bcUUTbbbbbbbcUUac#
.#bcUUTdbcccbbbbbccU#
.#cUUTbccaUUUccbbbcU#
#bcUTbccUUUcccccbbbcc#
#cUUTccUccbbccccccbbc#
#cUUccUcbddddbbccbcbb#
#cUccUcbdbbbddbbcbdd#.
#cUcccbdbbddd##bdd##..
#bcUcbdbdd##...###....
.#cccbdd#.............
.#bccbd#..............
..#bbbd#..............
...#dbb#..............
....###...............
"""

HELM = """
.......#########......
.....##MWWWWWWLL##....
....#MLWiiiiiiWWLL#...
...#MLWiiiiiiiiiWLL#..
..#MLWiiiiiWiiiiiiWL#.
..#LWiLMWWBBWiiiLMWL#.
.#MWiLBBWWBBWiiiBBWL#.
.#LWiLBBWWBBWiiiBBWWL#
#MLLMLBBWWBBWiiiBBWWL#
#LMMSSBBWWBBWiiiBBWWL#
#MLMSMLLWWLLWiiiLMWWL#
#MMMLSMMLLLWWWWWWWWLL#
#MSMMSMMMM###########.
#MSMMSMS##NNNNNNNNNNN#
#SSMMSM#NNNNNNNNNNNNN#
#BSMSM#NNNNNNNNNNNNNN#
.#BSSS#NNNNNNNNNNNNNN#
.##BSS#NNNNNNNNNNNNNN#
...###NNNNNNNNNNNNNN#.
.....###############..
"""

SHIELD = """
..##########..
.#yWWWWWWWyg#.
#ygbbbbbbbbyg#
#ygbbbbbbbbyg#
#ygbbbyybbbyg#
#ygybgyygbyyg#
#ygggggggggyg#
#ygbggggggbyg#
#ygbbbbbbbbyg#
.#ygbbbbbbyg#.
..#yggbbggy#..
...#hgyyyh#...
....##hgh#....
......###.....
"""

BLADE = """
.......###.
......#WWL#
.....#WiWL#
....#WiWM#.
...#WiWM#..
..#WiWM#...
.#WiWM#....
.#WWM#.....
#hLM#......
#gg#.......
#PP#.......
.##........
"""


def crest(scale=8):
    image = Image.new("RGBA",(32*scale,32*scale))
    pen = ImageDraw.Draw(image)
    def mark(x,y,art):
        for j,row in enumerate(art.strip().split()):
            for i,c in enumerate(row):
                if c==".":
                    continue
                u,v = x+i,y+j
                assert 0<=u<32 and 0<=v<32, (u,v)
                pen.rectangle((u*scale,v*scale,(u+1)*scale-1,(v+1)*scale-1),fill=COLORS[0][c])
    mark(0,0,PLUME)
    mark(9,23,"""
        .################.
        #ECCCCCCCCCCCCCCC#
        #CCCAAAAAAAAACCAA#
        #AAASLLLLLLLLSAAA#
        #BSSSWWWWWWWWSSB#.
        .#BBSSSSSSSSSB##..
        ..#PP#......#PP#..
        ..####......####..
    """)
    mark(8,5,HELM)
    mark(0,18,SHIELD)
    mark(21,18,BLADE)
    mark(16,20,"yy....yy yy....yy ee....ee gg....gg")
    return image


if __name__=="__main__":
    crest().save(Path(__file__).resolve().parents[1] / "art" / "crest.png")
