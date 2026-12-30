"""Maritime ornaments for both ends of the route, in the same 80 px gate frame."""
from math import sin,cos,pi
import landscape as l
from landscape import R,shrub,rock
import coasts as coast
from keeps import INK,BRASS,WOOD,ICE,RUBY,JADE,IRON,SNOW,CREAM,SUN,ROSE,prism,arch_light,peak,star,gem,eave
SAND='4a2641 813b44 b65f3a dc8952 ffbe6a ffe998'.split()
CHALK='352649 614f6b ac7988 e5ad9b ffe4c2 fffbdc'.split()
INDIGO='221436 312758 523778 844698 b687cb f1c8eb'.split()
MOON='1d1938 373467 47528c 6a8ac4 a8d5f2 f9fefb'.split()
LEAF='1b2948 22504b 388749 69ad39 c6de40 ffe567'.split()
AQUA='181941 134975 2071ac 209fc9 45e3f7 deffed'.split()
SKY='241337 532549 8a4163 ca7372 ffba7d ffe796'.split()
STONE=[CHALK,CHALK,WOOD,SAND,INDIGO,WOOD,MOON,SKY]


def cap(d,x,y,r,p):
    d.egg(x,y,r,r,INK)
    d.egg(x,y,r-2,r-2,p[2])
    d.egg(x-3,y-2,r-5,r-4,p[3])
    d.egg(x-7,y-8,3,4,p[4])
    for delta in (-2,-1,0,1,2):
        u=x+delta*r//3
        d.line(p[1],x,y-r+1,u,y-r//2,x+delta*(r-2)//2,y)
    d.box(x-r,y,2*r+1,r+2,l.c[3])
    for u in [x-13,x,x+13]: arch_light(d,u,y+9,2,4)
    prism(d,x-r-3,y-2,2*r+7,6,BRASS)


def anchor(d,x,y):
    for r,c in ((1,INK),(0,CREAM)):
        d.box(x-1-r,y-5,3+2*r,13,c)
        d.box(x-4-r,y-3,9+2*r,2,c)
        for s in (-1,1):
            d.line(c,x,y+8+r,x+5*s,y+5+r,x+7*s,y+1+r)
            d.line(c,x,y+7+r,x+5*s,y+4+r,x+6*s,y+1+r)
    d.egg(x,y-6,3,3,INK); d.egg(x,y-6,2,2,SUN); d.dot(x,y-6,INK)


def facade(d,p,y=112,r=24):
    prism(d,38-r,y-19,2*r+1,32,p)
    for x in (26,38,50): arch_light(d,x,y-10,3,7)
    prism(d,34-r,y,2*r+9,6,p)


def blossom(d,x,y):
    d.egg(x,y,4,4,'8c2a54')
    for u,v in [(0,-3),(3,0),(2,3),(-2,3),(-3,0)]:
        d.egg(x+u,y+v,2,2,'ff8aab')
        d.box(x+u-1,y+v-1,2,2,'ffe8c9')
    d.egg(x,y,1,1,'fff255')


def lighthouse(d,p):
    d.poly(INK,8,127,19,79,56,79,68,127)
    for n in range(47):
        w=16+n//4
        q=RUBY if 8<n<21 or n>34 else p
        d.box(38-w,80+n,2*w+1,1,q[4])
        d.box(38-w+3,80+n,4,1,q[5])
        d.box(38+w-6,80+n,7,1,q[2])
        d.box(38+w-11,80+n,5,1,q[3])
    arch_light(d,38,91,3,7)
    prism(d,16,73,45,10,IRON)
    for x in range(17,61,5): d.box(x,71,2,7,INK)
    prism(d,24,53,29,22,WOOD)
    d.box(27,56,23,15,'ff912c')
    d.box(29,57,16,13,'ffea68')
    for x in (32,38,44): d.box(x,54,2,20,INK)
    d.box(16,69,45,2,INK)
    d.g.pieslice((21,43,55,67),180,360,fill=l.rgb(INK))
    d.g.pieslice((23,44,53,66),180,360,fill=l.rgb(RUBY[3]))
    d.box(28,49,14,2,RUBY[4])
    prism(d,19,53,39,5,RUBY)
    gem(d,38,41,3,6,BRASS)
    anchor(d,38,107)


def sakura(d,p):
    facade(d,p,116,27)
    prism(d,21,65,35,39,WOOD)
    for y in (79,104):
        for x in range(24,54,6):
            d.box(x,y-7,4,9,'ff9245')
            d.box(x,y-7,3,6,CREAM)
    eave(d,38,91,35,17,JADE)
    eave(d,38,66,24,17,JADE)
    gem(d,38,48,3,6,BRASS)
    for x in (8,66):
        shrub(d,x,109,7,LEAF[1:4])
        blossom(d,x,107)
    for x in (15,59): blossom(d,x,84)
    for x in (23,52): blossom(d,x,110)


def oak(d,p):
    prism(d,12,105,52,23,WOOD)
    d.poly(INK,4,125,18,99,21,66,53,60,49,96,68,122)
    d.poly(WOOD[3],8,124,21,101,23,67,49,62,46,95,61,120)
    for n in range(7):
        x=18+n*5
        d.line(WOOD[2],x,119,x+R(-1,5),100,x+4,75)
    arch_light(d,33,81,3,8)
    for x in [12,26,37,54,65]:
        shrub(d,x,71-(2 if x<35 else 6),10,LEAF[1:4])
    for x in (17,48):
        shrub(d,x,55,14,LEAF[1:4])
    for x,y,r in [(31,49,16),(48,55,12),(12,64,8),(60,62,9)]:
        shrub(d,x,y,r,LEAF[2:5])
    d.box(9,77,2,7,WOOD[1])
    for i,w in enumerate([5,7,8,7,5]):
        d.egg(10,83+i*3,w,3,WOOD[1])
        d.egg(10,83+i*3,w-1,2,BRASS[3])
        d.box(8-w//2,82+i*3,w,1,CREAM)
    d.box(9,92,3,3,INK)
    for r,c in ((15,INK),(13,WOOD[4]),(10,WOOD[1])): d.egg(57,102,r,r,c)
    for i in range(8):
        t=i*pi/4
        d.line(BRASS[3],57,102,57+round(11*cos(t)),102+round(11*sin(t)))
    d.egg(57,102,3,3,BRASS[2])
    d.box(53,113,8,11,AQUA[3]); d.box(55,113,3,11,AQUA[5])
    for x in (20,40): shrub(d,x,117,8,LEAF[1:4])


def sphinx(d,p):
    prism(d,10,96,56,34,SAND)
    d.poly(SAND[1],13,110,22,84,53,84,64,110)
    d.poly(SAND[4],17,109,24,86,49,85,59,109)
    for x in [12,46]:
        d.egg(x+9,110,11,9,INK)
        d.egg(x+9,110,10,8,SAND[3])
        d.egg(x+8,108,9,7,SAND[4])
        d.box(x+4,105,10,2,SAND[5])
        for u in (x+7,x+12): d.box(u,111,1,6,SAND[2])
    for x,s in [(21,-1),(55,1)]:
        d.poly(INK,x+8*s,79,x+6*s,40,x-14*s,62)
        d.poly(SAND[4],x+6*s,71,x+5*s,45,x-10*s,62)
        d.poly(SAND[2],x+3*s,66,x+4*s,51,x-7*s,65)
    for r,c in [(27,INK),(25,SAND[3]),(22,SAND[4])]:
        d.egg(38,73,r,r-6,c)
    d.egg(35,70,21,14,SAND[5])
    for s in (-1,1):
        a=38+s*11
        d.line(INK,a-4,70,a,68,a+4,70)
        d.line(INK,a-5,71,a,69,a+5,71)
        d.box(a-3,75,7,2,SAND[2])
        d.line(INK,38,78,38+s*4,80,38+s*7,78)
    d.poly('873943',35,74,41,74,38,77)
    d.box(38,77,1,2,INK)
    for j in range(9):
        d.line([INK,SUN,JADE[3],JADE[3],JADE[1],JADE[2],SUN,BRASS[2],INK][j],17,85+j,38,92+j,59,85+j)
    gem(d,38,100,6,10,BRASS)
    prism(d,10,118,55,6,BRASS)


def grotto(d,p):
    prism(d,15,78,46,50,INDIGO)
    glow=['251647','196db4','36d7e8','ccffdb']
    for x in (9,67):
        prism(d,x-5,102,11,28,INDIGO)
        coast.mushroom(d,x,108,10,19,glow)
    coast.mushroom(d,32,96,28,32,glow)
    for x in range(17,62,6):
        shrub(d,x,90,6,INDIGO[2:5])
        d.box(x,92,2,R(3,9),INDIGO[3])
    for x in (25,38,51): arch_light(d,x,104,3,8,AQUA[3])
    prism(d,11,116,54,6,INDIGO)


def quay(d,p):
    facade(d,p,119,20)
    prism(d,21,65,36,47,WOOD)
    for x in [25,36,47]:
        for y in [68,88]:
            d.box(x,y,5,13,INK)
            d.box(x+1,y+2,3,10,SUN)
            d.box(x+1,y+2,2,6,CREAM)
    eave(d,38,83,23,15,MOON)
    eave(d,38,61,19,16,MOON)
    for s in (-1,1):
        x=38+s*31
        for j in range(4): d.line(INK,x,74+j,x-19*s,90+j)
        d.line(SUN,x,75,x-19*s,91)
        d.box(x-1,73,3,19,INK)
        coast.lantern(d,x,93,ROSE,2)
        prism(d,x-4,111,10,20,WOOD)
    prism(d,9,106,58,6,WOOD)
    for x in range(12,69,8): prism(d,x,102,4,8,BRASS)


def ice_palace(d,p):
    for x,y,r,h in [(28,95,13,43),(57,106,11,43),(11,109,9,32),(67,114,8,25),(38,82,14,50)]:
        gem(d,x,y,r,h,AQUA)
        d.line('f4ffff',x-r,y-3,x,y-h+3,x+r-1,y)
        d.line('aaefff',x-r+1,y-3,x-2,y+7,x+r-2,y-7)
    facade(d,MOON,118,25)
    peak(d,38,99,23,28,AQUA)
    for x in (9,66): gem(d,x,125,8,22,ICE)
    star(d,38,90,5,CREAM)


def clocktower(d,p):
    facade(d,p,118,18)
    for x in [19,51]:
        prism(d,x,67,8,58,BRASS)
        peak(d,x+3,68,6,17,BRASS)
    for s in (-1,1):
        coast.wing(d,38+s*13,75,s,24,[INK,SKY[1],SKY[2],CHALK[3],CREAM])
    prism(d,26,57,25,61,SKY)
    prism(d,33,89,11,26,IRON)
    gem(d,38,48,5,14,BRASS)
    coast.clockface(d,38,74,17,[INK,SKY[1],SKY[2],SKY[3],SUN])
    d.box(38,92,1,12,BRASS[4])
    d.egg(38,104,4,4,BRASS[4])


ROOFS=[lighthouse,sakura,oak,sphinx,grotto,quay,ice_palace,clocktower]


def deck(d,i):
    p=l.c
    facade(d,p,112,25)
    if i==0:
        cap(d,38,94,21,ICE)
        for x in (8,68):
            prism(d,x-5,102,11,27,p)
            peak(d,x,102,8,16,JADE)
    elif i==1:
        prism(d,15,90,46,18,WOOD)
        for x in range(19,61,7): arch_light(d,x,95,2,7)
        eave(d,38,90,29,19,ICE)
        for x in [10,66]:
            d.box(x,90,1,15,INK)
            blossom(d,x,101)
    elif i==2:
        cap(d,38,94,20,JADE)
        for x in range(15,66,11):
            d.egg(x,95,6,5,INK)
            d.egg(x,94,5,4,CREAM)
        for x in (7,65):
            prism(d,x-5,103,11,21,WOOD)
            shrub(d,x,102,7,LEAF[1:4])
    elif i==3:
        for x in (15,61):
            d.box(x-3,87,7,22,WOOD[0])
            d.box(x-2,88,5,22,WOOD[3])
        for q in range(-27,28):
            height=18+R(-2,3)
            y=72+q*q//45
            d.box(38+q,y,1,height,INK)
            d.box(38+q,y+2,1,height-4,SAND[3+(q%3)])
            d.box(38+q,y+3,1,5,SAND[5])
        for x in (10,66):
            coast.palm(d,x,132,24,-1 if x==10 else 1)
    elif i==4:
        for x in (17,38,59):
            y=92 if x==38 else 100
            prism(d,x-9,y-6,19,28,MOON)
            peak(d,x,y-5,13,13,ICE)
            arch_light(d,x,y+2,2,6)
        for x in (6,69):
            gem(d,x,110,5,12,AQUA)
    elif i==5:
        for s in [-1,1]:
            d.poly(INK,38,68,38+s*26,87,38+s*32,78,38+s*30,96,38,101)
            d.poly(CHALK[5],38,71,38+s*24,89,38+s*30,84,38+s*27,94,38,98)
            d.poly(ICE[3],38,75,38+s*21,91,38,94)
            d.box(38+s*30,80,1,20,INK)
            coast.lantern(d,38+s*30,104,SUN)
        gem(d,38,100,7,10,BRASS)
    elif i==6:
        for s in [-1,1]:
            x=38+s*13
            d.box(x-3,83,7,29,WOOD[1])
            d.box(x-2,82,4,25,WOOD[3])
            d.poly(INK,x-8,78,x+7,78,x+13,104,x-14,104)
            d.poly(CREAM,x-6,80,x+6,80,x+10,101,x-11,101)
            d.box(x-1,80,3,21,CHALK[3])
            d.box(x-10,78,21,3,WOOD[2])
        peak(d,38,99,17,13,ICE)
        anchor(d,38,107)
    elif i==7:
        for r,c in ((30,INK),(28,SUN),(27,CREAM)):
            d.g.ellipse((38-r,89-r,38+r,89+r),outline=l.rgb(c))
        for s in (-1,1):
            gem(d,38+s*31,99,5,10,BRASS)
            prism(d,38+s*31-4,92,9,5,ICE)
        prism(d,24,81,29,34,p)
        for x in [29,38,47]:
            arch_light(d,x,90,2,8)
        peak(d,38,84,20,13,ICE)
    l.merlons(d,1,111,7,False)
    prism(d,7,119,63,5,p)
    d.box(37,60,3,15,INK)
    d.box(38,60,1,14,SUN)
    d.egg(38,60,3,3,INK)
    d.egg(38,60,1,1,SUN)
    prism(d,34,70,9,5,BRASS)


def verge(d,i,side):
    for x in (12,66):
        if i in [0,5]:
            prism(d,x-4,164,9,13,WOOD)
            for y in [167,173]: prism(d,x-5,y,11,3,IRON)
            if x==66:
                d.egg(x,161,6,6,INK)
                d.egg(x,161,5,5,CHALK[5])
                d.egg(x,161,3,3,WOOD[1])
                d.box(x-1,156,3,3,ROSE)
                d.box(x-1,164,3,3,ROSE)
        elif i==1:
            shrub(d,x,173,9,LEAF[1:4])
            blossom(d,x,168)
        elif i==2:
            shrub(d,x,171,11,LEAF[0:3])
            for j in [-4,1,6]:
                d.box(x+j,168+j%3,3,1,CREAM)
                d.dot(x+j+1,169+j%3,SUN)
        elif i==3:
            rock(d,x,178,10,SAND[1:5])
            rock(d,x-4,178,6,SAND[1:5])
        elif i==4:
            coast.mushroom(d,x-2,174,8,13,['251647','196db4','36d7e8','ccffdb'])
            coast.mushroom(d,x+6,176,5,9,['251647','196db4','36d7e8','ccffdb'])
        elif i==6:
            gem(d,x,165,6,16,AQUA)
            rock(d,x,179,11,ICE[2:])
        else:
            prism(d,x-6,154,13,25,SKY if side else CHALK)
            gem(d,x,153,4,9,BRASS)
