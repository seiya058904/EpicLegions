"""Two distinct strongholds per island, built to the original flag and gate sockets."""
from math import sin, cos, tau
import landscape as l
import court
import skyline as sky
from keeps import (INK,BRASS,WOOD,ICE,RUBY,JADE,IRON,SNOW,CREAM,SUN,ROSE,FLAME,
                   prism,arch_light,peak,star,gem,eave,crest)
from court import GOLD
from island_roofs import cap,CHALK,MOON,LEAF,AQUA,INDIGO,SAND
from stations import disc,blossom,PEACH,WHITE

STONE=[CHALK,SAND,INDIGO,CHALK,MOON,MOON,RUBY,SNOW]


def twin(d,rise,roof,p):
    for x in (11,65):
        prism(d,x-7,104,15,26,p)
        peak(d,x,104,10,rise,roof)
        arch_light(d,x,112,2,7)


def staff(d,y=81):
    d.box(37,60,3,y-58,INK)
    d.box(38,60,1,y-60,SUN)
    disc(d,38,60,3,INK,BRASS[3],CREAM)


def airwreck(d,damage):
    # Both guy wires remain tense at first. The last impact leaves a broken
    # davit with scraps of the envelope stitched to its upper cable.
    d.box(0,25,80,58,(0,0,0,0))
    if damage==1:
        for j in (0,1):
            d.line(INK,23+j,88,19+j,63)
            d.line(INK,49+j,89,46+j,66)
        d.poly(INK,14,56,18,46,27,41,41,39,53,43,56,49,59,66,54,62,54,70,49,65,45,72,43,68,37,74,25,73,17,69)
        d.poly(RUBY[3],15,56,19,47,27,43,40,40,51,44,55,50,57,63,53,60,53,67,49,63,45,69,44,66,37,73,24,71,18,68)
        d.poly('ffddae',16,61,21,48,32,42,40,41,28,47,21,65,21,69,18,68)
        d.poly(CREAM,25,71,32,55,46,43,50,44,39,59,34,72)
        d.poly('ffcc99',41,68,52,52,55,50,55,55,45,68,44,65)
        d.line(RUBY[1],34,71,40,70,42,68)
        d.poly(INK,22,51,26,54,28,51,27,57,25,58,24,56)
        prism(d,23,72,18,5,BRASS)
        return
    d.poly(INK,20,89,15,64,21,60,25,65,27,89)
    d.poly(WOOD[3],21,88,17,65,20,62,23,66,25,88)
    d.line(WOOD[5],18,65,22,85)
    d.poly(INK,37,88,46,71,52,72,44,90)
    d.poly(WOOD[2],39,88,47,73,50,73,43,89)
    d.line(WOOD[4],41,86,47,72)
    d.line(INK,10,86,17,67,20,67,31,72,39,73,49,71,55,76,62,77)
    d.line(WOOD[3],12,85,17,70,22,68,31,73,39,74,49,72)
    d.poly(INK,20,67,32,71,41,72,39,80,36,78,34,84,31,81,28,86,27,75,23,79)
    d.poly(RUBY[3],22,69,33,73,39,73,38,78,36,76,34,82,31,79,29,83,28,73,24,77)
    d.poly(CREAM,27,71,32,73,30,80,29,81)
    d.line(RUBY[5],22,69,26,71,33,73,39,73)
    d.line(CREAM,34,74,33,80)
    d.line(INK,53,75,53,84)
    d.poly(ROSE,54,76,59,77,56,83)
    for x,y in [(18,65),(49,72)]:
        prism(d,x-4,y-2,10,5,WOOD)


def windport(d,p):
    twin(d,13,RUBY,p)
    prism(d,17,100,43,23,p)
    for s in (-1,1):
        for j in (0,1):
            d.line(INK,38+s*15+j,71,38+s*9+j,91)
        d.line(INK,38+s*8,89,38+s*29,85)
        for u in [18,24]:
            x=38+u*s
            d.poly(ROSE,x-2,88,x+2,88,x,93)
    prism(d,23,88,31,9,WOOD)
    prism(d,27,97,23,12,BRASS)
    for x in [28,38,48]: disc(d,x,94,2,INK,CREAM,SUN)
    sky.balloon(d,38,58,22,(INK,'a51e3a',RUBY[3],RUBY[4]))
    prism(d,16,106,45,6,WOOD)
    star(d,38,115,5,BRASS[4])


