"""Railway gatehouses, front-facing at native game resolution."""
from math import sin,cos,tau
import landscape as l
import railway as rail
from keeps import INK,BRASS,WOOD,ICE,RUBY,JADE,IRON,SNOW,CREAM,SUN,ROSE,prism,arch_light,peak,star,gem,eave,snowcap
from island_roofs import cap,CHALK,MOON,LEAF,AQUA,INDIGO,SAND

PEACH='351b3d 782452 b3315b f45974 ff9995 fff0c6'.split()
STONE=[CHALK,LEAF,MOON,WOOD,SNOW,IRON,CHALK,INDIGO]
WHITE='fffada'


def blossom(d,x,y,col):
    d.box(x,y,1,4,LEAF[1])
    d.box(x-2,y-1,5,2,col)
    d.box(x-1,y-2,3,4,col)
    d.dot(x,y,SUN)


def disc(d,x,y,r,*ramp):
    for j,c in enumerate(ramp):
        d.egg(x,y,r-j,r-j,c)


def cloud_clock(d,p):
    prism(d,9,90,60,33,p)
    for x in (17,59):
        prism(d,x-10,92,21,32,CHALK)
        for j in [-4,4]: arch_light(d,x+j,109,2,6)
        peak(d,x,100,13,20,JADE)
    peak(d,38,94,22,21,RUBY)
    prism(d,25,74,27,46,p)
    prism(d,19,72,39,6,BRASS)
    for x in (23,37,51):
        disc(d,x,69,4,INK,BRASS[2],BRASS[3],SUN)
    prism(d,15,53,27,15,LEAF)
    prism(d,37,46,21,22,LEAF)
    prism(d,34,44,27,5,JADE)
    d.box(42,51,11,9,INK)
    d.box(43,52,9,7,SUN)
    d.box(44,52,7,3,CREAM)
    prism(d,20,42,7,14,IRON)
    prism(d,18,40,11,5,BRASS)
    prism(d,10,65,51,5,IRON)
    disc(d,15,59,5,INK,BRASS[2],SUN,CREAM)
    for x in (28,37,46):
        d.box(x,55,2,10,BRASS[4])
    disc(d,38,93,14,INK,SAND[2],SUN,INK,WHITE)
    for i in range(12):
        d.box(38+round(9*sin(i*tau/12)),93+round(9*cos(i*tau/12)),1,2,INK)
    d.box(25,109,27,3,BRASS[2])
    d.box(26,109,25,1,SUN)
    for x in (3,69):
        l.shrub(d,x,121,8,rail.LEAF[:3])
        for k in range(4): blossom(d,x+l.R(-3,3),116+l.R(-5,3),WHITE)


def frog(d,p):
    prism(d,12,95,54,28,LEAF)
    for x in [13,64]:
        prism(d,x-6,98,13,26,WOOD)
        rail.lotus(d,x,104,7)
    for y in (89,97):
        rail.pad(d,39,y,34)
    for x in [24,52]:
        disc(d,x,62,10,INK,LEAF[3],LEAF[4],SUN,CREAM)
    d.egg(38,78,25,18,INK)
    d.egg(38,78,23,16,LEAF[3])
    d.egg(35,74,19,12,LEAF[4])
    d.egg(38,86,16,9,CREAM)
    for x in [24,52]:
        disc(d,x,62,7,LEAF[3],LEAF[4],'ffdb42',INK)
        d.box(x-2,59,3,2,WHITE)
        d.box(x-4,75,8,3,PEACH[4])
        d.box(x-3,75,2,1,PEACH[5])
    for x in (35,40): d.box(x,70,2,2,INK)
    d.line(INK,30,76,34,78,42,78,46,76)
    rail.lotus(d,38,60,12)
    for x in (23,53): rail.pad(d,x,96,18)


