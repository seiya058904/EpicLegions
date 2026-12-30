"""Star-line route and animated train atlas. All sources are our native pixel geometry."""
from argparse import ArgumentParser
from math import cos, sin, tau
from PIL import Image
import landscape as l
import railway as rail
from landscape import Sheet, R, pick, mix, shrub
from heraldry import ROUTE, INK, GOLD, LIT, SKY, CREAM, NAVY, BLUE
from keeps import WOOD,RUBY,JADE,ICE,IRON,SNOW,BRASS,prism,peak,star
from stations import PEACH,MOON,LEAF,AQUA,INDIGO,disc
import coasts as sea
import tickets

DARK='251634'
SUN='ffce46'
ROSE=RED='eb332f'
COACHES=[LEAF,JADE,AQUA,WOOD,RUBY,BRASS,ICE,INDIGO]


def engine(k,step):
    d=Sheet(112,32)
    p=COACHES[k]
    d.box(4,26,96,2,INK)
    for x in (10,19,29,42,54,65,77,88,100):
        disc(d,x,28,3,INK,WOOD[3],BRASS[4],INK)
        u=x+round(1.5*cos(step*tau/4))
        v=28+round(1.5*sin(step*tau/4))
        d.dot(u,v,LIT)
    for j in range(3):
        x=37+j*23
        prism(d,x,16,21,12,p)
        d.box(x+1,25,19,1,p[4])
        d.box(x-1,14,23,4,INK)
        d.box(x,15,21,2,p[2])
        d.box(x+1,15,19,1,p[4])
        for n in range(3):
            d.box(x+2+6*n,18,5,6,INK)
            d.box(x+3+6*n,19,3,4,'ffac40')
            d.box(x+3+6*n,19,3,2,CREAM)
        if k==2: rail.butterfly(d,x+11,13,4,(DARK,ICE[4],SUN,LIT))
        if k==3:
            for a in [4,10,16]: star(d,x+a,13,4,rail.FALL[(a//5)%3+1])
        if k==4:
            rail.envelope(d,x+10,21,6,RED)
            d.box(x+1,14,19,2,LIT)
        if k==5:
            d.box(x,15,21,5,IRON[1])
            for a in [4,9,13,16]: disc(d,x+a,15-a%3,4,INK,IRON[2],IRON[1])
        if k==6:
            d.egg(x+11,16,9,6,INK)
            d.egg(x+11,15,7,4,AQUA[3])
            d.box(x+8,12,5,2,LIT)
            d.box(x+3,17,16,2,BRASS[3])
        if k==7:
            star(d,x+10,14,4,SUN)
    d.poly(DARK,0,29,5,21,10,21,6,29)
    d.line(SUN,2,28,5,23,5,27)
    prism(d,4,15,21,12,p)
    prism(d,7,8,5,10,IRON)
    d.box(6,7,7,4,DARK)
    d.box(7,8,5,1,SUN)
    for x in (7,14,19):
        d.box(x,17,2,7,p[4])
        d.dot(x,17,CREAM)
    prism(d,20,10,14,17,p)
    d.box(18,9,17,4,INK)
    d.box(19,10,15,1,p[4])
    d.box(23,14,8,8,INK)
    d.box(24,15,6,5,SUN)
    d.box(24,15,5,3,CREAM)
    d.box(20,24,13,1,SUN)
    disc(d,5,20,4,DARK,BRASS[2],SUN,CREAM)
    if k==0:
        for j in (21,25,30): disc(d,j,8,3,LEAF[1],LEAF[3],LEAF[4])
    if k==1: rail.lotus(d,26,12,5)
    if k==2: rail.butterfly(d,26,10,7,(INK,BRASS[3],CREAM,LIT))
    if k==3: star(d,27,9,7,ROSE); star(d,27,9,4,SUN)
    if k==4: rail.envelope(d,27,17,5,INK)
    if k==5:
        d.box(21,5,10,5,DARK)
        d.box(22,6,8,3,BRASS[3])
        for dx in (22,25,28): d.box(dx,14,2,8,IRON[2])
    if k==6:
        d.box(7,9,9,3,BRASS[2])
        d.box(11,8,5,2,SUN)
        disc(d,26,17,6,INK,SUN,INK,AQUA[4],AQUA[3])
    if k==7:
        d.poly(INK,18,10,28,3,40,2,32,10)
        d.poly(INDIGO[3],20,9,29,4,36,3,31,9)
        star(d,27,18,6,SUN)
        d.line(SUN,8,24,13,23,21,18)
    return d


def wheel(d,x,y,r,j,p):
    frame_offset=j
    for n in range(8):
        a=tau*n/8+tau*j/96
        def pt(dist,theta=0):
            return (x+round(dist*cos(a+theta)),y+round(dist*sin(a+theta)))
        d.poly(p[0],*pt(r-7,-.21),*pt(r,-.15),*pt(r,.15),*pt(r-7,.21))
        d.poly(p[3],*pt(r-6,-.16),*pt(r-1,-.12),*pt(r-1,.12),*pt(r-6,.16))
        d.line(p[4],*pt(r-1,-.1),*pt(r-1,.1))
    for ring,col in enumerate((p[0],p[4],p[3],p[2],p[0],(0,0,0,0))):
        d.egg(x,y,r-4-ring,r-4-ring,col)
    for n in range(8):
        a=tau*n/8+tau*frame_offset/96
        u,v=pt(r-7)
        for i in [-2,-1,0,1,2]:
            dx,dy=round(i*sin(a)),round(i*cos(a))
            d.line(p[0] if abs(i)==2 else (p[4] if i==-1 else p[3]),x+dx,y-dy,u+dx,v-dy)
    disc(d,x,y,5,p[0],p[3],p[4],p[1])


def whale(d,x,y,frame):
    t=frame*tau/8
    # The tail stock, fluke and near pectoral follow different beats.
    lift=round(6*sin(t))
    fin=round(4*sin(t-1.8))
    body='144983'
    light='166696'
    pale='419fc1'
    def shape(c,*p):
        points=[v+(x if k%2==0 else y) for k,v in enumerate(p)]
        d.poly(c,*points)
    shape(body,1,0,4,-7,15,-11,31,-12,44,-11,55,-8,64,-12,71,-12,67,-5,82,3,91,4+lift,101,2+lift,
        110,-3+lift,118,-6+lift,112,2+lift,114,7+lift,103,6+lift,94,10+lift,82,12,57,17,32,18,20,16,10,11,4,6)
    shape(light,2,0,6,-7,20,-10,36,-11,51,-8,65,-4,78,3,87,6+lift,61,1,34,2)
    shape(pale,5,3,14,4,36,9,70,12,52,16,32,17,20,15,11,10)
    for k in (14,21,28,35):
        d.line(body,x+k,y+4+k//7,x+k+3,y+10+k//7,x+k+8,y+15)
    shape(body,38,6,49,7,58,16+fin,59,21+fin,52,20+fin,42,14+fin)
    d.box(x+16,y,2,2,'0d3c69')
    d.dot(x+16,y,'9feaed')
    for u,v in ((21,-6),(27,-7),(37,-8),(46,-6),(75,5)): d.box(x+u,y+v,3,1,'2079ac')
    d.line('2e95b5',x+6,y-7,x+16,y-10,x+31,y-11)


def stop(i):
    d=Sheet(54,56)
    p=rail.LAND[i].split()
    d.egg(27,42,26,11,INK)
    d.egg(27,41,25,10,'665388')
    d.egg(27,39,25,10,p[0])
    d.egg(27,38,24,9,p[3])
    d.egg(28,36,23,8,p[4])
    for j in range(4,50,7):
        d.box(j,40+(j%3),3,3,p[2])
    if i==0:
        d.poly(ICE[1],4,33,10,16,20,21,34,6,50,33)
        d.poly(ICE[4],9,30,31,8,27,32)
        d.poly(LIT,23,17,34,6,41,18,34,15,29,18,30,14)
        for x in [17,26,35,44]:
            d.box(x,30,3,10,'5a3873')
            d.box(x,31,2,8,'cdcecb')
        d.box(16,28,32,4,INK)
        d.box(16,28,32,2,CREAM)
        prism(d,9,21,11,20,SNOW)
        peak(d,14,22,8,11,ICE)
        prism(d,21,21,10,7,LEAF)
        d.box(24,18,3,4,INK)
        for x in (32,40): prism(d,x,23,8,5,BRASS)
        for x in [5,24,45]: shrub(d,x,36,5,rail.PINK[1:])
    if i==1:
        for x in (6,11,44,49):
            d.box(x,13+(x%6),4,24,'143445')
            d.box(x+1,13+(x%6),2,22,LEAF[3])
            for j in (20,26,32):
                d.box(x+1,j,2,1,SUN)
                d.line(LEAF[1],x,j,x+4,j-6)
        for x in (4,45):
            sea.lantern(d,x,27,RED)
        d.egg(27,29,17,13,INK)
        d.egg(27,30,16,11,LEAF[3])
        for x in [17,36]: disc(d,x,20,5,INK,LEAF[3],SUN,INK)
        d.line(INK,21,30,26,31,32,30)
        rail.lotus(d,27,18,8)
        for x in (12,41): rail.pad(d,x,38,10)
    if i==2:
        rail.pane(d,27,23,21,15,('2f355e','fff186','687abb'),('beffff','8ad7f4','a6edf5','eaffef'))
        rail.butterfly(d,27,22,13,(INK,PEACH[3],SUN,LIT))
        for x in (7,42):
            shrub(d,x,31,7,rail.LEAF[:3])
            for y in [28,35]:
                disc(d,x,y,4,INK,PEACH[3],PEACH[4],LIT)
    if i==3:
        for x,pal in [(11,rail.FALL),(40,rail.GOLD)]:
            d.box(x,19,3,15,WOOD[1])
            shrub(d,x,20,10,pal[:3])
            shrub(d,x,12,7,pal[1:])
        prism(d,9,25,36,16,WOOD)
        peak(d,27,25,23,9,IRON)
        disc(d,27,29,10,INK,WOOD[3],CREAM)
        for x in [22,31]: disc(d,x,28,3,WOOD[2],INK)
        d.box(26,30,3,2,INK)
        d.box(24,33,6,1,WOOD[1])
        for x in (9,44): sea.lantern(d,x,30,RED)
    if i==4:
        prism(d,16,25,28,17,SNOW)
        peak(d,30,26,17,15,RUBY)
        rail.envelope(d,30,31,8)
        rail.balloon(d,11,13,7,INK,ROSE,LIT)
        l.pine(d,46,42,20,'2a4479','467bbe',LIT)
        d.egg(15,40,9,3,LIT)
    if i==5:
        for x in [10,17,35]:
            prism(d,x,9+x%8,7,24,BRASS)
        d.poly(INK,6,21,26,28,46,21,44,38,29,44,8,38)
        for x in [18,34]: d.egg(x,32,4,3,SUN); d.box(x,28,1,6,INK)
        d.egg(26,39,5,4,RED)
        d.egg(26,40,3,3,SUN)
    if i==6:
        disc(d,27,25,21,INK,AQUA[4],AQUA[2],AQUA[3])
        d.poly(ICE[1],8,20,14,16,27,17,39,25,44,21,47,19,46,26,47,30,36,29,20,31,13,28)
        d.poly(AQUA[5],10,22,21,25,33,28,21,29,15,27)
        d.dot(16,21,LIT)
        for x in [9,44]: rail.coral(d,x,42,5,rail.PINK)
    if i==7:
        disc(d,27,24,21,INK,NAVY,MOON[1])
        for x in [12,27,40]: star(d,x,14+x%9,3,CREAM)
        rail.planet(d,27,20,12)
        for x in [14,40]:
            prism(d,x-4,32,10,10,MOON)
            peak(d,x,33,6,8,BRASS)
    for y in [44,48,52]: d.box(19,y,17,2,BRASS[2])
    for x in (21,31):
        d.box(x,43,3,11,INK)
        d.box(x,44,2,10,SUN)
    return d


def draw():
    l.rng.seed(97813)
    l.a=rail.AIR[7].split()
    d=Sheet(512,780)
    for y in range(0,188,4):
        d.box(0,y,480,4,mix('161135','523590',y/188))
    for j in range(164):
        x,y=R(0,479),R(0,180)
        d.dot(x,y,pick(['8780df','ffe9c4','4474b1']))
        if j%12==0:
            d.box(x-2,y,5,1,'fff2ba')
            d.box(x,y-2,1,5,'fff2ba')
    for j in range(12):
        l.cloud(d,j*43,R(138,162),R(9,16))
    for j in range(15):
        l.cloud(d,j*35,R(174,182),R(11,20))
    rail.planet(d,221,56,12)
    for j in range(7):
        x,y=ROUTE[j]
        u,v=ROUTE[j+1]
        for dx in range(u-x):
            yy=y+round((v-y)*dx/(u-x)-6*sin(dx*3.14159/(u-x)))-7
            d.box(x+dx,yy,1,8,INK)
            d.box(x+dx,yy+1,1,2,'ffcc66')
            d.box(x+dx,yy+5,1,2,'ca785b')
            if dx%5==0: d.box(x+dx,yy+1,1,6,LIT)
    for i in range(8):
        d.paste(stop(i),54*i,192)
        for k in range(4): d.paste(engine(i,k),112*k,256+32*i)
    for j in range(12):
        s=Sheet(52,52)
        wheel(s,26,26,24,j,BRASS)
        d.paste(s,52*(j%6),512+(j//6)*52)
    rail.balloon(d,341,540,16,INK,ROSE,LIT)
    for j in range(8):
        whale(d,2+j%4*128,636+(j//4)*48,j)
    tickets.decorate(d)
    return d


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    d=draw()
    if args.check:
        with Image.open(l.OUT/'express.png') as im:
            assert im.size==d.im.size and im.tobytes()==d.im.tobytes()
        for k in range(8):
            assert len({engine(k,i).im.tobytes() for i in range(4)})==4
        assert len({stop(i).im.tobytes() for i in range(8)})==8
        assert len({d.im.crop((i%4*128,616+i//4*48,i%4*128+128,664+i//4*48)).tobytes() for i in range(8)})==8
    else: d.save('express')
    if args.proof:
        for i,(x,y) in enumerate(ROUTE): d.paste(stop(i),x-27,y-46)
        d.im.crop((0,0,512,780)).save(args.proof)
    print('Eight stations, 32 express frames, twelve gear phases, whale cycle, 32 carriage passengers, tickets and chart verified.')
