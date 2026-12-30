"""The floating court. Eight pocket landscapes, the crown ferry and forecast."""
from argparse import ArgumentParser
from math import sin,cos,tau,pi
from PIL import Image
import landscape as l
import court as world
import skyline as air
from heraldry import ROUTE
from landscape import Sheet, mix
from keeps import INK, WOOD, BRASS, RUBY, ICE, SNOW, prism, peak, gem, star, eave
from court import diamond, stamp, IVORY, GOLD, MILK, CARMINE, WHEAT, BROWN
from stations import disc,blossom,PEACH
from cloud_keeps import scissors

SHINE='fffdf0'
HAZE='c3c9ec'
SKY='6ed1ff'
SEA='188bde'
SHADE='375cac'
YOLK='ffdb56'
AZURE='1758ac'
FEATHERS=['fff4d9','ffda9d','cb7984']
DAWN=['eee8ff','ffefd9','e8bdca','b984a1']
GEM=['4e2d5b','894460','cb6a38','fead32','ffdd56','fff5ae']


def plinth(d,i):
    shade=world.ROCK
    for x,y,r in [(17,42,9),(34,40,10),(27,43,12)]:
        d.poly(INK,x-r,y-6,x+r,y-5,x+r-2,y+5,x-2,y+r,x-r+1,y+5)
        d.poly(shade[1],x-r+1,y-6,x+r-1,y-5,x+r-3,y+4,x-2,y+r-2,x-r+2,y+4)
        d.poly(shade[0],x,y-6,x+r-1,y-5,x+r-3,y+4,x-2,y+r-2)
        d.line(shade[2],x-r+2,y+1,x-r+3,y+4,x-r+6,y+6)
    for j in (0,1,2):
        for u,v,r in [(8,38,5),(45,38,6),(13,42,6),(38,42,6),(27,41,14)]:
            d.egg(u,v-j-1,r+1,max(3,r//2),(INK,HAZE,SHINE)[j])
    rim=[ICE,GEM,SNOW,['292045','315044','558a3b','8bcd47','ebf270','fffde5'],RUBY,ICE,GEM,SNOW][i]
    d.egg(27,36,24,5,INK)
    d.egg(27,36,23,4,rim[2])
    d.egg(27,35,22,3,rim[4])
    d.box(10,37,35,1,rim[5])


def port(d):
    for x in (8,18,30,44): prism(d,x-2,30,5,12,WOOD)
    prism(d,5,32,43,6,WOOD)
    prism(d,34,21,10,13,SNOW)
    peak(d,39,21,7,7,ICE)
    d.box(38,25,2,5,INK)
    d.box(38,9,2,7,INK)
    d.poly(CARMINE,40,9,48,11,40,13)
    for x in (12,25): d.line(INK,19,14,x,31)
    air.balloon(d,19,15,11,(INK,RUBY[1],RUBY[3],RUBY[4]))
    prism(d,15,27,9,6,BRASS)
    d.box(6,24,1,9,INK)
    d.box(4,24,6,1,INK)
    world.lamp(d,8,27,2)


def harvest(d):
    for s in (-1,1):
        u=27+s*14
        for q in (-1,1):
            x=u+3*q
            d.line(INK,x,36,x+q*4,20)
            for j in range(4):
                a=x+j*q
                y=33-4*j
                diamond(d,a,y,3,INK)
                diamond(d,a,y,2,GOLD)
                d.line(YOLK,a-1,y-1,a,y-2)
        d.egg(u,34,7,4,BRASS[1])
        d.egg(u,33,6,3,GOLD)
        d.box(u-4,31,7,2,YOLK)
    d.poly(INK,17,36,21,16,33,16,37,36)
    d.poly(MILK,19,35,22,16,32,16,35,35)
    d.box(26,23,3,4,BROWN)
    d.box(24,29,6,6,INK)
    peak(d,27,22,8,13,RUBY)
    for s in (-1,1):
        for v in (-1,1):
            d.poly(INK,27,16,27+s*12,16+v*13,27+s*16,16+v*10,27+s*4,16+v)
            d.poly(MILK,27+s*3,16+v*2,27+s*12,16+v*11,27+s*14,16+v*10,27+s*5,16+v*2)
            for j in (6,9,12):
                d.line(RUBY[2],27+s*j,16+v*(j-1),27+s*(j+1),16+v*(j-3))
    disc(d,27,16,4,INK,BRASS[2],YOLK,SHINE)


def queen(d):
    world.checker(d,27,32,4,7,3,(INK,IVORY),3)
    for s in (-1,1):
        x=27+s*15
        stamp(d,x-9,16,world.HORSE,world.NIGHT,s==1)
        prism(d,x-7,33,15,4,SNOW)
    d.poly(INK,18,33,24,16,30,16,36,33)
    d.poly('efbcb2',20,32,25,16,29,16,34,32)
    d.poly(MILK,20,31,25,16,27,16,29,31)
    prism(d,18,30,19,5,GEM)
    d.poly(INK,16,8,23,12,27,4,31,12,38,8,34,19,20,19)
    d.poly(GOLD,18,10,24,14,27,6,31,14,36,10,33,18,21,18)
    for x,y in [(17,9),(27,5),(37,9)]: disc(d,x,y,2,INK,YOLK,SHINE)
    diamond(d,27,15,3,BROWN)
    diamond(d,27,15,2,IVORY)


def blossom_hall(d):
    for x,s in [(45,1),(9,-1)]:
        for z in (-1,0,1):
            d.line(INK,x+z-3*s,33,x+z,26,x+z+2*s,20)
        for j,k in [(-3,1),(3,2),(0,-3)]:
            for n,c in enumerate([INK,'d94760','ff94aa','ffddd2']):
                d.egg(x+j,20+k-n,5-n//2,5-n,c)
        for j in (-4,1,3): blossom(d,x+j,17+j//2,PEACH[5])
        l.shrub(d,x,33,4,world.JADE[1:])
    for j in (1,0):
        u=16+2*j
        y=22-11*j
        prism(d,u,y,23-4*j,13,SNOW if j==0 else GEM)
        d.box(u+2,y+2,19-4*j,10,MILK)
        d.box(24,y+4,7,8,INK)
        for s in [-1,1]:
            a=27+s*(15-j*4)
            d.poly(INK,27,y-7,a-s*3,y-2,a,y-5,a+2*s,y-4,a+s,y,a-3*s,y+3,27,y+3)
            d.poly(RUBY[3],27,y-6,a-s*3,y-1,a+s,y-3,a,y,a-3*s,y+2,27,y+2)
            d.line(GOLD,27,y+1,a-4*s,y+1,a,y-1,a,y-3)
            d.line(RUBY[4],27,y-4,27+s*5,y-1)
            d.box(u+2+int(s>0)*(17-4*j),y+3,2,8,RUBY[2])
    disc(d,27,6,2,INK,GOLD,IVORY)
    for j in (0,1,2):
        d.box(22-j,32+2*j,11+2*j,2,RUBY[2])
        d.box(22-j,32+2*j,11+2*j,1,RUBY[4])


def theater(d):
    for s in (-1,1):
        u=27+17*s
        prism(d,u-3,17,7,20,GEM)
        prism(d,u-5,31,11,6,GEM)
        d.poly(INK,u-6,14,u,11,27,17,u+6,22,u-5,26)
        d.poly(RUBY[3],u-5,15,u,13,27,18,u+5,21,u-5,24)
        d.line(RUBY[5],u-4,15,u+1,16,27,18)
        star(d,u,12,3,YOLK)
    prism(d,17,21,21,15,RUBY)
    for y in (25,28,31): d.box(19,y,17,1,RUBY[4])
    for y in (19,33): prism(d,15,y,25,5,GEM)
    scissors(d,27,15,8)


def belfry(d):
    d.poly(INK,17,33,19,28,20,19,25,16,30,16,34,19,35,28,38,33)
    d.poly(BRASS[2],18,32,20,28,21,20,25,17,30,17,33,20,34,28,36,32)
    d.poly(GOLD,19,32,21,28,22,20,25,17,28,18,30,28,34,32)
    d.box(23,21,2,6,IVORY)
    diamond(d,28,25,3,BRASS[2])
    diamond(d,28,25,1,YOLK)
    disc(d,27,35,3,INK,YOLK,BRASS[3])
    prism(d,15,30,25,5,GEM)
    stamp(d,5,1,"""
.............####...
............#caaad#.
...........#caadba##
...........#abbba#ww
......#######abbb###
....##wccccaabbbb#..
..##cccaaababbbba#..
.#caabaababbbbaa#...
#aaaaaabbaaabb##....
######aabb####......
..#aaabbb#..........
.#abbbaa#...........
.#######............
""",{'#':'140e2f','a':'514075','b':'271f42','c':'ba99c9','d':YOLK,'w':'ffdeb0'},False,2)


def altar(d):
    disc(d,27,20,15,INK,CARMINE,'ff733f','ab1a31')
    prism(d,12,30,31,7,RUBY)
    prism(d,16,27,23,6,GEM)
    for s in (-1,1):
        u=27+19*s
        prism(d,u-3,28,7,9,WOOD)
        prism(d,u-4,25,9,5,BRASS)
        d.poly(INK,u-5,25,u-5,19,u-2,21,u+1,14,u+5,21,u+4,25)
        d.poly('ff5d24',u-4,24,u-4,21,u-1,22,u+1,16,u+4,21,u+3,24)
        diamond(d,u,22,3,YOLK)
    stamp(d,4,6,"""
...........##..........
.........##wy##........
.......##yywy#y#.......
#.......##wygy##......#
#w##......#yy#.....##w#
#wyw##....#wy#...##wyw#
.#ywyw##..#wy#.##ywyw#.
#yggyyyy##wygy#yyygggy#
.#yyggyyyywwgyyygggyy#.
..#yyyyyyyyygggyyyyy#..
...#####gyyyg#######...
.......#yy#g#..........
......#yy##y#..........
......###.##...........
""",{'#':'552043','y':YOLK,'w':IVORY,'g':GOLD},False,2)


def palace(d):
    prism(d,7,24,41,11,SNOW)
    for s in (-1,1):
        u=27+s*16
        prism(d,u-4,19,9,18,SNOW)
        l.shrub(d,u,18,5,world.JADE[1:])
        prism(d,u-6,19,13,5,GEM)
        d.box(u-2,24,5,15,SEA)
        d.box(u-2,24,3,15,SKY)
        d.box(u-2,24,1,15,SHINE)
        d.egg(u,37,5,2,SHINE)
    d.box(24,28,7,7,INK)
    d.egg(27,28,3,4,INK)
    diamond(d,27,28,2,SKY)
    d.poly(INK,13,8,21,14,27,5,33,14,41,8,36,23,18,23)
    d.poly(GOLD,15,10,21,16,27,6,33,16,39,10,35,22,19,22)
    gem(d,27,14,7,7,ICE)
    prism(d,16,19,23,5,GEM)
    for x,y in [(14,9),(27,5),(40,9)]: disc(d,x,y,2,INK,YOLK,SHINE)
    star(d,25,12,3,IVORY)


def isle(i):
    d=Sheet(54,56)
    plinth(d,i)
    l.rng.seed(471+i)
    (port,harvest,queen,blossom_hall,theater,belfry,altar,palace)[i](d)
    return d

def wing(d,x,y,n,right=-1,size=1.):
    tilt=[-6,-10,-9,-5,1,5,5,2][n]
    # Rotate the remiges as a fan, with a two-phase lag in the trailing feathers.
    for j in [2,1,0]:
        dy=tilt*.12+j*.16
        a=(12-j*2)*size
        b=(3+3*j)*size
        for z,col in [(1,INK),(0,FEATHERS[j])]:
            corners=[]
            for u,v in [(-1,1),(a+z,-2-z),(a-1+z,2),(a*.6,4+z),(1,5+z)]:
                corners.extend([round(x+right*u),round(y+v+dy*u*.65+b-5)])
            d.poly(col,*corners)
        d.line(SHINE,round(x+right*2),round(y+1+b-5+dy*1.3),round(x+right*(a-1)),round(y+b-6+(a-1)*dy*.65))


def ship(n):
    d=Sheet(56,40)
    # Propeller and its little drive shaft.
    prism(d,7,30,14,4,GEM)
    a=tau*n/8
    for j in range(4):
        th=j*tau/4+a*.25
        x,y=round(7+4*cos(th)),round(32+4*sin(th))
        disc(d,x,y,2,INK,GOLD,IVORY)
    disc(d,7,32,2,INK,BRASS[3],YOLK)
    for s in [-1,1]:
        wing(d,31+s*8,21,n,s,1.14)
        u=31+s*5
        d.line(INK,u,12,u+s*3,29)
        d.line(GOLD,u-1,13,u+s*3-1,29)
    d.box(38,3,2,17,INK)
    d.box(38,4,1,14,YOLK)
    disc(d,39,3,2,INK,GOLD,IVORY)
    q=(n//2)%2
    d.poly(INK,39,4,52,4+q,50,7,52,10+q,39,11)
    d.poly(AZURE,40,5,50,5+q,49,7,50,9+q,40,10)
    for u in [42,47]: diamond(d,u,7+q,1,YOLK)
    d.poly(INK,21,4,27,8,31,1,35,8,41,4,38,16,24,16)
    d.poly(GOLD,23,6,28,10,31,3,34,10,39,6,37,15,25,15)
    diamond(d,31,10,5,AZURE)
    diamond(d,31,10,3,SEA)
    star(d,31,9,3,IVORY)
    for x,y in [(22,6),(31,2),(40,6)]: disc(d,x,y,2,INK,GOLD,MILK)
    prism(d,23,13,17,5,GEM)
    stamp(d,26,18,"""
....######.
..##bbbbbc#
.#bcbbbbbb#
.#bb#######
#bcbyy#yy#y
#bbyyy#yy#y
.##yyyyyyy#
...##aaa##.
..#bb###yb#
.#bcbbbybb#
#bcbbbbybbb
""",{'#':INK,'a':'be5841','b':AZURE,'c':SKY,'y':'ffca7c'})
    q=[0,1,2,1,0,1,2,1][n]
    d.line(INK,36,28,40+q,21+q)
    disc(d,40+q,21+q,2,INK,'ffba67',MILK)
    d.poly(INK,17,28,44,28,41,34,36,38,24,38,19,34)
    d.poly(BRASS[2],18,29,42,29,40,33,36,37,24,37,20,33)
    d.box(21,31,19,3,GOLD)
    for x in [22,36]: d.box(x,31,3,3,INK)
    prism(d,16,27,30,5,GEM)
    d.poly(INK,26,30,36,30,36,35,31,39,26,35)
    d.poly(AZURE,27,31,35,31,35,34,31,38,27,34)
    star(d,31,34,3,SHINE)
    return d


def vane(n):
    d=Sheet(24,22)
    wing(d,13,11,[0,1,2,3,6,7][n])
    disc(d,17,14,6,INK,GOLD,YOLK,AZURE,SEA)
    star(d,17,14,3,SHINE)
    d.dot(15,11,SKY)
    return d


def banner(d):
    for y in range(21):
        off=max(0,7-min(y,20-y))
        d.box(1+off,296+y,117-2*off,1,INK)
        if 0<y<20: d.box(2+off,296+y,115-2*off,1,GOLD if y<12 else GEM[2])
        if 1<y<19: d.box(3+off,296+y,113-2*off,1,ICE[1] if y>3 else ICE[2])
    for j in (0,1):
        u=109+4*j
        for y in (-1,0,1):
            d.line(YOLK,u,303+y,u+3,306+y,u,309+y)


def gust(n):
    d=Sheet(64,24)
    # Curl into a spiral and shear into two wisps.
    t=tau*n/12
    last=None
    for j in range(84):
        if j<28:
            x=j
            y=15-round((j/14)*cos(j*.19+t))
        else:
            a=(j-28)/55*tau*1.4
            r=(84-j)*.16
            x=39+round(r*sin(a-.98))
            y=10+round(r*cos(a-.98))
        if last:
            d.line(IVORY,*last,x,y)
            if 9<j<44: d.dot(x,y+1,SHINE)
            if j in range(19,35) or j in range(49,71): d.dot(x,y+4,SKY)
        last=x,y
    for i in range(8,24):
        d.dot(i,8+round(2*sin(i*.17+t)),SKY)
    for i in range(50,57):
        d.dot(i,12+round(4*sin(i*.17+t)),IVORY)
    return d


def swift(k):
    d=Sheet(22,18)
    top=[8,5,1,4,9,11,14,12][k]
    for x,extra in [(9,2),(11,0)]:
        d.poly(AZURE,x,12,2+x//3,top+extra,8+x//3,top+extra,15,11)
        d.poly(SKY,x,11,4+x//3,top+extra+1,7+x//3,top+extra+1,13,11)
    stamp(d,2,6,"""
............###...
...........#csw#..
.##.......#sc#scgg
.#wc#...##sscww#..
..#ccsssccwwws#...
...#cccccwwws#....
.##s##sssss##.....
###...#####.......
""",{'#':AZURE,'w':SHINE,'c':SKY,'s':'53b8fb','g':GOLD})
    d.line(IVORY,10,11,6+int(k>=4),top+1,9+int(k>=4),top+1,12,8)
    return d


def draw():
    l.rng.seed(403)
    d=Sheet(480,400)
    bg=Sheet(480,188)
    for y in range(0,188,5):
        bg.box(0,y,480,5,mix('274ec9','86f6fe',y/160 if y<160 else 1))
    for x,y,r in [(34,43,7),(128,78,14),(255,40,9),(343,65,11),(443,45,8)]:
        for n in range(-2,3):
            h=r-abs(n)*3
            bg.egg(x+n*8,y-h//2,h+3,h//2,'b5e6fc')
            bg.box(x+n*8-h,y-1,h*2,3,'b5e6fc')
        bg.box(x-r-18,y+3,2*r+32,1,'9adffa')
    world.bank(bg,161,17,('fffbdb','f3def6','cfbcee'),edge=191)
    world.bank(bg,184,15,('fffff2','cddeef','a1c9f7'),edge=191)
    for j in range(7):
        x,y=ROUTE[j]
        u,v=ROUTE[j+1]
        for t in range(3,12):
            f=t/14
            xx=x+round((u-x)*f)
            yy=y+round((v-y)*f-7-7*sin(pi*f))
            diamond(bg,xx,yy,2,'823b51')
            diamond(bg,xx,yy,1,YOLK)
            bg.dot(xx,yy-1,IVORY)
    d.paste(bg,0,0)
    for i in range(8):
        d.paste(isle(i),i*54,192)
        d.paste(ship(i),i*56,250)
    for n in range(6): d.paste(vane(n),n*24,320)
    for n in range(12): d.paste(gust(n),64*(n%7),348+26*(n//7))
    for k in range(8): d.paste(swift(k),148+24*k,318)
    banner(d)
    return d


def proof(d,name):
    panel=Sheet(480,400)
    panel.box(0,0,480,400,'2c2543')
    panel.paste(d)
    for i,(x,y) in enumerate(ROUTE): panel.paste(isle(i),x-27,y-46)
    panel.paste(ship(1),210,131)
    panel.im.resize((960,800),Image.Resampling.NEAREST).save(name)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--check',action='store_true')
    p.add_argument('--proof')
    options=p.parse_args()
    d=draw()
    if options.check:
        with Image.open(l.OUT/'airmap.png') as saved:
            assert d.im.size==saved.size and d.im.tobytes()==saved.tobytes()
        for f,count in [(isle,8),(ship,8),(vane,6),(gust,12),(swift,8)]:
            assert len({f(i).im.tobytes() for i in range(count)})==count,f.__name__
    else: d.save('airmap')
    if options.proof: proof(d,options.proof)
    print('Eight islands, eight flight poses, six wing badges, eight swift poses and twelve wind curls.')
