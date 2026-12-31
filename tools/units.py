"""Epic Legions — draw the native one-pixel actor atlas, no input files.

Run with Python 3 and Pillow.  Set --proof for a temporary enlarged contact
sheet outside the imported artwork (useful when tuning pixel clusters).
"""
from pathlib import Path
from math import sin, cos, pi
import argparse
from PIL import Image, ImageColor, ImageDraw
from livery import costume
NAMES=("guard","bow","boar","mage","priest","titan")

ART = Path(__file__).resolve().parents[1] / "art" / "units"

# # ink, N visor, B penumbra, S/M/L/W steel, d/b/c/a livery.
BASE = {
    "#":"211c33", "N":"17142b", "B":"3b314b", "S":"626181",
    "M":"8899af", "L":"c1dce1", "W":"fff9dd",
    "r":"813d39", "h":"c87535", "g":"ffba39", "y":"fff388",
    "o":"ed5324", "u":"ff8c30", "e":"ffec60", "f":"f8b37c",
    "i":"ffffee", "v":"7ce699", "j":"23a49b", "t":"996044",
    "p":"d5905b", "P":"f2c183", "D":"553046", "J":"704439",
    "R":"f17f80", "F":"ffb59c",
}
LIGHT = dict(d="223476", b="2362c6", c="20b9dd", a="89f8ff",
             A="8b2350", C="dd2042", E="ff5448", X="344ab0",
             M="a19abb", L="d8cfe1", W="fff6e2", B="4b476d",
             V="b7fbe1", U="41eded", T="299abb", H="295981",
             z="807585", k="5a5068", Z="bbaa9c", Q="e7d1b3")
DARK = dict(d="78203f", b="bf3044", c="f95043", a="ffa768",
            A="942636", C="db441f", E="ff8f2f",
            S="44344f", M="695475", L="ac86a0", W="ffdeb1",
            V="ffefa3", U="ffb035", T="ff6233", H="a72b3a",
            z="6d5069", k="442f4e", Z="ae7982", Q="f2b890",
            v="ffe671", j="ec6242", N="180f26")
COLORS = [{k:ImageColor.getrgb("#"+v) for k,v in (BASE | m).items()} for m in (LIGHT,DARK)]
SIZES = ((64,32,28),(64,52,48))
ANIMS = (("idle",6),("walk",8),("charge",8),("attack",12),
         ("hit",3),("block",3),("death",5),("victory",3))
FRAMES = [(name, i) for name,n in ANIMS for i in range(n)]
assert len(FRAMES) == 48


class Pixels:
    """Local pixel grid at the actor's feet. Enemy artwork faces the opposite way."""
    def __init__(self, enemy, kind, portrait=False, size=None):
        self.enemy = enemy
        self.kind = kind
        w,h,base = (26,20,10) if portrait else (size or SIZES[int(kind == 5)])
        self.im = Image.new("RGBA",(w,h))
        self.pix = self.im.load()
        self.w,self.h,self.base = w,h,base
        self.colors = COLORS[enemy]
        self.overflow = set()
        self.portrait = portrait

    def p(self,x,y,c):
        x = self.w//2 + (x if not self.enemy else -x-1)
        y += self.base
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x,y] = self.colors[c]
        else:
            self.overflow.add((x,y))

    def stamp(self,x,y,data,change=None,mirror=False):
        for j,row in enumerate(data.strip().split()):
            for i,key in enumerate(row[::-1] if mirror else row):
                key = change.get(key,key) if change else key
                if key != ".":
                    self.p(x+i,y+j,key)

    def line(self,x0,y0,x1,y1,c,radius=0):
        steps = max(1,abs(x1-x0),abs(y1-y0))
        for j in range(steps+1):
            x = round(x0+(x1-x0)*j/steps)
            y = round(y0+(y1-y0)*j/steps)
            for dy in range(-radius,radius+1):
                for dx in range(-radius+abs(dy),radius-abs(dy)+1):
                    self.p(x+dx,y+dy,c)

# A single boot-height strip is visible below each hood. The crown and plume
# are separate layers, so the tip of the fabric can follow through.
STEEL = """
....######....
...#LWWWLL#...
..#MLWWWWWW#..
.#MLLWWBWLWS#.
.#LLLMMBWLWS#.
#LMSLMMBWLWSL#
#MMSLLLWWWWWW#
#SMM##########
#SS#NNNNNNNNN#
.##NNNNNNNNNN#
..#NNNNNNNNNN#
...##########.
"""
IRON = """
....######....
...#LMMLLM#...
..#MLMMMMLM#..
.#MMSMMSMSSS#.
.#MSMMMSSMSS#.
#MSMMSSSMMSSS#
#SMSghggggggh#
#BSS##########
#BS#NNNNNNNNN#
.##NNNNNNNNNN#
..#NNNNNNNNNN#
...##########.
"""
PLUME = """
......######...
....##caaacc#..
..##cbccccccc#.
.#bccccaacccb#.
#bccccbccbbbbb#
#cccbdbbbcdbd#.
#ccbbd##bbd##..
#cbbd#.###.....
#cbd#..........
.#bd#..........
..#d#..........
...##..........
"""
HORN = """
#......
#y#....
#Wy#...
.#Wg##.
.#Wyhh#
..#gyg#
...####
"""
HOOD = """
....######....
..##aVVVUa#...
.#aUUUUUVVV#..
.#UUUUUWWWVW#.
#aUUUUWiiiii#.
#UUUUWi####iW#
#UUUWi#NNNN#W#
#TUUW#NNNNNNN#
#TTW#NNNNNNNN#
.#TW#NNNNNNNN#
..##NNNNNNNN#.
....########..
"""
HAT = """
....####......
...#bbcb#.....
..#bcbbb#.....
.#bbdbbbg#....
#bbd#bbbgy#...
#bd##dbgyyg#..
.##.#bbbgdb#..
...#dbbbdddb#.
..#dbyygggggg#
.#gyybbdddddd#
#ybbdd########
#dd###........
.##...........
"""
HAT_BASE = """
....#####....
..##bdddd##..
.#bdNNNNNNN#.
.#dNNNNNNNNN#
.#dNNNNNNNNN#
..#NNNNNNNN#.
...########..
"""
MITER = """
.......##....
.....##yy#...
....#gWiiW#..
...#gWiigii#.
..#gWiiigii#.
.#LgWigggggW#
#WLgWiiigiiW#
#LLMgWiigiiW#
#MLLSgWWWggg#
.#MLLgghh##..
..#####......
"""
CLOTH = """
.#########.
#MMLLLLWWL#
#BMSMMMMMS#
.#########.
"""
SHIELD = """
.######.
#gyyyyg#
#gbbbbg#
#gbggbg#
#gbggbg#
.#gbbg#.
..#gg#..
...##...
"""
EVIL_SHIELD = """
.#.##.#.
#ghyyhg#
#ggbbgg#
#hbggbh#
#hbghbh#
.#hcch#.
..#gg#..
...##...
"""
QUIVER = """
...##.
.##WL#
#WL#L#
#LWLL#
.#rrh#
..#hp#
..#rh#
...##.
"""
MITT = """
.#.
#P#
.#.
"""
BOOT = """
.##.
#PP#
.##.
"""
WING = """
..#..
.#W#.
#WWL#
#WLL#
#LML#
.#ML#
..##.
"""