def glass(d,p):
    prism(d,11,91,56,29,p)
    cap(d,38,91,27,AQUA)
    for x in (13,63):
        prism(d,x-6,94,13,30,BRASS)
        gem(d,x,85,6,11,PEACH)
        for y in (100,112): d.box(x-3,y,7,2,CREAM)
    prism(d,6,90,65,5,BRASS)
    gem(d,38,64,8,14,PEACH)
    for x in (15,61):
        l.shrub(d,x,114,10,rail.LEAF[:3])
        for k in range(8): blossom(d,x+l.R(-7,7),l.R(106,116),rail.PINK[k%3+1])
    disc(d,38,94,19,INK,BRASS[2],SUN,INK,AQUA[3])
    rail.butterfly(d,38,95,14,(INK,PEACH[3],'ffd632',WHITE))


def raccoon(d,p):
    prism(d,9,95,59,27,WOOD)
    for x in (14,62):
        arch_light(d,x,107,4,9)
        d.box(x-1,101,2,16,WOOD[1])
    eave(d,38,104,35,16,IRON)
    d.egg(58,74,16,24,INK)
    d.egg(58,74,14,22,WOOD[2])
    for k in range(-11,13):
        h=round(5-.08*k*k)
        for j in range(3):
            d.box(58+k,56+14*j+h,1,7,CHALK[4])
    for x in [22,48]:
        disc(d,x,63,8,INK,WOOD[3],WOOD[2],WOOD[1])
    d.egg(35,86,26,17,INK)
    d.egg(35,85,24,16,WOOD[2])
    d.egg(35,76,24,17,INK)
    d.egg(35,76,22,15,CHALK[4])
    for x in (24,46):
        d.egg(x,76,9,7,WOOD[1])
        d.line(WHITE,x-4,77,x-1,74,x+1,74,x+4,77)
        d.line(WHITE,x-4,78,x-1,75,x+1,75,x+4,78)
        d.egg(x,90,6,4,WOOD[3])
    d.egg(35,78,3,2,INK)
    d.line(INK,31,82,33,83,35,81,37,83,39,82)
    d.poly(INK,6,68,17,57,31,53,45,54,63,66,58,67,17,69)
    d.poly(SUN,9,66,18,58,31,55,46,56,60,65,14,67)
    for x in range(14,57,5): d.line(BRASS[2],32+(x-32)//2,56,x,66)
    d.box(13,65,45,2,CREAM)
    d.poly(INK,25,87,45,87,41,98,29,98)
    d.poly(JADE[4],27,88,43,88,40,96,30,96)
    d.box(29,89,13,3,LEAF[2])
    d.box(29,92,3,2,WHITE)


def mail(d,p):
    for x in (13,63):
        prism(d,x-9,87,18,36,SNOW)
        prism(d,x-5,75,10,18,RUBY)
        snowcap(d,x-8,76,17)
        arch_light(d,x,101,3,11)
    prism(d,16,75,46,45,SNOW)
    peak(d,38,88,31,40,RUBY)
    for j in range(-30,31):
        h=47+round(abs(j)*1.25)
        d.box(j+38,h-2,1,5+l.R(0,3),'b7d2fd')
        d.box(j+38,h-3,1,5,WHITE)
    prism(d,19,79,39,33,RUBY)
    rail.envelope(d,38,94,14,INK)
    for sign in (-1,1):
        x=38+sign*14
        for j in range(3):
            a=sign*(11-2*j)
            d.poly(INK,x,90+j*5,x+a,86+j*6,x+sign*5,93+j*5,x,95+j*4)
            d.line(WHITE,x,91+j*5,x+a,87+j*6)
    snowcap(d,15,79,47)


def cat(d,p):
    prism(d,9,85,59,37,IRON)
    for x,h in [(13,45),(34,53),(62,48)]:
        prism(d,x-5,h,11,49,WOOD)
        for j in [0,11,27]: prism(d,x-7,h+j,15,6,BRASS)
    d.poly(INK,9,49,26,64,49,64,68,48,66,86,63,99,53,109,24,109,11,96)
    d.poly('493658',12,55,25,67,50,67,65,54,63,87,56,100,21,100,14,92)
    for x,direction in [(16,1),(60,-1)]:
        d.poly(ROSE,x,60,x+8*direction,69,x,73)
        d.poly(SUN,x,74,x+15*direction,78,x+12*direction,85,x+4*direction,84)
        d.box(x+8*direction-1,77,3,7,INK)
    d.egg(38,103,19,15,INK)
    d.egg(38,103,16,12,'ce3925')
    d.egg(38,103,13,9,'ff9725')
    d.egg(38,104,8,7,'fff942')
    for j in range(-2,3): d.box(37+6*j,93,3,20,INK)
    prism(d,13,111,51,7,BRASS)
    for x in (12,62):
        disc(d,x,110,8,INK,IRON[2],IRON[3])
        for j in (-3,1): d.box(x+j,112,2,5,INK)


def shell(d,p):
    prism(d,13,94,52,28,p)
    for x in (15,62):
        rail.coral(d,x,102,17,(INK,'f56b80','fb898c',WHITE))
        prism(d,x-5,95,11,25,PEACH)
    for j in (-22,-13,0,13,22):
        y=78+abs(j)//2
        d.egg(38+j,y,10,23,INK)
        d.egg(38+j,y,8,21,PEACH[3])
        d.egg(36+j,y-2,5,19,PEACH[4])
    disc(d,38,82,15,INK,PEACH[2],PEACH[5],'a69ddd','e4d7ff')
    d.egg(36,79,10,9,'fff4cc')
    d.egg(35,77,6,6,'ffffff')
    for s in (-1,1):
        d.poly(INK,38,101,38+31*s,85,38+23*s,106,38,111)
        d.poly(PEACH[3],38,102,38+29*s,88,38+21*s,105,38,109)
        for j in range(7,27,5): d.line(PEACH[5],38+s*j,102-j//2,38+s*(j-6),106-j//6)
    prism(d,9,108,59,6,BRASS)


def terminus(d,p):
    for x in (12,64):
        prism(d,x-8,88,17,34,INDIGO)
        peak(d,x,90,10,29,MOON)
        star(d,x,62,5,CREAM)
        arch_light(d,x,105,2,7)
    prism(d,20,64,37,56,INDIGO)
    prism(d,16,93,45,9,BRASS)
    for x in (27,38,49): arch_light(d,x,104,2,8)
    for r,col in [(36,INK),(33,BRASS[3]),(31,BRASS[4]),(27,BRASS[5]),(24,BRASS[3])]:
        path=[]
        for j in range(10):
            a=tau*j/10
            b=r if j%2==0 else r*.53
            path.extend((38+round(sin(a)*b),77-round(cos(a)*b)))
        d.poly(col,*path)
    disc(d,38,77,16,INK,BRASS[4],INK,MOON[1])
    star(d,38,77,11,SUN)
    star(d,38,77,8,CREAM)


ROOFS=[cloud_clock,frog,glass,raccoon,mail,cat,shell,terminus]


def deck(d,i):
    p=l.c
    prism(d,10,96,57,26,p)
    if i==0:
        for x in (9,67):
            peak(d,x,108,8,19,JADE)
        peak(d,38,105,30,30,ICE)
        prism(d,25,84,26,34,p)
        peak(d,38,84,16,15,ICE)
        for x in (29,38,47): arch_light(d,x,96,2,8)
        for x in (9,66): l.shrub(d,x,125,10,rail.LEAF[:3])
    elif i==1:
        for x in (15,60):
            rail.bamboo(d,x,119,3,83,rail.LEAF)
            rail.lotus(d,x,110,7)
        prism(d,19,81,39,6,WOOD)
        prism(d,35,82,5,12,WOOD)
        d.egg(37,98,12,13,INK)
        d.egg(37,98,10,11,BRASS[3])
        prism(d,24,102,26,5,BRASS)
        eave(d,38,83,29,12,JADE)
        eave(d,38,119,33,13,JADE)
    elif i==2:
        cap(d,38,96,23,JADE)
        for x in [12,64]:
            prism(d,x-6,102,13,22,SNOW)
            gem(d,x,93,6,12,AQUA)
        for x in [24,50]:
            l.shrub(d,x,112,6,rail.LEAF[:3])
            for y in range(108,116,3): blossom(d,x+2,y,WHITE)
        rail.butterfly(d,38,86,13,(INK,AQUA[3],CREAM,WHITE))
    elif i==3:
        for x in [17,59]:
            prism(d,x-4,80,9,51,RUBY)
            prism(d,x-5,115,11,7,IRON)
        eave(d,38,85,32,12,IRON)
        prism(d,8,94,61,5,RUBY)
        rail.sea.lantern(d,38,106,ROSE,2)
        for x in [9,66]:
            l.shrub(d,x,118,8,rail.FALL[1:])
    elif i==4:
        for x in (17,58):
            for j in range(3):
                d.line(INK,x+j,89,x+j,119)
        d.egg(38,86,34,17,INK)
        d.egg(38,86,32,15,WHITE)
        for j in [-2,-1,0,1,2]:
            x=38+j*12
            h=[9,13,15][2-abs(j)]
            d.egg(x,86,4,h,ICE[3])
            d.egg(x-1,84,2,h-3,ICE[4])
        prism(d,23,97,31,17,WOOD)
        for x in (30,38,46): disc(d,x,105,3,INK,SUN,CREAM)
        snowcap(d,7,118,59)
    elif i==5:
        for x in (15,60):
            prism(d,x-5,90,11,32,IRON)
            disc(d,x,98,10,INK,BRASS[4],BRASS[3],IRON[1],IRON[2])
        prism(d,31,89,15,32,IRON)
        for k in range(-3,4):
            d.line(INK if abs(k)==3 else WOOD[3],28+k,112,45+k,79)
        d.poly(INK,28,63,66,81,57,99,21,81)
        d.poly(BRASS[3],29,66,63,82,56,96,24,80)
        d.line(CREAM,29,67,60,82)
        for x,y in [(31,69),(57,81)]: d.line(SUN,x,y,x-6,y+14)
        prism(d,15,114,48,7,BRASS)
    elif i==6:
        prism(d,13,85,9,29,BRASS)
        prism(d,31,74,15,18,BRASS)
        prism(d,31,72,20,6,IRON)
        d.egg(38,98,34,16,INK)
        d.egg(38,98,32,14,BRASS[3])
        d.egg(34,94,26,9,BRASS[4])
        d.box(19,88,32,2,CREAM)
        for x in (19,38,57):
            disc(d,x,98,7,INK,BRASS[4],INK,AQUA[3])
            d.box(x-2,95,3,2,WHITE)
    elif i==7:
        cap(d,38,99,27,MOON)
        for x in [13,62]:
            peak(d,x,106,9,14,BRASS)
            star(d,x,87,4,CREAM)
        d.poly(INK,35,88,62,69,72,86,43,98)
        d.poly(BRASS[3],38,88,61,72,69,85,43,95)
        d.line(CREAM,40,88,60,74)
        d.line(SUN,62,72,69,85)
        disc(d,39,93,6,INK,BRASS[4],MOON[2])


def verge(d,i,side):
    if i==4:
        snowcap(d,3,171,19)
        snowcap(d,61,173,13)
    elif i==6:
        rail.coral(d,12,178,7,rail.PINK if side else rail.JADE)
    elif i==1:
        rail.pad(d,12,175,10)
        rail.lotus(d,12,174,5)
    elif i in (0,2,3):
        l.shrub(d,12,174,7,rail.LEAF[:3] if i!=3 else rail.FALL[:3])
        for x in [6,11,15]: blossom(d,x,170,WHITE if not i else rail.PINK[3])
        if i==2:
            for x,y in ((5,160),(14,169),(10,155),(7,169),(18,161)):
                l.shrub(d,x,y,5,rail.LEAF[:3])
                disc(d,x,y-2,4,PEACH[1],PEACH[3],PEACH[4],WHITE)
    elif i==5: prism(d,6,154,6,21,IRON)
    else: star(d,12,164,5,CREAM)