def crop(d,p):
    twin(d,12,RUBY,p)
    prism(d,18,100,41,27,p)
    # Three sheaves, with solid centres so each grain reads at 1x.
    for k in [-1,1,0]:
        u=38+8*k
        v=96+3*abs(k)
        d.line(INK,u-3,100,u+13*k-3,v-28)
        for n in range(6):
            x=u+2*k*n
            y=v-6*n
            for s in (-1,1):
                a=s*7+k*2
                d.poly(INK,x,y+5,x+a,y+1,x+a+s*2,y-6,x+a,y-6,x+k,y-4,x-s,y)
                d.poly(BRASS[2],x,y+3,x+a-s,y,x+a+s,y-5,x+k,y-3)
                d.poly(SUN,x,y+1,x+a-s,y-1,x+a+s,y-5,x+k,y-3)
                d.line(CREAM,x+s*3,y-3,x+a,y-5)
        x=u+12*k
        d.poly(INK,x-4,y-4,x+3*k,y-13,x+5,y-4,x,y)
        d.poly(SUN,x-3,y-4,x+3*k,y-10,x+4,y-4,x,y-1)
        d.line(CREAM,x-2,y-4,x+3*k,y-10)
    prism(d,19,99,38,18,BRASS)
    prism(d,16,95,45,9,RUBY)
    gem(d,38,100,5,5,BRASS)


def checks(d,x,y,w,h,p,cell=4):
    d.box(x-1,y-1,w*cell+2,h*cell+2,INK)
    for j in range(w):
        for k in range(h):
            d.box(x+j*cell,y+k*cell,cell,cell,p[(j+k)%2])


def chess(d,p):
    prism(d,15,96,48,30,p)
    l.merlons(d,12,89,5,False)
    for x in [13,63]:
        prism(d,x-11,102,23,25,CHALK)
        checks(d,x-8,106,4,4,(INDIGO[1],CHALK[4]))
        court.stamp(d,x-9,80,court.HORSE,court.NIGHT,x<38)
        prism(d,x-12,99,25,6,BRASS)
    court.pawn(d,38,87,9,court.PAWN,True)


def blossom_gate(d,p):
    prism(d,12,101,54,24,p)
    for s in (-1,1):
        for n in range(3):
            x=38+s*28
            d.line('5a214d',x+n,117,x+n,94,38+s*17+n,81)
        for t in [-1,1]:
            l.shrub(d,x+t*4,94,7,court.ROSE[1:])
            for j in range(5):
                blossom(d,x+l.R(-7,7),l.R(87,94),PEACH[4+l.R(0,1)])
            u=x+5*t
            for j in range(6):
                d.box(u,99+j*3,1,4,LEAF[2])
                d.box(u-1+j%2*2,99+j*3,2,2,LEAF[3])
    for k in (0,1):
        y=103-k*21
        prism(d,24+3*k,y-8,29-6*k,21,p)
        for j in [-1,0,1]: arch_light(d,38+j*7,y+3,1,5)
        eave(d,38,y-3,26-6*k,13,RUBY)
    d.box(37,55,3,15,INK)
    star(d,38,56,4,SUN)


def stage(d,p,color,side):
    x=38
    d.egg(x,84,30,27,INK)
    d.egg(x,84,29,26,BRASS[3])
    d.egg(x,84,26,25,BRASS[5])
    d.egg(x,84,25,23,INDIGO[1])
    d.box(10,85,57,39,INDIGO[1])
    for s in [-1,1]:
        for k in range(3):
            u=38+s*(27-k*6)
            d.poly(color[1],u,83,x,60,x+22*s,68,x+s*28,102,x+s*32,116,x+s*16,120)
            d.poly(color[2+k],x,60,x+s*(15+k*5),69,x+s*(25+k),81,x+s*(18+k*3),95)
            d.line(color[5],x,60,x+s*(12+k*2),68,x+s*(18+k*2),83)
        u=x+s*28
        prism(d,u-6,74,13,49,p)
        prism(d,u-9,71,19,7,BRASS)
        star(d,u,64,5,SUN)
        prism(d,u-8,96,17,24,color)
        for j in range(6): d.box(u-6,99+3*j,13,1,color[4])
        for j in [93,118]: prism(d,u-10,j,21,6,BRASS)
    prism(d,18,113,41,7,BRASS)
    if side: star(d,38,55,6,SUN)


