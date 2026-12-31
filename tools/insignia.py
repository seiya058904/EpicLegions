"""Bake the command desk and book hardware on the native gameplay grid."""
from argparse import ArgumentParser
from math import sin, pi
from PIL import Image
from landscape import Sheet, OUT

PATH = OUT.parent / 'insignia.png'
INK, AZURE, IVORY, GOLD, BRASS = '251935','2553b4','fffce0','ffc749','a65035'
# Shield, fletched arrow, sabre, four-point star, heart, crown, siege tower.
SIGILS = [
    [8,31,31,31,14,14,4],
    [7,3,5,8,16,48,96],
    [1,3,6,36,24,60,64],
    [8,8,28,127,28,8,8],
    [0,54,127,127,62,28,8],
    [8,73,107,127,62,0,62],
    [73,127,62,54,62,54,119],
]
PAL = [('163489','3073e2','69daff'),('145845','178960','6ef696'),
       ('8e1d43','d53d45','ffa04b'),('5b2985','9547bf','ec99fd'),
       ('106272','15a5a1','86f7e0'),('87352e','c76d27','ffe56d'),
       ('413e6c','5c639b','c0cdff')]
NUMBERS = [
    [14,17,19,21,25,17,14],[4,12,4,4,4,4,14],[14,17,1,2,4,8,31],[30,1,1,14,1,1,30],
    [2,6,10,18,31,2,2],[31,16,30,1,1,17,14],[6,8,16,30,17,17,14],[31,1,2,4,8,8,8],
    [14,17,17,14,17,17,14],[14,17,17,15,1,2,12]]


def glyph(d, x, y, steps, size, color):
    for v,row in enumerate(steps):
        for i in range(size):
            if row & (1 << (size-i-1)):
                d.dot(x+i,y+v,color)


