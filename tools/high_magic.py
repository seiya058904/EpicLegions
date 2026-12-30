"""The wind court's detached props. Pixel clusters share the champion palette."""
import argparse
from pathlib import Path
from PIL import Image
from units import Pixels,ART
from champion_marks import draw as signs
from high_guards import pivot,disc,ROYAL,FIST,PRINCE,BEFORE,BETWEEN

BRACER="""
...######...
..#IIIIII#..
.#Iwwwwwwm#.
#IwwfFwwwm#.
#IwfIFFwwm#.
#IfifFFRwm#.
#wffFFRRwm#.
#wmFRRmmmm#.
.#mmRmmmmn#.
.#mnmmnnn#..
..#######...
"""
GLOVE="""
.......########.....
.....##IYYYYOOO##...
...##IYYO#YYYYOOO#..
..#IYYOO#IYYYYOOOO#.
..#YYOOO#OOggggggg#.
.#YYOOOg#gggAAAAAA#.
.#YOOOggg#########..
#YOOOggg#IYYYYYOOO#.
#YOOgggg#YOOOOOOOgg#
#OOggggg#OOOggggggg#
#Ogggggg#gggggAAAA#.
#gggggggg#########..
.#gggggg#YYOOOOOOg#.
.#ggggA#YOOOOOgggg#.
..#gggA#ggggggggg#..
...#gAA#gggAAAAA#...
....###A########....
.......#............
"""
WING="""
.......#######..
....###isYYOO##.
...#issll####...
..#slllq#lYOO#..
.#lllqqqqlYY#...
#lqqqKKKlg##....
.#qqqKK###......
..#####.........
"""
BODY="""
.......#####.....
.....##Isllq#....
....#lsqKKKKq#...
...#llqKNNNNNK#..
..##KKNNNNYgNN##.
##qKKKNNNNYgN#ss#
#qKKKNNNNNNNN#Oq#
.##qKKNNNNNNN###.
...#KKKNNNNN#....
....##KlNN##.....
....#n####n#.....
....##...##......
"""
FIRE="""
....#......
...#g#...#.
..#YYO###g#
.#YIYOgIg#.
.#YIOggY#..
#.YIYIYOg#.
#gYYIIIYO#.
#OIYIiYYO#.
.#YIiiYOA#.
.#gYYOgA#..
..##gA##...
....##.....
"""
TOWER="""
.####...###...####.
#IIII#.#III#.#IIIw#
#Iwww#.#Iww#.#Iwwm#
#Iwww###Iww###Iwwm#
#Iwwwwwwwwwwwwwwwm#
#Iwwwwwwwwwwwwmmmn#
.#wwwwwwmmmmmmnnn#.
..###############..
..#IYOOOOOOOgggg#..
..#gggggggggAAAA#..
..###############..
...#wwwwbbbbmmmm#..
...#wwwwbbbbmmmm#..
...#wwwwbbbbmmmm#..
...#wwwmbbbbmmmn#..
...#ffffwwwwbbbb#..
...#ffffwwwwbbbb#..
...#ffffwwwwbbbb#..
...#bbbbwwwmdddd#..
...#wwwwbbbbmmmm#..
...#wwwwbbbbmmmm#..
...#wwwwbbbbmmmm#..
...#wwwmbbbbmmmn#..
...#ffffwwwwbbbb#..
...#ffffwwwwbbbb#..
...#ffffwwwwbbbb#..
...#bbbbwwwmdddd#..
..################.
.#mmwwwwwwwwwwmmmn#
.#mmmmmmmmmmmmnnnn#
..################.
"""
WARN="""
.###########.
#IYYYYYYYYYg#
.#YOOOOOOOg#.
.#YOOOOOOOg#.
..#YOOOOOg#..
...#YOOOg#...
...#gOOgg#...
....#gAg#....
.....#g#.....
.....###.....
......#......
"""
PIN="""
...##....
..#YO#...
..#YO#...
##YOOg###
#YOOOOOg#
.#gOOOg#.
..#Ogg#..
..#g#g#..
..##.##..
"""
FEATHER="""
.......###
.....##Is#
...##Isl#.
..#lslq#..
..#qlq#...
.#qq##....
..##......
.#........
"""