def scissors(d,x,y,r):
    for s in (-1,1):
        for h,c in ((2,INK),(1,BRASS[4]),(0,BRASS[5])):
            for j in range(-h,h+1):
                d.line(c,x+s*r+j,y-r,x-s*r+j,y+r)
        disc(d,x+s*r,y-r,r//2+1,INK,SUN,CREAM,BRASS[3],INK)
    disc(d,x,y,3,INK,SUN,WHITE)


def tailor(d,p):
    stage(d,p,RUBY,True)
    scissors(d,38,96,11)

def gothic(d,p):
    prism(d,11,77,55,48,p)
    peak(d,38,79,30,31,p)
    peak(d,38,82,21,27,p)
    d.poly(INK,20,78,38,61,57,78,57,115,20,115)
    d.box(18,83,41,32,INDIGO[1])
    for x in (8,68):
        prism(d,x-5,79,11,45,p)
        peak(d,x,86,7,25,p)
        arch_light(d,x,99,2,10)
        prism(d,x-7,114,15,8,p)
    for s in (-1,1):
        d.line(SUN,38,60,38+s*12,77,38+s*22,86,38+s*31,79)
        court.diamond(d,38+s*21,85,3,CREAM)


def beacon(d,p):
    gothic(d,p)
    # Hanging brass cage, fluted panes and a blue glass centre.
    disc(d,38,72,6,INK,BRASS[3],CREAM,INK)
    d.poly(INK,23,83,38,70,53,83,52,104,38,114,24,104)
    d.poly(BRASS[3],24,82,38,72,52,82,50,103,38,112,26,103)
    d.line(CREAM,25,82,38,73,47,80)
    d.box(23,82,31,21,INK)
    for x in (25,32,39,46):
        d.box(x,83,6,19,SUN)
        d.box(x+1,83,5,18,CREAM)
        d.box(x+1,84,3,14,WHITE)
    for y in (79,101): prism(d,21,y,35,5,BRASS)
    for r,tone in [(9,INK),(8,BRASS[4]),(6,INK),(5,ICE[3]),(3,ICE[4])]:
        court.diamond(d,38,92,r,tone)
    d.line(WHITE,35,91,38,88,40,90)
    disc(d,38,112,3,INK,SUN,CREAM)
    star(d,38,46,4,SUN)


def solar(d,x,y,r):
    for j in range(12):
        a=tau*j/12
        p=[(x+round((r+k)*cos(a+t)),y+round((r+k)*sin(a+t))) for k,t in ((-2,-.15),(6,0),(-2,.15))]
        d.poly(SUN,*p)
    disc(d,x,y,r,INK,BRASS[3],SUN,BRASS[4])
    d.egg(x-2,y-2,r//2,r//2,CREAM)


def temple(d,p):
    prism(d,12,85,53,37,p)
    d.egg(38,85,28,27,INK)
    d.egg(38,84,26,25,BRASS[3])
    d.egg(38,84,24,23,RUBY[1])
    for s in [-1,1]:
        v=38+28*s
        crest(d,38,90,s,[(15,21),(24,28),(34,13),(38,-5),(33,-21),(29,-23),(32,-3),(27,7)],INK)
        crest(d,38,90,s,[(17,21),(24,26),(33,12),(37,-5),(32,-20),(34,-3),(30,7)],BRASS[3])
        d.line(CREAM,v+5*s,76,v+7*s,91,v+s,104,v-8*s,111)
        prism(d,v-6,118,13,15,p)
        prism(d,v-9,115,19,6,BRASS)
    prism(d,13,110,51,9,BRASS)


def hearth(d,p):
    temple(d,p)
    sky_color={'#':INK,'y':SUN,'g':BRASS[2],'w':CREAM,'a':FLAME}
    court.stamp(d,28,68,"""
........#....
......#y#....
..#..#ww#..#.
..#y#wwy#.#y#
.#wywwyy##ay#
.#wwyyyyyayg#
#wwyyyyyaagg#
#wwyywaaaaag#
#yyyywwaagga#
.#gyywwyagga#
..#ggyyaggg#.
...#gggggg#..
....######...
""",sky_color,False,2)
    star(d,38,58,4,SUN)


def royal(d,x,y,p):
    prism(d,x-13,y,27,5,BRASS)
    d.poly(INK,x-17,y-19,x-7,y-12,x,y-23,x+8,y-12,x+17,y-19,x+13,y+1,x-13,y+1)
    d.poly(BRASS[3],x-15,y-16,x-7,y-9,x,y-21,x+8,y-9,x+15,y-16,x+12,y-1,x-12,y-1)
    d.line(CREAM,x-14,y-14,x-8,y-8,x,y-20,x+8,y-8,x+14,y-14)
    gem(d,x,y-9,5,7,p)
    for j in (-1,1):
        court.diamond(d,x+j*10,y-5,2,p[0])
        court.diamond(d,x+j*10,y-5,1,p[4])
        disc(d,x+j*16,y-18,2,INK,SUN,CREAM)
    star(d,x,y-23,4,SUN)


def pools(d,p):
    prism(d,7,103,63,18,p)
    prism(d,18,95,41,9,BRASS)
    for x in (12,64):
        prism(d,x-7,83,15,36,p)
        disc(d,x,84,9,INK,BRASS[3],BRASS[4],CREAM)
        prism(d,x-9,82,19,5,BRASS)
        arch_light(d,x,94,3,9)
        l.shrub(d,x,107,7,court.JADE[1:])
        prism(d,x-8,112,17,6,p)
    for x in [27,44]:
        d.box(x,81,6,30,ICE[1])
        d.box(x+1,81,4,31,AQUA[4])
        d.box(x+1,81,1,31,AQUA[5])
    for x in (18,26,34,42,50,58):
        d.egg(x,118,9,4,'ce87c1')
        d.egg(x,115,7,4,'ffcfda')
        d.box(x-3,111,6,2,WHITE)


def palace(d,p):
    pools(d,p)
    royal(d,38,80,PEACH)


ROOFS=[windport,crop,chess,blossom_gate,tailor,beacon,hearth,palace]


def deck(d,i):
    p=l.c
    prism(d,12,104,53,24,p)
    if i==0:
        twin(d,12,ICE,p)
        cap(d,38,98,20,ICE)
        for x in (10,66):
            d.box(x,74,2,16,WOOD[1])
            sky.balloon(d,x,69,8,(INK,ICE[2],ICE[3],ICE[4]))
            d.box(x-4,79,9,4,WOOD[2])
            d.box(x-3,79,7,2,BRASS[4])
    if i==1:
        prism(d,23,82,31,36,CHALK)
        peak(d,38,86,19,16,ICE)
        arch_light(d,38,103,3,10)
        for x in (13,63):
            prism(d,x-8,104,17,19,BRASS)
            for j in [-3,0,3]:
                court.stalk(d,x+j,108,22-abs(j)*2,j*2)
            prism(d,x-9,110,19,6,ICE)
    if i==2:
        for x,y in [(38,72),(12,92),(64,92)]:
            checks(d,x-8,y+6,4,(116-y)//4,(ICE[1],SNOW[4]))
            prism(d,x-12,y,25,11,MOON)
            for off in (-8,0,8): prism(d,x-3+off,y-5,7,10,SNOW)
            prism(d,x-13,y+9,27,5,BRASS)
    if i==3:
        for x in (18,58):
            prism(d,x-9,89,19,31,p)
            for y in (84,100):
                eave(d,x,y,17,13,JADE)
                arch_light(d,x,y+4,2,6)
        for x in [4,68]:
            l.shrub(d,x,119,8,court.ROSE[1:])
            for j in range(6): blossom(d,x+l.R(-4,4),l.R(110,118),PEACH[5])
        prism(d,26,96,25,5,RUBY)
        for x in (28,47): prism(d,x,100,4,13,RUBY)
    if i==4:
        stage(d,p,ICE,False)
        for j in [-1,1]:
            x=38+8*j
            prism(d,x-6,86-j*6,13,19,RUBY if j!=1 else ICE)
            for k in range(4): d.box(x-4,89-j*6+k*4,9,1,CREAM)
            for y in (83,103): prism(d,x-8,y-j*6,17,5,BRASS)
    if i==5:
        gothic(d,ICE)
        d.paste(sky.bell(0),14,74)
    if i==6:
        temple(d,ICE)
        solar(d,38,86,14)
    if i==7:
        pools(d,SNOW)
        star(d,38,78,21,BRASS[1])
        star(d,38,78,19,SUN)
        star(d,38,78,12,CREAM)
        gem(d,38,77,6,10,ICE)
    staff(d,[81,73,68,97,71,72,67,65][i])


def verge(d,i,side):
    p=RUBY if side else ICE
    if i==0:
        for x,y in [(3,164),(15,163),(8,151)]:
            prism(d,x,y,13,14,WOOD)
            d.line(CREAM,x+2,y+2,x+10,y+10)
            d.line(SUN,x+2,y+10,x+10,y+2)
    elif i==1:
        for x in [10,18]:
            disc(d,x,169 if x==18 else 165,9,INK,BRASS[2],SUN,CREAM,BRASS[2],BRASS[4],BRASS[3])
    elif i==2: checks(d,4,163,5,3,(p[1],CHALK[5]))
    elif i in (3,7):
        for x in [7,18]:
            l.shrub(d,x,172,8,court.ROSE[1:] if i==3 else court.JADE[1:])
            for j in range(4):
                blossom(d,x+l.R(-5,5),l.R(164,172),PEACH[5])
    elif i==4:
        prism(d,8,154,11,20,p)
        for y in [151,171]: prism(d,5,y,17,5,BRASS)
    elif i==5:
        prism(d,9,163,8,11,MOON)
        court.lamp(d,13,156,6)
    else:
        for x in [5,12,19]: gem(d,x,l.R(161,168),4,l.R(5,9),BRASS)

def relic(d,i,side):
    # A falling crest must fit in a radius of 13, including the flight phases.
    x,y=16,16
    if i==0:
        if side:
            sky.balloon(d,x,14,8,(INK,RUBY[1],RUBY[3],RUBY[4]))
            prism(d,13,22,7,5,WOOD)
        else:
            cap_tile=l.Sheet(32,32)
            disc(cap_tile,x,18,10,INK,ICE[2],ICE[3],ICE[4])
            d.im.paste(cap_tile.im.crop((0,0,32,18)),(0,0))
            d.box(6,18,21,3,INK)
            d.box(7,18,19,2,GOLD)
            d.box(15,6,2,9,INK)
            disc(d,16,6,2,INK,BRASS[3],WHITE)
    elif i==1:
        if side:
            for q in range(-2,3):
                u=x+q*4
                v=9+abs(q)*2
                d.line(INK,x+q*2,23,u,v)
                for z in range(3):
                    court.diamond(d,u-z*q//2,v+z*3,3,INK)
                    court.diamond(d,u-z*q//2,v+z*3,2,SUN)
            prism(d,10,19,13,6,RUBY)
        else:
            for j in range(4):
                u,v=round(cos(tau*j/4)),round(sin(tau*j/4))
                for k,c in enumerate([INK,CHALK[5],BRASS[3],INK]):
                    off=k-1
                    d.line(c,16+u-off*v,16+v+off*u,16+10*u-off*v,16+10*v+off*u)
            disc(d,16,16,3,INK,BRASS[3],CREAM)
    elif i==2:
        if side:
            court.stamp(d,7,7,court.HORSE,court.NIGHT,True)
        else:
            prism(d,11,11,11,13,SNOW)
            for q in (-6,0,6): prism(d,14+q,8,5,7,SNOW)
            prism(d,8,21,17,4,ICE)
    elif i==3:
        p=RUBY if side else JADE
        prism(d,11,14,11,9,CHALK)
        d.poly(INK,4,11,8,14,16,8,24,14,28,11,27,18,22,19,10,19,5,18)
        d.poly(p[2],5,13,8,16,16,10,24,16,27,13,26,17,6,17)
        d.line(p[4],8,16,16,11,24,16)
        star(d,16,9,3,CREAM)
    elif i==4:
        if side: scissors(d,16,16,6)
        else:
            prism(d,11,9,11,15,ICE)
            for u in range(11,22,3): d.line(ICE[4],12,u,20,u+1)
            for v in [7,21]: prism(d,8,v,17,5,BRASS)
    elif i==5:
        if side:
            court.lamp(d,16,17,7)
            court.diamond(d,16,17,4,BRASS[1])
            court.diamond(d,16,17,3,WHITE)
        else:
            disc(d,16,19,7,INK,SUN,CREAM,BRASS[3])
            prism(d,7,19,19,5,BRASS)
            disc(d,16,24,3,INK,GOLD,CREAM)
            disc(d,16,10,4,INK,SUN,BRASS[3],INK)
    elif i==6:
        if side:
            d.poly(INK,6,15,11,17,14,5,19,12,23,10,25,18,21,25,14,26,8,22)
            d.poly(FLAME,8,17,12,19,15,9,20,15,22,13,23,18,19,24,13,25)
            court.diamond(d,16,20,5,SUN)
            court.diamond(d,16,21,3,CREAM)
        else: solar(d,16,16,6)
    elif i==7:
        if not side:
            star(d,16,16,12,BRASS[3])
            gem(d,16,16,7,10,ICE)
        else:
            d.poly(INK,6,12,12,15,16,6,20,15,26,12,23,22,9,22)
            d.poly(SUN,8,14,12,17,16,9,20,17,24,14,22,21,10,21)
            prism(d,8,21,17,4,BRASS)
            gem(d,16,16,3,4,PEACH)