def patches(d):
    for j,(shade,base,high) in enumerate(PAL):
        x=j*16
        d.poly(INK,x,0,x+12,0,x+12,10,x+6,14,x,10)
        d.poly(shade,x+1,1,x+11,1,x+11,10,x+6,13,x+1,10)
        d.poly(base,x+1,0,x+11,0,x+11,8,x+6,11,x+1,8)
        d.box(x+1,0,11,1,high)
        d.box(x+1,1,1,9,high)
        d.line(high,x+1,10,x+6,13,x+10,10)
        off=1 if j==0 else 0
        glyph(d,x+3+off,3,SIGILS[j],7,shade)
        glyph(d,x+3+off,2,SIGILS[j],7,IVORY)
    for i,rows in enumerate(NUMBERS):
        glyph(d,i*6,16,rows,5,'ffffff')
    for j,hot in enumerate((True,False)):
        x=68+j*12
        for y,w in enumerate([1,3,3,9,7,5,5,7,7]):
            d.box(x+4-w//2,17+y,w,1,INK)
            d.box(x+4-w//2,16+y,w,1,(IVORY if y<3 else GOLD) if hot else '716078')
        d.box(x+3,23,3,2,INK)
        d.dot(x+4,22,INK)


def panel(d,x,y,base):
    a,b,c=base
    d.poly(INK,x+4,y,x+49,y,x+53,y+4,x+53,y+48,x+49,y+52,x+4,y+52,x,y+48,x,y+4)
    d.poly(a,x+4,y+1,x+49,y+1,x+52,y+4,x+52,y+46,x+48,y+50,x+4,y+50,x+1,y+47,x+1,y+4)
    d.box(x+2,y+3,50,42,b)
    d.box(x+4,y+2,46,42,b)
    d.box(x+4,y+2,46,1,c)
    d.box(x+3,y+3,48,1,c)
    d.box(x+3,y+32,48,1,a)
    d.box(x+2,y+33,50,12,'ffd480' if b=='ffedbd' else 'edd3ab')
    d.box(x+2,y+33,50,1,c)
    d.box(x+2,y+45,50,4,INK)
    d.line(c,x+2,y+5,x+2,y+29)
    for side in [-1,1]:
        u=x+26 if side<0 else x+27
        for j in range(5):
            d.line(a,u+25*side,y+44-j,u+(25-j)*side,y+44)
        d.line(c,u+24*side,y+39,u+20*side,y+43)
        d.box(u+22*side,y+40,1,1,c)
        for j in range(3):
            d.line(c,u+(21-j*2)*side,y+23-j*3,u+(17-j*2)*side,y+27-j*3)
            d.line(c,u+(21-j*2)*side,y+22-j*3,u+(17-j*2)*side,y+26-j*3)
        d.box(u+20*side,y+26,1,3,a)
        d.box(u+20*side-1,y+27,3,1,a)


def buttons(d):
    # A folded map, plumed helmet, brass cog and recessed door.
    y=86
    d.poly(INK,0,y+4,5,y+1,9,y+3,14,y+1,14,y+11,9,y+14,5,y+12,0,y+14)
    d.poly(IVORY,1,y+5,5,y+2,9,y+4,13,y+3,13,y+10,9,y+13,5,y+11,1,y+12)
    d.poly('e3a455',5,y+2,9,y+4,9,y+13,5,y+11)
    d.line('3a9b77',1,y+6,6,y+9,10,y+6,13,y+6)
    d.egg(10,y+4,2,2,'e93141')
    d.dot(10,y+3,IVORY)
    x=16
    d.egg(x+5,y+4,5,4,INK)
    d.egg(x+5,y+4,4,3,'3da3ff')
    d.line('a8faff',x+2,y+4,x+3,y+2,x+6,y+2)
    d.egg(x+8,y+9,6,5,INK)
    d.box(x+3,y+8,11,7,INK)
    d.egg(x+8,y+9,5,4,'c4ceff')
    d.box(x+4,y+8,10,6,'8f92d8')
    d.box(x+6,y+6,4,2,IVORY)
    d.box(x+6,y+10,8,4,INK)
    d.box(x+10,y+11,1,2,GOLD)
    d.box(x+5,y+9,10,1,GOLD)
    x=39
    for n in range(8):
        d.box(x+round(5*sin(n*pi/4))-1,y+6+round(5*sin((n+2)*pi/4)),3,3,GOLD)
    for r,p in [(5,BRASS),(4,GOLD),(3,IVORY),(2,INK)]:
        d.egg(x,y+7,r,r,p)
    d.box(50,y+1,10,13,INK)
    d.box(51,y+2,8,11,IVORY)
    d.poly('ed9250',51,y+3,56,y+4,56,y+12,51,y+13)
    d.dot(55,y+8,INK)
    d.box(57,y+6,6,3,INK)
    d.line('89faff',57,y+7,63,y+7,60,y+4)
    d.line('89faff',63,y+7,60,y+10)
    # Tiny enamel heart, sword, hourglass and payment shortfall.
    glyph(d,65,y+5,SIGILS[4],7,BRASS)
    glyph(d,65,y+4,SIGILS[4],7,'ff5157')
    d.box(67,y+6,2,1,IVORY)
    d.line(INK,76,y+11,83,y+4,83,y+6,79,y+10)
    d.line(AZURE,77,y+11,83,y+5)
    d.line(BRASS,76,y+8,79,y+11)
    for k in [0,1]:
        x=88+10*k
        d.box(x,y+3,9,1,INK)
        d.box(x,y+11,9,1,INK)
        d.line(BRASS,x+1,y+4,x+7,y+10)
        d.line(BRASS,x+7,y+4,x+1,y+10)
        d.box(x+2,y+4+6*k,5,1,GOLD)
        d.box(x+3,y+5+4*k,3,1,GOLD)
    d.egg(114,y+7,5,5,'8e2435')
    d.egg(114,y+6,4,4,'e13c43')
    d.box(111,y+6,7,2,IVORY)
    d.box(112,y+3,3,1,'ffab5b')


def plumage(d):
    for step in range(6):
        x=step*30
        for r in range(3):
            u=x+3+r*5
            y=105+r*6+round((1+sin(step*pi/3))*(2-r))
            d.poly(INK,u,y,u+8,y+3,x+29,y+3,x+29,y+12-r,u+8,y+10-r,u+2,y+6)
            d.poly(BRASS,u+2,y+2,u+8,y+4,x+28,y+4,x+28,y+11-r,u+8,y+9-r,u+3,y+6)
            d.poly(GOLD,u+2,y+2,u+8,y+4,x+28,y+4,x+28,y+8-r,u+8,y+8-r,u+4,y+5)
            d.line(IVORY,u+2,y+2,u+8,y+4,x+26,y+4)
            d.line(IVORY,u+5,y+5,u+8,y+6,x+22,y+6)
        d.egg(x+26,121,3,4,INK)
        d.egg(x+26,120,2,3,GOLD)
        d.dot(x+26,118,IVORY)
    for n in range(2):
        x=14+28*n
        d.poly(INK,x-9,145,x-8,162,x,157,x+8,162,x+9,145)
        d.poly('773253' if not n else '2d3377',x-7,145,x-7,160,x,155,x+7,160,x+7,145)
        for size,co in [(11,INK),(10,BRASS),(9,GOLD),(8,'96163e' if not n else '16357b'),(6,'d13645' if not n else AZURE)]:
            d.egg(x,146,size,size,co)
        d.line(IVORY,x-7,140,x-4,138,x+2,137)
        glyph(d,x-3,143,SIGILS[3],7,'ffe370')
        d.dot(x,146,IVORY)


def honours(d):
    # Etched trophy and laurel. The other half of the wreath is reflected in game.
    y=166
    d.line(BRASS,25,y+28,16,y+26,10,y+21,6,y+13,6,y+5)
    d.line(GOLD,25,y+27,16,y+25,10,y+20,6,y+11)
    for x,v in [(6,10),(8,16),(12,22),(18,26)]:
        for dx,dy in [(-6,-5),(3,-8)]:
            d.poly(BRASS,x,y+v,x+dx//2-2,y+v+dy//2+1,x+dx,y+v+dy,x+dx//2+1,y+v+dy//2)
            d.line(GOLD,x,y+v-1,x+dx,y+v+dy)
            d.dot(x+dx,y+v+dy,IVORY)
    x=48
    for col,step in [(INK,0),(BRASS,1),(GOLD,2)]:
        d.poly(col,x-11+step,y+5+step,x-5,y+9+step,x,y+1+step,x+5,y+9+step,
               x+11-step,y+5+step,x+8-step,y+16-step,x-8+step,y+16-step)
    d.line(IVORY,x-6,y+13,x+6,y+13)
    for u,v in [(x-11,5),(x,2),(x+11,5)]:
        d.egg(u,y+v,2,2,INK)
        d.egg(u,y+v-1,1,1,GOLD)
        d.dot(u,y+v-2,IVORY)
    d.egg(x,y+10,2,2,BRASS)
    d.egg(x,y+10,1,2,'dd2441')
    d.dot(x,y+9,IVORY)
    for j,c in enumerate(['224daf','ac3844']):
        x=71+32*j
        d.poly(INK,x+29,y,x+1,y+6,x+1,y+18,x+6,y+14,x+6,y+39,x+14,y+34,x+22,y+39,x+22,y+12,x+29,y+10)
        d.poly(c,x+7,y+12,x+21,y+9,x+21,y+37,x+14,y+32,x+7,y+37)
        d.line(GOLD,x+9,y+14,x+9,y+33,x+14,y+30,x+19,y+33,x+19,y+14)
        d.poly(BRASS,x+2,y+7,x+29,y+1,x+29,y+9,x+5,y+14,x+2,y+16)
        d.line(GOLD,x+2,y+7,x+29,y+1)
        d.line(IVORY,x+6,y+7,x+24,y+3)
        glyph(d,x+11,y+18,SIGILS[5 if j==0 else 0],7,IVORY)


def etch(d,n):
    # A pair of engraved vignettes at the edge of the report.
    x,y=(n%2)*80,212+n//2*48
    far,mid,near='f7d694','edbb76','cf844e'
    d.egg(x+22,y+19,12,12,far)
    d.box(x+9,y+16,21,1,'ffedbd')
    d.line('ffedbd',x+19,y+19,x+35,y+19)
    for a,b in [(4,13),(8,10),(34,6)]:
        d.line(near,x+a,y+b,x+a+2,y+b+1,x+a+4,y+b)
    d.poly(far,x,y+27,x+8,y+18,x+16,y+30,x+33,y+21,x+50,y+36,x+61,y+44,x,y+44)
    d.poly(mid,x,y+30,x+17,y+28,x+21,y+31,x+40,y+33,x+48,y+41,x+64,y+44,x,y+44)
    if n<3:
        for a,b in [(3,19),(17,10),(30,24)]:
            u=x+a
            d.box(u,y+b,7,38-b,near)
            d.box(u+2,y+b+3,1,3,far)
            d.box(u+4,y+b+3,1,3,far)
            if n==1:
                d.box(u-1,y+b-1,9,3,near)
                for k in range(3): d.box(u+k*4-1,y+b-3,1,2,near)
            else:
                d.poly(near,u-2,y+b,u+3,y+b-7,u+8,y+b)
                if n==2: d.line(near,u+3,y+b-10,u+3,y+b,u+9,y+b-1)
        d.box(x+8,y+26,23,11,near)
        d.line(near,x+20,y+4,x+20,y+1,x+27,y+2,x+20,y+3)
        d.egg(x+21,y+36,3,6,mid)
    elif n==3:
        d.poly(near,x+4,y+30,x+41,y+30,x+32,y+38,x+10,y+38)
        for u,v in [(x+18,y+4),(x+30,y+12)]:
            d.line(near,u,v,u,y+30)
            d.poly(near,u-1,v+2,u-11,y+27,u-1,y+27)
            d.poly(near,u+1,v,u+8,v+1,u+1,v+3)
    elif n==4:
        for a in range(4):
            d.box(x+12*a,y+27,11,7,near)
            d.box(x+12*a,y+26,10,1,near)
            for k in range(3): d.box(x+12*a+2+3*k,y+28,1,2,far)
        d.box(x+39,y+24,4,5,near)
        d.box(x+38,y+22,6,2,near)
        for k in range(5): d.egg(x+42-6*k,y+19-2*k,2+k,2+k,mid)
        d.box(x,y+35,53,2,near)
    else:
        d.egg(x+23,y+13,18,8,near)
        d.egg(x+23,y+13,16,6,mid)
        d.egg(x+23,y+13,13,4,far)
        for a in [12,19,26,33]: d.line(near,x+a,y+19,x+22+(a-22)//2,y+26)
        d.box(x+15,y+25,15,3,near)
        d.box(x+18,y+28,10,2,near)
        d.box(x+5,y+11,36,2,near)
    for k in range(3):
        d.box(x+4*k,y+37+2*k,39+5*k,1,near)
    d.box(x,y+43,62,1,near)
    d.box(x+65,y+43,3,1,near)


def draw():
    d=Sheet(180,356)
    patches(d)
    panel(d,0,30,('b85b38','ffedbd','fffee4'))
    panel(d,60,30,('764146','bf9c93','e8c296'))
    panel(d,120,30,('623648','9e5c50','c58157'))
    buttons(d)
    plumage(d)
    honours(d)
    for n in range(6): etch(d,n)
    return d.im


if __name__=='__main__':
    args=ArgumentParser()
    args.add_argument('--check',action='store_true')
    im=draw()
    if args.parse_args().check:
        with Image.open(PATH) as ref:
            assert ref.tobytes()==im.tobytes() and im.size==ref.size
        print('Role pennants, command tiles, seals and six pinion poses checked.')
    else:
        im.save(PATH,optimize=True)