def hand(a,k):
    if k==0:
        pivot(a,0,0,FIST,8,7,-12)
        return
    angle={1:-15,2:5,3:0,4:12,5:-7,6:-12,7:0}[k]
    pivot(a,-8,0,BRACER,5,5,angle)
    if k in (5,6):
        # Fingers buckle out of the fist. Emit three knuckles and the lifted thumb.
        for j,(x,y) in enumerate([(-1,-11),(8,-9),(12,-2),(11,7)] if k==6 else [(0,-9),(9,-6),(11,0),(10,5)]):
            start=(-2 if j==0 else 2,j*3-4)
            for r,c in [(3,'#'),(2,'g'),(1,'O')]:
                a.line(*start,x,y,c,r)
            a.line(*start,x,y-1,'Y')
        disc(a,0,0,6,'#gOOOOO')
        a.line(-3,-3,0,-5,'I')
        a.line(-2,-3,1,-4,'Y')
    else:
        pivot(a,2,0,GLOVE,9,9,angle,{'I':'i','Y':'I','O':'Y','g':'O','A':'g'} if k==7 else None)


def crow(a,k,fire=False):
    dy=(0,0,1,1,0,-1,-1,-1)[k]
    t=(3,19,39,57,31,0,-27,-12)[k]
    a.stamp(-7,dy-5,BODY)
    pivot(a,1,dy+1,' '.join(s[::-1] for s in WING.split()),13,5,t)
    if fire:
        replaces={'N':'Y','K':'O','q':'g','l':'Y','s':'i','n':'A','Y':'A','g':'A'}
        a.stamp(-7,dy-5,BODY,replaces)
        pivot(a,1,dy+1,' '.join(s[::-1] for s in WING.split()),13,5,t,replaces)
        pivot(a,-1,-1,FIRE,5,7,0)


def frame(index,side):
    a=Pixels(side,0,size=(32,32,16))
    a.colors=a.colors|ROYAL
    if index<8: hand(a,index)
    elif index<16: crow(a,index-8)
    elif index in (16,17):
        pivot(a,0,0,FIRE,5,6,(-12 if index==16 else 26))
    elif index==18: crow(a,1,True)
    elif index==19:
        crow(a,2)
        pivot(a,-6,4,FIRE,5,6,-68)
    elif index in (20,21,22,23): pivot(a,0,0,FEATHER,5,4,(index-21)*40)
    elif index==24: a.stamp(-10,-16,TOWER,{'b':'R','d':'J'})
    elif index==25: a.stamp(-6,-5,WARN)
    elif index==26: a.stamp(-7,-4,PRINCE)
    elif index==27: a.stamp(-4,-4,PIN)
    assert not a.overflow,(index,a.overflow)
    assert a.im.getbbox(),index
    return a.im


def build():
    # Ensure a fist can never vanish then jump back for a frame on reattachment.
    assert tuple(BEFORE[j-22] if j>=22 else BETWEEN[j-14]
                 for j in (22,23,14,24,15,25,16,26,17,27,18,28,19,29,20,30,21,31,32,33))==tuple(range(20))
    atlas=Image.new('RGBA',(256,272))
    signs(atlas)
    for side in range(2):
        unique=set()
        for i in range(28):
            icon=frame(i,side)
            atlas.paste(icon,(32*(i%8),128*side+32*(i//8)))
            unique.add(icon.tobytes())
        assert len(unique)==28,len(unique)
    return atlas


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--proof')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    out=build()
    target=ART/'wind_magic.png'
    if args.check:
        with Image.open(target) as old:
            assert old.size==out.size and old.convert('RGBA').tobytes()==out.tobytes()
    else: out.save(target,optimize=True)
    if args.proof:
        proof=Image.new('RGB',out.size,'#9195bb')
        proof.paste(out,(0,0),out)
        proof.resize((1024,1088),Image.Resampling.NEAREST).save(Path(args.proof))
    print('Wind magic - 28 native gestures on each side, keys 3 to 14, 11 insignia')