def eyes(a,x,y,mood,dist=3):
    for i in (0,dist):
        xx = x+i
        if mood == "sleep":
            a.line(xx-1,y+1,xx,y+1,"g")
        elif mood == "pain":
            a.p(xx-1,y,"e"); a.p(xx,y+1,"g")
        elif mood == "happy":
            a.p(xx-1,y+1,"y"); a.p(xx,y,"y"); a.p(xx+1,y+1,"y")
        elif mood == "strike":
            a.p(xx-1 if not i else xx+1,y,"g"); a.p(xx,y,"e"); a.p(xx,y+1,"e")
        else:
            a.p(xx,y,"e"); a.p(xx,y+1,"g")


def face(a,x,y,mood,wave,lean=0):
    # y is the lower edge of the visor, four pixels above the foot anchor.
    k = a.kind
    if k == 0:
        if a.enemy:
            a.stamp(x+3,y-12,HORN,mirror=True)
        else:
            plume = PLUME.strip().split()
            for row,s in enumerate(plume):
                phase = 0 if row<5 else wave-1
                a.stamp(x-15+phase,y-16+row,s)
        a.stamp(x-7,y-11,IRON if a.enemy else STEEL)
        if a.enemy:
            a.stamp(x-10,y-11,HORN)
    elif k == 1:
        a.stamp(x-7,y-11,HOOD)
        if a.enemy:
            a.stamp(x-9,y-11,HORN)
    elif k == 2:
        if a.enemy:
            a.stamp(x+1,y-10,HORN,mirror=True)
        else:
            a.stamp(x-11,y-10+wave//2,"....###.## .###EEE#CE #ECCCCCCC# #CA##AAAA# .##..####.")
        a.stamp(x-5,y-9,"""
            ....####..
            ..##LLWW#.
            .#MLLWWWL#
            #MLLSSLLM#
            #LMLLWWWW#
            #SM#######
            #M#NNNNNN#
            .#NNNNNNN#
            .#NNNNNNN#
            ..#######.
        """)
        if a.enemy:
            a.stamp(x-8,y-9,HORN)
    elif k == 3:
        a.stamp(x-6,y-6,HAT_BASE)
        hat_colors = dict(b="b",c="c",d="d") if a.enemy else dict(b="X",c="b",d="d")
        for row,s in enumerate(HAT.strip().split()):
            phase = 0 if row>6 else wave-1
            a.stamp(x-7+phase,y-15+row,s,hat_colors)
        if a.enemy:
            a.stamp(x-7,y-10,"#.... #g#.. .#gy# ..#hh ...##")
    elif k == 4:
        a.stamp(x-6,y-6,HAT_BASE,dict(b="M",d="L"))
        if a.enemy:
            a.stamp(x+2,y-14,HORN,mirror=True)
        a.stamp(x-7,y-15,MITER)
        if a.enemy:
            a.stamp(x-9,y-13,HORN)
        else:
            a.stamp(x-8,y-10,WING)
    if k==0:
        # Brow band, cheek guard and clasp in the same coordinates as the visor.
        a.stamp(x-6,y-7,'.gyg. gcbgh .hdh. ..h..')
        a.line(x-1,y-6,x+5,y-6,'g')
        a.p(x+2,y-6,'y')
    elif k==1:
        a.stamp(x-6,y-10,'.gg.. gyyg. .ghh. ..hg.')
        a.line(x-5,y-6,x-4,y-4,'b')
    elif k==2:
        a.line(x-3,y-5,x+2,y-5,'g')
        a.p(x-2,y-5,'y')
    elif k==3:
        a.stamp(x-4,y-9,'..y.. .yiy. ..g..')
    elif k==4:
        a.stamp(x-3,y-7,'.hgh. gcycg .hgh.')
    eyes(a,x+1 if k!=2 else x,y-3,mood)


def cape(a,x,y,wave,move,k):
    length = (9 if k==2 else 6)+(3 if move else 0)
    colors = ("H","T","U") if k==1 else ("A","C","E")
    tip = -1 if move else 1
    if k==2:
        tip = 0
    # Flowing cape is compact in idle, opening into two folds on the run.
    folds = [y+round(sin(i*.6+wave*1.2)+tip*i/length) for i in range(length+1)]
    for i,edge in enumerate(folds):
        a.line(x-2-i,edge,x-2-i,edge+2,"#",1)
    for i,edge in enumerate(folds):
        a.line(x-2-i,edge,x-2-i,edge+2,colors[1])
        a.p(x-2-i,edge,colors[2])
        a.p(x-2-i,edge+2,colors[0])


MOVES = (
    ((0,0),(-1,1),(-2,1),(-3,2),(-2,1),(4,-2),(5,-1),(5,0),(3,1),(1,1),(0,0),(0,0)),
    ((0,0),(-1,0),(-1,0),(-1,1),(-1,1),(-3,-1),(-2,-1),(-1,0),(0,0),(0,0),(0,1),(0,0)),
    ((0,0),(-1,0),(-2,-1),(-2,-2),(-1,-2),(3,-1),(4,1),(3,1),(2,1),(1,0),(0,0),(0,0)),
    ((0,1),(-1,1),(-1,0),(-1,-1),(0,-2),(2,-3),(3,-2),(3,0),(2,1),(1,1),(0,0),(0,0)),
    ((0,1),(0,0),(-1,-1),(-1,-2),(0,-3),(1,-4),(1,-3),(1,-2),(0,-1),(0,1),(0,1),(0,0)),
    ((-1,1),(-2,2),(-3,1),(-3,-3),(-2,-5),(2,-1),(4,5),(4,6),(4,5),(3,3),(2,2),(0,0))
)
# x, y and angle all change so the guard travels with the wrist.
SWORD = ((6,-6,-65),(7,-9,-87),(6,-13,-111),(5,-15,-130),(5,-15,-124),
         (6,-10,-29),(8,-6,9),(8,-5,19),(7,-5,16),(7,-4,9),(6,-4,-16),(6,-4,-43))
STRING = ((8,0),(8,1),(9,4),(10,7),(10,9),(10,0),(10,-1),(9,0),(9,0),(8,0),(8,0),(8,0))


def point(x,y,angle,length):
    return x+round(cos(angle*pi/180)*length), y+round(sin(angle*pi/180)*length)


def blade(a,x,y,angle):
    p,q = point(x,y,angle,2)
    t,u = point(x,y,angle,9)
    m,n = point(x,y,angle,8)
    a.line(x,y,p,q,"#",1)
    a.line(p,q,m,n,"#",2)
    a.line(m,n,t,u,"#",1)
    a.line(p,q,m,n,"M",1)
    a.line(p,q,t,u,"i")
    a.line(*point(p,q,angle-90,1),*point(m,n,angle-90,1),"W")
    a.p(p,q,"g")
    a.stamp(x-1,y-1,MITT)


def bow(a,x,y,pull,arrow,nocked=True):
    back = max(0,pull//4)
    top, low = (x-back-3,y-5),(x-back-3,y+6)
    a.line(*top,x-pull-1,y,"M")
    a.line(x-pull-1,y,*low,"M")
    arc = (top,(x-back,y-2),(x+1-back,y),(x-back,y+3),low)
    for p,q in zip(arc,arc[1:]):
        a.line(*p,*q,"#",1)
    for p,q in zip(arc,arc[1:]):
        a.line(*p,*q,"P")
    a.p(*top,"g"); a.p(*low,"g")
    if arrow:
        a.line(x-pull-1,y,x-pull+8,y-1,"#",1)
        a.line(x-pull-1,y,x-pull+8,y-1,"p")
        a.stamp(x-pull+7,y-3,".#.. #LM# #WWL# #M## .#..")
        a.stamp(x-pull-3,y-1,"#a#. .#ac .#bc #b#.")
        a.stamp(x-pull-2,y,MITT)
    elif nocked:
        a.line(x-2,y,x+2,y,"#",1)
        a.line(x-2,y,x+1,y,"P")
        a.stamp(x,y-1,"#L# #WL# #L#.")
    a.stamp(x-1,y-1,MITT)


def magic_staff(a,x,y,angle,energy,wave):
    tx,ty = point(x,y,angle,6)
    base = point(x,y,angle+180,4)
    a.line(*base,tx,ty,"#",1)
    a.line(*base,tx,ty,"p")
    a.stamp(x-1,y-1,MITT)
    if a.kind == 4:
        a.stamp(tx-3,ty-3,"""
            ...#...
            ..#y#..
            .##g##.
            #ygVgy#
            .##g##.
            ..#g#..
            ...#...
        """)
        if energy:
            a.line(tx-2,ty,tx+2,ty,"i")
            a.line(tx,ty-2,tx,ty+2,"i")
    else:
        a.stamp(tx-2,ty-5,"""
            .C...
            ..o..
            .Cuo.
            Couuo
            Cuyyu
            Couyo
            .#h#.
        """)
        if wave == 1 or energy:
            a.p(tx-1,ty-6,"u"); a.p(tx+2,ty-4,"C")
        if energy:
            a.stamp(tx-2,ty-4,"..y.. .gyg. gyyyg gyiiy .gyi. ..g..")


# A spare row in the four walking units provides four approach and four
# recovery poses. The contact key of every weapon remains frame 27.
EXTRA={
    0: ((-2,0),(-1,-1),(0,-2),(1,-2),(4,-1),(4,1),(3,1),(2,0)),
    1: ((-2,1),(-2,0),(-2,0),(-2,-1),(-3,-2),(-2,-1),(-1,-1),(1,0)),
    3: ((-2,-1),(-1,-2),(0,-2),(1,-3),(3,-3),(3,-1),(2,0),(1,1)),
    4: ((-1,-2),(0,-3),(0,-3),(1,-4),(1,-4),(1,-3),(0,-2),(0,0))
}
SWEEP=((5,-15,-115),(5,-15,-94),(6,-14,-71),(7,-12,-48),
       (7,-8,-8),(8,-5,17),(7,-4,18),(6,-4,-4))
NOCK=((10,10),(11,11),(11,12),(11,11),(10,-2),(9,1),(9,0),(8,1))
FLING=((9,-9,-101),(10,-9,-92),(10,-10,-69),(10,-10,-50),
       (10,-8,-24),(10,-7,-15),(9,-6,-21),(9,-5,-42))
PRAYER=((10,-8,-97),(9,-9,-87),(9,-10,-83),(9,-10,-76),
        (9,-9,-72),(9,-9,-68),(9,-7,-73),(9,-6,-77))


def recoil(a,k,x,y,sub):
    if k==0 and sub in (2,3,4):
        # A slim glint follows the upper edge rather than masking the sword.
        angle=SWEEP[sub][2]
        for j in range(8):
            u,v=point(x+3,y-10,angle-j*6,13)
            a.p(u,v,'i' if j<4 else 'U')
    if k==1 and sub in (2,3):
        for n in range(2):
            a.line(x+7+n*3,y-16-n,x+8+n*3,y-18-n,'y')


def wings(a,x,y,lift):
    # The three quills share an unbroken silhouette at every angle.
    if lift>=3:
        a.stamp(x-15,y-16-lift,"""
            .##........ .#i##...... .#iii##.... ..#iWii#... ##LWWiWW#..
            #WiLWWWg##. .#WWLWWgg#. ..#LLWgyyh# .#WWLLgygh# ..#LLLhh##.
            ...######..
        """)
    elif lift>=1:
        a.stamp(x-16,y-17,"""
            .###........ .#ii###..... ..#Wiii##... ###LLWWW##.. #iiWWWLgg##.
            .#WWLLgyyhh# ..##WWgygh#. ...#LLLhh#.. ....#####...
        """)
    else:
        a.stamp(x-15,y-14,"""
            ..#######.. .#iiWWWWW#. #iWLLWgyyh# .##WWLgghh# .#WWLLLhh#.
            #LL##LL##.. .##.###....
        """)
    a.stamp(x-9,y-13,'.##. #yy# #hg# .##.')


def halo(a,x,y):
    a.stamp(x-5,y-23,'.gggggyggg. yWi.....iWy .yyyyyyyyy.')


def tumble(a,k,x,y,i,mood,wave):
    # A fallen archer loses the bow and a loose arrow.
    a.stamp(x-8,-4,'..######.####. .#cbbdMMSMLdd# #acbbdbbSSSdd# .###########.')
    face(a,x-1,-2 if i==3 else -1,mood,wave)
    if k==0:
        a.stamp(x+3,-7,EVIL_SHIELD if a.enemy else SHIELD)
        blade(a,6,-3,0)
    elif k==1:
        a.stamp(x-11,-9,QUIVER)
        a.stamp(3,-6,'..###########.. .#PPhpppppPP#.. #p##########p#. #...........##. .MMMMMMMMMMMM..')
        a.line(6,-2,18,-3,'t')
        a.stamp(17,-5,'#.... #ML#. #iWL# #LM#. #....')
        a.stamp(x-2+i,-20,'..y.. .gyg. yyiyy .gyg. ..y..')
        a.p(x+7,-15,'i')
    else:
        a.line(3,-3,16,-2,'#',1)
        a.line(3,-3,16,-2,'p')
        if k==4: a.stamp(14,-6,'..#.. .#g#. #yig# .#g#. ..#..')
        else: a.stamp(14,-5,'.#.. #rg# #gh# .##.')
    for j in (0,1):
        u=x-12-j*4
        a.line(u,-5+j,u-1,-6+j,'Q')


def high_bow(a,x,y,draw,angle,nocked,release):
    """Build limbs around a raised wrist. The string remains tied to both tips."""
    f,g=cos(angle*pi/180),sin(angle*pi/180)
    def pt(u,v=0):
        return x+round(f*u-g*v),y+round(g*u+f*v)
    top,bottom=pt(-4,-6),pt(-4,6)
    grip=pt(-draw-1)
    a.line(*top,*grip,'M')
    a.line(*bottom,*grip,'M')
    spine=[top,pt(-1,-4),pt(0,-1),pt(0,2),pt(-1,4),bottom]
    for tone,width in [('#',1),('P',0)]:
        for u,v in zip(spine,spine[1:]): a.line(*u,*v,tone,width)
    a.p(*top,'g'); a.p(*bottom,'g')
    if nocked:
        tip=pt(8-draw)
        a.line(*grip,*tip,'#',1)
        a.line(*grip,*tip,'p')
        a.line(*pt(6-draw,-1),*tip,'W')
        a.line(*pt(6-draw,1),*tip,'L')
        a.stamp(grip[0]-2,grip[1]-1,MITT)
        a.p(*pt(-draw-3,-1),'a')
        a.p(*pt(-draw-3,1),'b')
    if release:
        for n in (-3,0,3):
            a.line(*pt(3,n),*pt(5,n+(n//3)),'y')
        a.p(*pt(2),'W')
    a.stamp(x-2,y+1,MITT)


def ordinary(a,state,i,raised=False):
    k = a.kind
    sub=i if state=='charge' else -1
    if sub>=0:
        i=(4,4,4,4,5,6,7,9)[sub]
        state='attack'
    move=state=='walk'
    strike, block = state=="attack", state=="block"
    wave = (0,1,2,1)[i%4]
    mood = "open"
    x,y,lean = 0,0,0
    if move:
        x = lean = 1
        y = (0,-1,-2,-1,0,-1,-2,-1)[i]
    elif state=="idle":
        y = (0,0,0,-1,-1,0)[i]
        if i==5:
            mood = "sleep"
    elif strike:
        x,y = EXTRA[k][sub] if sub>=0 else MOVES[k][i]
        if sub>=0: wave=(0,0,1,2,2,1,0,2)[sub]
        lean = 1 if 5<=i<=8 else 0
        mood = "strike" if 3<=i<=8 else "open"
    elif state=="hit":
        x = (-3,-2,-1)[i]; y = (-2,-1,0)[i]
        lean = -1
        mood = "pain"
    elif block:
        x = (-1,-2,0)[i]; y = (1,1,0)[i]
        mood = "strike"
    elif state=="victory":
        x = (0,0,1)[i]; y = (1,-4,-1)[i]
        mood = "happy"
    elif state=="death":
        x = (-2,-3,-4,-5,-6)[i]; y = (-2,0,1,2,3)[i]
        lean = -2
        mood = "pain" if i<2 else "sleep"
        if i>=3:
            tumble(a,k,x,y,i,mood,wave)
            return

    # A short two-pixel footfall. The back boot lifts between the contacts.
    if move:
        for f in (0,4):
            j = (i+f)%8
            px = (4,3,1,0,-3,-3,-2,1)[j]
            py = (0,0,0,0,0,-2,-3,-2)[j]
            a.line(px,py-2,x,y-4,"B",1)
            a.stamp(px-2,py-3,BOOT)
    else:
        z = y if state in ("victory","hit","death") or (strike and k in (3,4)) else 0
        z = min(0,z)
        reach = 1 if strike and 4<=i<=8 else 0
        back = min(x,0)-4-reach
        front = max(x,0)+1+reach
        a.line(back+2,z-2,x-2,y-4,"#",1)
        a.line(front+2,z-2,x+2,y-4,"#",1)
        a.stamp(back,z-3,BOOT)
        a.stamp(front,z-3,BOOT)
    cape(a,x,y-6,wave,move or lean>0,k)
    if k==1:
        a.stamp(x-11,y-10,QUIVER)
    tint = {0:dict(M="L" if not a.enemy else "b",S="M"),
            1:dict(L="U",W="U",M="T",S="T"),
            3:dict(L="b",W="c",M="b",S="d"),
            4:dict(L="W",W="i",M="W",S="g")}.get(k)
    a.stamp(x-5,y-6,CLOTH,tint)
    if k in (1,3,4):
        a.line(x-1,y-4,x+1,y-4,"g")
    if k==0:
        sx,sy,angle = SWEEP[sub] if sub>=0 else SWORD[i] if strike else (6,-4,-41-3*wave)
        if state=="victory":
            sx,sy,angle = 6,-10-i,-75
        elif state in ("hit","death"):
            sx,sy,angle = 5,-4,10
        elif block:
            sx,sy,angle = 7,-6,-78
        a.line(x+4,y-4,x+sx,y+sy,"#",1)
        if strike and i in range(1,5) and sub<2:
            blade(a,x+sx,y+sy,angle)
    if strike and sub>=0: recoil(a,k,x,y,sub)
    if k==4 and (state=="victory" or strike and 2<=i<9):
        wings(a,x,y,(-1,3,0)[i] if state=="victory" else (1,2,4,5,3,1,0)[i-2])
    face(a,x+lean,y-5,mood,wave,lean)
    if k==4 and (state=="victory" or strike and 4<=i<8):
        halo(a,x,y)
    if k==0:
        if not (strike and i in range(1,5) and sub<2):
            blade(a,x+sx,y+sy,angle)
        shield_x = (x+(5,4,1)[i] if block else x-8)
        if strike: shield_x-=(0,0,-1,-1,0,1,3,3,2,1,0,0)[i]
        shield_y = y-8-((4,3,1)[i] if block else 0)
        if move:
            shield_x += (0,-1,0,1,1,0,-1,-1)[i]
        a.stamp(shield_x,shield_y,EVIL_SHIELD if a.enemy else SHIELD)
    elif k==1:
        bx,pull = NOCK[sub] if sub>=0 else STRING[i] if strike else (9,0)
        by = -8
        if state=="victory":
            by = -11
        if strike and i>=8:
            a.stamp(x-9+i-8,y-11-(i-8),MITT)
        arrow = strike and i<5
        if not arrow:
            a.stamp(x-5-(2 if strike and i in (5,6) else 0),y-5,MITT)
        else:
            by = -6
        if raised:
            rise=(0,2,4,6,7,5,5,4,3,2,1,0)[i]
            if sub>=0: rise=(7,7,7,7,5,5,4,1)[sub]
            angle=(-4,-14,-25,-33,-38,-41,-39,-33,-28,-18,-9,-3)[i]
            hx,hy=x+bx,y+by-rise
            a.line(x+4,y-5,hx-1,hy+1,'#',1)
            a.line(x+4,y-5,hx-1,hy+1,'P')
            high_bow(a,hx,hy,pull,angle,arrow,sub<0 and i==5)
            if arrow: eyes(a,x+lean+1,y-8,mood)
            return
        bow(a,x+bx,y+by,pull,arrow,not strike or i>=10)
        if arrow:
            # Bowstring passes in front of the hood, behind the eye highlights.
            eyes(a,x+lean+1,y-8,mood)
        if strike and i in (5,6):
            # A few nocking sparks at the release point, then the fingertips relax.
            for dy in (-3,0,3):
                sx=x+bx+(6 if not dy else 4)+(i-5)*2
                a.line(sx,y+by+dy,sx+1,y+by+dy+dy//3,"y" if i==5 else "g")
            if i==5: a.p(x+bx+3,y+by,"W")
    elif k in (3,4):
        sx,sy,angle = 8,-5,-78
        if strike:
            sx = (9,9,9,10,10,9,9,9,9,9,9,9)[i]
            sy = (-5,-6,-7,-8,-9,-9,-7,-6,-5,-4,-4,-5)[i]
            angle = (-86,-91,-95,-95,-90,-36,-18,-19,-28,-49,-65,-80)[i]
            if k==4 and 4<=i<=7:
                angle = -79
        if sub>=0:
            sx,sy,angle=(FLING if k==3 else PRAYER)[sub]
        if state=="victory":
            sy = -9
        if state in ("hit","death"):
            angle = -33
        a.stamp(x-5,y-(6 if strike and i in range(2,8) else 5),MITT)
        a.line(x+3,y-4,x+sx,y+sy,"#",1)
        a.line(x+3,y-4,x+sx,y+sy,"P")
        magic_staff(a,x+sx,y+sy,angle,strike and 3<=i<=7,wave)
        if k==3 and strike and 2<=i<=4:
            # Three embers converge, the last one trailing the head of the wand.
            u,v=point(x+sx,y+sy,angle,6)
            t=(sub+2 if sub>=0 else i-3)
            for j in range(3):
                dx,dy=point(u,v-1,t*28+j*120,max(2,7-t))
                a.stamp(dx-1,dy-1,'.o. uyu .C.')
        if k==3 and state=="victory" and i>0:
            a.stamp(x+12,y-21-i,'oo.oo uyoyu uyyyu .uyu. ..o..')
            a.p(x+17,y-19+i,'e')

BOAR = """
.....###.####...
...##ppP#pPPp#..
..#pPPPPPPPPpp#.
.#pPppppppppppp#
#pppppppppppPpp#
#ppppppttpppPpp#
#tppppttttppppt#
.#ttptttJJttttJ#
..##JJJ#####JJ#.
....###....###..
"""
HOOVES = """
.##.
#pt#
#Jt#
.##.
"""
TUSKS = """
..#..#.
.#W##W#
#WWLLW#
#LWWW#.
.####..
"""


def lance(a,x,y,angle,length):
    # The spear shortens under foreshortening and reaches forward on impact.
    rear = point(x,y,angle+180,4)
    throat = point(x,y,angle,length-6)
    end = point(x,y,angle,length)
    a.line(*rear,*throat,"#",1)
    a.line(*rear,*throat,"p")
    a.line(*throat,*point(x,y,angle,length-3),"#",2)
    a.line(*point(x,y,angle,length-3),*end,"#",1)
    a.line(*throat,*point(x,y,angle,length-3),"M",1)
    a.line(*throat,*end,"i")
    a.stamp(x-1,y-1,MITT)


def rider(a,state,i):
    move = state in ("walk","charge")
    rush = state=="charge"
    strike = state=="attack"
    wave = (0,1,2,1)[i%4]
    x,y,ry,lean = 0,0,0,0
    angle = -33
    length = 11
    mood = "open"
    if state=="idle":
        if i==5:
            mood = "sleep"
        ry = -1 if i in (3,4) else 0
        angle += (1,2,0,-2,-3,-1)[i]
    elif move:
        y = (0,-1,-2,-2,-1,0,-1,-1)[i]
        ry = (0,0,-1,-1,0,1,1,0)[i]
        if rush:
            y=(0,-1,-3,-4,-3,-1,0,0)[i]
            ry=(1,1,0,-1,-1,-1,0,1)[i]
        lean = 2 if rush else 1
        if rush:
            angle = (-1,0,2,5,4,2,-2,-5)[i]
            length = 17
            mood = "strike"
    elif strike:
        x,y = MOVES[2][i]
        angle = (-30,-27,-20,-18,-9,3,7,8,5,-5,-20,-30)[i]
        length = (11,13,15,16,17,18,18,17,16,15,13,11)[i]
        lean = (-1,-1,-1,-1,0,2,2,1,1,1,0,0)[i]
        mood = "strike" if 3<=i<=8 else "open"
    elif state in ("hit","block"):
        x,y = ((-2,-1),(-1,0),(0,1))[i]
        lean = -2
        angle = -49
        mood = "pain"
    elif state=="victory":
        y = (0,-4,-1)[i]
        mood = "happy"
        angle = (-46,-67,-50)[i]
    elif state=="death":
        x,y = ((-2,-1),(-3,0),(-4,1),(-5,2),(-6,3))[i]
        mood = "pain" if i<2 else "sleep"
        angle = (-47,-37,-20,-10,-3)[i]
        lean = -i
        ry = (0,1,2,3,4)[i]

    for n,offset in enumerate((-4,-7,4,1)):
        step = (i+(0,3,6,2)[n])%8 if move else 0
        z = (0,-1,-2,-3,-2,-1,0,0)[step] if move else 0
        if state=="victory" or (strike and i in (2,3,4) and n>=2):
            z = y-1
        if state=="death" and i>2:
            z = -2
        lx = x+offset+((1,2,2,1,0,-2,-2,-1)[step] if move else 0)
        if rush:
            front=n>=2
            extension=(0,2,4,4,3,0,-2,-3)[(i+n%2)%8]
            lx=x+offset+(extension if front else -extension)
            z=(-1,-2,-3,-4,-2,0,0,0)[i]
            if not front: z=(0,0,-2,-4,-4,-2,-1,0)[i]
        a.line(x+offset+2,y-5,lx+2,z-2,'#',1)
        a.line(x+offset+2,y-5,lx+2,z-2,'t')
        a.stamp(lx,z-4,HOOVES,dict(p="t",t="J") if n in (0,2) else None)
    a.stamp(x-11,y-7+wave//2,".###. #p#t# .##J# ...#t#")
    bx = x-8
    by = y-11+(1 if rush else 0)
    a.stamp(bx,by,BOAR)
    a.stamp(x-7,by+1,".#####. #ycccg# #gbgbg# #gbbbg# .#ggg#. ..###..")
    px = x-2+lean
    py = y-10+ry
    cape(a,px+2,py-1,wave,rush or strike and 4<=i<=7,2)
    a.stamp(px-4,py-3,".######. #MLWLLM# #bcccbc# .#gbgg#. ..#LL#.. ...##...")
    face(a,px,py-1,mood,wave,lean)
    a.stamp(x-1,by,".#####... #pPPPP#.. #ppPPpp#. #pPppppp# #ppppppp# #ppppppp# pptppptt# .tttttt#. ..####...")
    a.stamp(x+5,by+4,TUSKS)
    snout_y=by+(2 if rush or strike and i in (2,3) else 3)
    a.stamp(x+7,snout_y,".###. #ffF# #R#R# .###.")
    if rush and i in [1,2,3,4]:
        a.line(x-15,by+7,x-12,by+7,'W')
        a.line(x-20,by+4,x-14,by+4,'Q')
    if a.enemy:
        a.stamp(x+2,by-1,"..###. .#hgg# #ccccb# .####.")
    if mood in ("pain","sleep"):
        a.line(x+2,by+4,x+4,by+4,"#")
    else:
        a.line(x+3,by+3,x+3,by+4,"#")
        a.p(x+4,by+3,"#")
    if rush or strike:
        a.line(x+1,by+2,x+3,by+3,"#")
    grip_x = x+4
    grip_y = y-11+ry
    a.line(px+1,py-2,grip_x,grip_y,"#",1)
    a.line(px+1,py-2,grip_x,grip_y,"b")
    if state=='death':
        grip_x+=i*3
        grip_y=(-14,-16,-15,-10,-5)[i]
        angle=(-33,-8,11,25,9)[i]
        length=10
        a.stamp(px+4,py-2,MITT)
    if strike and i in (5,6):
        a.line(x+20,grip_y-1,x+24,grip_y-2,'W')
        a.p(x+23,grip_y+3,'y')
    lance(a,grip_x,grip_y,angle,length)


# Floating masonry. The heart, muzzle, stone fists and free shards move on
# different beats; a heavy downstroke lands exactly on attack frame five.
STONE_BODY = """
.........#########........
......###ZQQQZZZZZ###.....
....##ZZQQQQQZZzZZZZZ#....
...#ZQQZZZZZZzzzzzzzzz#...
..#ZQQZZzzzzkkkzzzzkkkk#..
.#ZZzzzzkkkBBBBkkkkkkkBk#.
.#zzzzkkB#####BBBBBBBkkB#.
#zzkkkBB##kkk########BBBk#
#zzkkBB#zZzzkkBBBBBBB##Bk#
#zkkBBB#ZzzzkkkBBBBBBkkBk#
.#kkBB##ZzzzzzzzzzzzzzzB#.
..#BBB#Zzzzzzzzzzzzzzzk#..
...###ZzzzzzzzzzkkzzzzB#..
....#ZzzzzzzzzkBBBBkkk#...
....#zzzzkkkBBBBBBBBB#....
....#zzzkBBkkkBBBBkk#.....
.....#zkBkkkzzkkkkB#......
......#kBkkzzzkkB##.......
.......##BBBBBB##.........
.........######...........
"""
STONE_HEAD = """
.....#########.....
...##ZQQQQQQZZ#....
..#ZQQQZZZZZQQZ#...
.#ZQQZZzzZQQQQZZ#..
.#ZQZZzkkzZZZZZZZ#.
#ZQZZzkB#kzzzzzzz#.
#ZZzzkk#z#kkkzzzz#.
#Zzzkk#ZZz#########
#zzkk#ZZz#NNNNNNNN#
.#kk#ZZzk#NNNNNNNN#
..##Zzzkk#NNNNNNN#.
...#zzkkk#kzzzzzz#.
...#kkBB#zZQQQQQZ#.
....####ZzzZzzzZz#.
........#zzzzzzzk#.
.........########..
"""
SHOULDER = """
.....#######...
...##ZZQQQQZ#..
..#ZQQQQQZZZZ#.
.#ZQQZZZZZZZZ#.
.#ZZZzkZZZZzz#.
#ZZZzzkBzzzzz#.
#ZZzzkB#kzzzk#.
#zzzkB##kkkkk#.
#zzkB#..#####..
.#kk#..........
..##...........
"""
FIST = """
.....#######....
...##ZZQQQQZ#...
..#ZQQQQZZZZZ#..
.#ZQQZZzzzzzzz#.
.#ZQZZzkkkzZZz#.
#ZQZZzzkB#kzzzk#
#ZZZzzkB#Z#kkzk#
#ZZzzkk#ZZz#kkB#
#zzzzkk#ZZzkk#B#
.#zzzzk#ZzzkB##.
.#zzkkk#zzkkB#..
..#kkkB##kkB#...
...#########....
"""
SHARD = """
..##.
.#QZ#
#Zzk#
#zk#.
.##..
"""
CORE = """
.....U.....
....UVU....
.U.UVHVU.U.
.UU VHTHVUU.
..UVHVHVU..
...UVHVU...
....UVU....
....UHU....
.....U.....
""".replace(" ","")


def fist(a,x,y,bright,mirror=False):
    a.stamp(x-8,y-6,FIST,mirror=mirror)
    d = -1 if mirror else 1
    a.line(x-d*4,y+1,x-d*3,y+2,"k")
    a.line(x-d*3,y+2,x-d,y+2,"k")
    a.line(x-d*5,y+3,x-d*3,y+4,"k")
    if bright:
        a.line(x-d*4,y+1,x-d*3,y-1,"T")
        a.line(x-d*3,y-1,x-d,y-2,"U")
        a.line(x-d,y-2,x-d,y-4,"V")
        a.p(x,y+3,"V")


def titan(a,state,i):
    # Titans do not charge. Use those eight slots for the overhead windmill
    # and the return arc so the fist cannot jump straight through the head.
    arc = i if state=="charge" else -1
    if arc>=0:
        state = "attack"
        i = (4,4,4,4,8,8,9,10)[arc]
    move = state=="walk"
    strike = state=="attack"
    wave = (0,1,2,1,0,-1,-2,-1)[i%8] if move else (0,1,1,0,-1,-1)[i%6]
    x,y,lean = 0,wave,0
    eyes_open = True
    hand = (-13,-12+wave)
    far = (14,-14-wave)
    charged = False
    if move:
        hand = (-12+wave*2,-12+wave)
        far = (15-wave*2,-14-wave)
        lean = 1
    if strike:
        x,y = MOVES[5][i]
        hand = ((-12,-11),(-14,-12),(-17,-19),(-16,-28),(-11,-34),(16,-7),
                (19,-6),(19,-6),(16,-6),(7,-7),(-4,-9),(-9,-11))[i]
        if arc>=0:
            hand = ((-5,-39),(5,-41),(15,-36),(20,-23),
                    (14,-6),(10,-6),(1,-7),(-7,-10))[arc]
        far = ((14,-15),(15,-16),(14,-13),(13,-10),(14,-9),(13,-14),
               (15,-17),(16,-17),(17,-16),(17,-15),(16,-14),(15,-14))[i]
        lean = 3 if 4<i<10 else -1
        charged = 2<=i<=8
    elif state=="hit":
        x,y = (-2,-1,0)[i], (-2,0,1)[i]
        lean = -2
        hand = (-15,-14)
    elif state=="block":
        x,y = (-1,-2,0)[i], (1,2,0)[i]
        hand = ((-13,-20),(-15,-22),(-16,-19))[i]
        far = ((13,-19),(15,-21),(16,-19))[i]
        charged = True
    elif state=="victory":
        y = (0,-4,-1)[i]
        hand = [(-17,-25),(-9,-19),(-18,-32)][i]
        far = [(15,-24),(9,-20),(15,-31)][i]
        charged = True
    elif state=="death":
        x = -i
        y = (0,3,5,7,9)[i]
        eyes_open = i<2
        hand = (-14-i,min(-12+2*i,-6))
        far = (15+i,min(-14+3*i,-6))
        if i>=3:
            a.stamp(-12,-12+i,SHOULDER)
            a.stamp(4,-10+i,SHARD)
            a.stamp(-9,-20+i,STONE_HEAD)
            fist(a,*hand,False)
            fist(a,*far,False,True)
            return
    fist(a,*far,charged,True)
    a.stamp(x+5,y-31+wave,SHOULDER,mirror=True)
    a.stamp(x-13,y-28,STONE_BODY)
    if eyes_open:
        colors = dict(U="V",V="i",H="U") if charged else None
        a.stamp(x-3,y-22,CORE,colors)
        if not charged and wave>0:
            a.p(x+2,y-18,"i")
    a.stamp(x-19+lean,y-31-wave,SHOULDER)
    hx = x+lean-8
    hy = y-39
    if strike and 5<=i<=9:
        hy += 1
    if a.enemy:
        a.stamp(hx+13,hy+1,HORN,mirror=True)
    a.stamp(hx,hy,STONE_HEAD)
    a.stamp(hx+2,hy-1,"..#v... .#jvvj. jvjjjj. .j..j..")
    a.stamp(x-17+lean,y-32-wave,"..#..#.. .jvjjvj. vvvjjjjj jj..j..j .j.....j")
    if a.enemy:
        a.stamp(hx-2,hy+1,HORN)
    if eyes_open:
        for ex in (hx+11,hx+15):
            a.line(ex,hy+9,ex+1,hy+9,"U")
            a.line(ex,hy+8,ex+1,hy+8,"V")
        if charged or state=="hit":
            a.p(hx+12,hy+8,"N")
            a.p(hx+15,hy+8,"N")
            a.line(hx+11,hy+12,hx+15,hy+12,"#")
            a.line(hx+12,hy+13,hx+14,hy+13,"T")
    if strike and i in [5,6,7,8] and arc<0:
        # The arm swings across the core. Its plates stack as the fist lands.
        u,v=hand
        a.stamp(u-14,v-13,"""
            ....#########...... ..##QQQQQQZZZ##.... .#QQZZZZZVZZZzz##..
            #ZZZZZZZZUVzzzzzz#. #ZZzzz###zUVzzzzk#. #zz##QQQQQ#Uzzkkk#.
            #k#QQQQZZZZUT####.. .#QZZZZZZZZZVZZzz#. .#ZzzzzzzzzzzUzzzk#
            .#zzzzzzzzzzzzkkk#. ..#kkkkkkkkkkkkk#.. ...#############...
        """)
        for j in range(3):
            a.stamp(u-11+j*7,v-6+j%2,'..####.. .#QQQQ#. #QZZZZZ# #ZZZZzz# #ZZzzzz# #Zzzzzk# #zzzzkk# #zzzkkk# #kkkBBk# .#kBBk#. ..####..')
        a.stamp(u-13,v-4,'..###. .#QQQ# #QZZZ# #Zzzz# #zzzk# #zkkk# .#kk#. ..##..')
        if i in (5,6):
            for slope in (-1,1):
                z=u+10*slope
                a.line(z,v+5,z+slope*2,v+1,'U')
                a.p(z+slope*2,v,'V')
            a.line(u-12,v+5,u+10,v+5,'V' if i==5 else 'T')
        if i==6: a.stamp(u-18,v-9,SHARD)
    else:
        fist(a,*hand,charged)
    if state=='block':
        for d,(px,py) in [(-1,hand),(1,far)]:
            a.stamp(px-6,py-13,"""
....##.##....
..##QQ#QQ##..
.#QQQZ#QQZ##.
.#QZQZ#QZZQ#.
.#ZZZZ#ZZzZ#.
.#Zzzk#zkkz#.
#k#########k#
#zzZZZZZZzzk#
.#ZZZZzZZzkk#
.#zZzzzZzTkk#
..#kzzkkkVk#.
...######U#..
""",mirror=d<0)
    if state=='victory' and i==1:
        fist(a,*far,True,True)
        for ex in (hx+11,hx+15):
            a.line(ex,hy+8,ex+1,hy+9,"V")
            a.p(ex-1,hy+9,'U')
    if eyes_open:
        a.stamp(x-19,y-34-wave,SHARD)
        a.stamp(x+17,y-27+wave,SHARD)
        a.stamp(x-5,-7+wave,SHARD)
        a.stamp(x+5,-9-wave,SHARD)


def portrait(a):
    k = a.kind
    if k==5:
        a.stamp(-12,1,SHOULDER)
        a.stamp(1,2,SHOULDER,mirror=True)
        if a.enemy:
            a.stamp(5,-9,HORN,mirror=True)
        a.stamp(-9,-10,STONE_HEAD)
        a.stamp(-3,6,CORE)
        if a.enemy:
            a.stamp(-12,-9,HORN)
        for x in (2,6):
            a.line(x,-1,x+1,-1,"U")
            a.line(x,-2,x+1,-2,"V")
    else:
        xx = 1 if k==0 else -1
        yy = (6,4,1,5,5)[k]
        face(a,xx,yy,"open",1)
        if k==0:
            a.stamp(-9,2,SHIELD if not a.enemy else EVIL_SHIELD)
            blade(a,6,6,-46)
        elif k==1:
            a.stamp(-12,-4,QUIVER)
            bow(a,8,2,0,False)
            a.stamp(-7,3,".########. #TTUUUUUU# #TUUUUUUU# #TUUUTTTT# #TTTTTTTT#")
        elif k==2:
            a.stamp(-9,1,BOAR)
            a.stamp(4,4,TUSKS)
            a.p(2,4,"#"); a.p(2,5,"#")
            lance(a,5,1,-46,9)
        elif k==3:
            a.stamp(-6,5,".########. #ACCEEEEE# #AAACCCCC# #bbbbbbbb#")
            magic_staff(a,8,4,-77,False,0)
        else:
            a.stamp(-6,5,".########. #giWWWWig# #gWiggiWg# #giWiiWig#")
            magic_staff(a,8,4,-77,False,0)


def make_atlas():
    # The second half of the atlas holds a white silhouette for hit feedback.
    # Nearest filtering, no mipmaps. One texture keeps draw calls batchable.
    atlas = Image.new("RGBA",(2048,1388))
    for k in range(6):
        for e in range(2):
            start_y = k*192+e*3*SIZES[k==5][1]
            for j,(name,i) in enumerate(FRAMES):
                a = Pixels(e,k)
                costume(a,NAMES[k],name,i)
                (rider if k==2 else titan if k==5 else ordinary)(a,name,i)
                assert not a.overflow, (k,e,name,i,a.overflow)
                x,y = j%16*a.w,start_y+j//16*a.h
                atlas.paste(a.im,(x,y))
                atlas.paste((255,255,255,255),(x+1024,y,x+1024+a.w,y+a.h),a.im)
            a = Pixels(e,k,True)
            costume(a,NAMES[k],"idle",0)
            portrait(a)
            atlas.paste(a.im,((2*k+e)*26,1368))
    for e in range(2):
        for j,(name,i) in enumerate(FRAMES[14:34]):
            a=Pixels(e,1)
            costume(a,"bow",name,i)
            ordinary(a,name,i,True)
            assert not a.overflow,(e,name,i,a.overflow)
            slot=j+20*e
            x,y=slot%16*64,1272+(slot//16)*32
            atlas.paste(a.im,(x,y))
            atlas.paste((255,255,255,255),(1024+x,y,1088+x,y+32),a.im)
    return atlas


def proof():
    sample = Image.new("RGB",(342,244),"#f7d9b9")
    for k in range(6):
        for row,(e,name,i) in enumerate([(0,"idle",0),(1,"idle",0),
                                         (0,"attack",4),(0,"attack",5)]):
            a = Pixels(e,k)
            (rider if k==2 else titan if k==5 else ordinary)(a,name,i)
            px = (28,79,132,185,236,302)[k]
            py = 50+52*row
            ImageDraw.Draw(sample).ellipse((px-9,py-1,px+9,py+1),fill="#b78081")
            sample.paste(a.im,(px-32,py-a.base),a.im)
        for e in range(2):
            a = Pixels(e,k,True)
            costume(a,NAMES[k],"idle",0)
            portrait(a)
            px = (28,79,132,185,236,302)[k]
            sample.paste(a.im,(px-26+e*26,218),a.im)
    return sample.resize((1368,976),Image.Resampling.NEAREST)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof",type=Path,help="save enlarged comparison to this path")
    parser.add_argument("--check",action="store_true",help="verify the checked-in atlas without writing")
    args = parser.parse_args()
    source = ART / "legions.png"
    generated = make_atlas()
    if args.check:
        with Image.open(source) as actual:
            if (actual.size != generated.size or actual.mode != generated.mode or
                    actual.tobytes() != generated.tobytes()):
                raise SystemExit("Atlas differs from the actor source")
        print("PASS: 616 actor slots in bounds, 12 portraits, lossless atlas match")
    else:
        generated.save(source)
    if args.proof:
        proof().save(args.proof)
