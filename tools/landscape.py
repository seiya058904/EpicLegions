"""Epic Legions native-resolution world art. Python 3.12 + Pillow.

Every mark is authored on the 480 x 270 game grid. A 16-pixel gutter on
each side is reserved for parallax. The game only needs the baked atlases.
"""
from argparse import ArgumentParser
from functools import cache
from math import sin, cos, tau, pi, sqrt
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / 'art' / 'land'
W = 512
rng = Random()
R = rng.randint
pick = rng.choice


@cache
def rgb(c):
    return tuple(bytes.fromhex(c)) if isinstance(c, str) else c


def mix(a, b, t=0.5):
    return tuple(round(x + (y-x)*t) for x,y in zip(rgb(a),rgb(b)))


class Sheet:
    def __init__(self, w=W, h=280):
        self.im = Image.new("RGBA", (w,h))
        self.g = ImageDraw.Draw(self.im)

    def box(self, x,y,w,h, c):
        if w > 0 and h > 0:
            self.g.rectangle((x,y,x+w-1,y+h-1), rgb(c))

    def dot(self, x,y,c):
        self.g.point((x,y), rgb(c))

    def egg(self, x,y,w,h,c):
        self.g.ellipse((x-w,y-h,x+w,y+h),rgb(c))

    def poly(self, c, *coords):
        self.g.polygon(coords, rgb(c))

    def line(self, c, *coords):
        self.g.line(coords, rgb(c))

    def halo(self, x,y,r,c,max_alpha):
        # Quantized light repeated in the local palette.
        for n in range(r,0,-1):
            next_alpha = round(max_alpha*((1.0-(n-1)/r)**2)/4)*4
            if next_alpha:
                self.egg(x,y,n,n,(*rgb(c),next_alpha))

    def paste(self, layer, x=0,y=0):
        self.im.alpha_composite(layer.im, (x,y))

    def save(self, name):
        self.im.save(OUT / f'{name}.png', optimize=True)


# Per stage: upper/low sky, horizon, cumulus light/mid/shadow, solar disc,
# three levels of mountain haze (near to far), lake mid and sparkle.
AIR = [
    '2996de 76cefc fff1bf fffdf4 e2efff b8d2fb fffdda 427ca4 6eaae7 9dccf4 4fb7e8 b1f7fa',
    '509edb b7d8ef ffe49d fffcda ffedbc ffcda4 fff5c4 737fa0 8da2b5 a8c4dc 74b0c0 fff5b3',
    '84509e f3796a ffd681 ffb162 f78262 bb4c71 fff3bc 6c4773 99547a d48179 bb706d ffda79',
    '34466f 829cba cfdae5 b5cadd 99aec9 748ab2 d3e4ee 405a83 6a88a4 97b5c6 5789a2 a6e2e6',
    '545baf f599ae ffd5c4 ffe1d7 e7bece c996be fff5da 655d96 a188c1 d39dba 8887bb f9c1de',
    '141447 30498b 67c0c4 8aa6ce 4c6fb5 374889 fff7c1 294575 3e6da0 5a96bd 30568f 6cdfe1',
    '43274d b74b53 ffaf55 d46955 ab424c 763b52 ffeb7c 593251 7d3e56 ba6258 e95b38 ffc948',
    '181538 662458 e6564c db6247 883052 52204a ffcd71 301f44 52234f 9b3555 a5314a ff7549',
]
# Deepest forest, shade, middle, lit, glowing tip, ground shade/mid/light, track mid/high/low, bloom.
EARTH = [
    '22435b 286966 4c9963 91be59 cfe568 86b154 a7c656 cad76b d0ad6a edce89 b4925b fff2ba',
    '4c354f 8e5946 b88345 efa947 ffe67b c7873d ecb752 fbd778 cd9050 eab06a a7664c fff0af',
    '452549 793559 c03c3a ff683b ffb443 ab443f db5a36 ff8c40 d67b4c f4a552 b3534d ffc341',
    '25384e 315068 386e78 528e7b 84ac79 4b7573 679083 88a394 827e77 9c9280 606275 b4cddc',
    '322c59 4e4a7c 7a78a3 bfb8d6 ffe2de 9094bf b1b9df f6deea c5bfd9 e6d8e6 a69ebf fffff7',
    '191836 202d54 245276 318296 84d8c6 345e85 4b7995 60afb7 567697 7796b4 3e537d 98f4d0',
    '251835 43213c 672d42 963d42 e26640 793849 8f4650 b75e49 a05453 cc6f4e 7f3845 ff9a37',
    '190f2c 32163c 522140 88273d db403a 702749 883855 b34a55 905067 a96169 6a364f ff9d45',
]


def light(d, x,y,rad,color,alpha):
    halo = Sheet(rad*2+1,rad*2+1)
    halo.halo(rad,rad,rad,color,alpha)
    d.paste(halo,x-rad,y-rad)


def sky(s):
    d = Sheet()
    top,low,horizon,_,_,_,sun,*_ = a
    for start,end,fr,to in [(0,76,top,low),(76,134,low,horizon)]:
        for y in range(start,end,3):
            col = mix(fr,to,(y-start)/(end-start))
            d.box(0,y,W,3,col)
            for i in range(R(3,6)):
                d.box(R(0,W), y-1, R(2,30),1,col)
    if s in (4,5,7):
        for i in range(100 if s==5 else 44):
            x,y=R(0,W),R(18,97)
            c=mix(pick([a[2],a[6]]),a[0],R(1,7)/10)
            if i%17==0:
                d.box(x-1,y,3,1,c)
                d.box(x,y-1,1,3,c)
                c=sun
            d.dot(x,y,c)
    if s==5:
        # Two rippling curtains of northern lights.
        for t,col in [(0,'9669ea'),(1,'53ffba')]:
            curtain = Sheet()
            for x in range(W):
                y=round(61+sin(x/55+0.3)*14+sin(x/24)*5+8*t+5*cos(x/16+t))
                w=round((29+11*sin(x/10)+7*sin(x/34))*(1 if t else 1.25))+R(-3,3)
                intensity = (0.50+0.24*sin(x/15+1.5)+0.12*cos(x/6)+R(-7,10)*0.01)*(.7 if t==0 else 1)
                for i in range(9,0,-1):
                    opacity = int(intensity * 196 * (1-i/10)**1.5)
                    curtain.box(x,y-int(w*i/9),1,int(w*i/9),(*rgb(col),opacity))
                curtain.dot(x,y, (*rgb(col),max(0,int(intensity*100))))
            d.paste(curtain)
    x,y,r = [(308,51,13),(202,69,23),(300,79,31),(324,63,18),(197,57,21),
             (333,56,22),(350,68,22),(256,59,25)][s]
    if s!=3:
        light(d,x,y,3*r,sun,160 if s!=7 else 95)
        if s==7:
            for i in range(160):
                th=rng.random()*tau
                vx,vy=cos(th),sin(th)
                n=R(r+2,r+4) + int(rng.random()**5 * 18)
                d.line(mix(a[3],a[4],.4),x+int(vx*r),y+int(vy*r),x+int(vx*n),y+int(vy*n))
            d.egg(x,y,r+2,r+2,'f88236')
            d.egg(x,y,r+1,r+1,sun)
            d.egg(x,y-1,r,r,a[0])
            light(d,x-10,y+23,14,'ff8624',185)
            d.egg(x-10,y+23,3,2,'fff69b')
            d.box(x-25,y+23,29,1,sun)
        else:
            d.egg(x,y,r,r,sun)
            if s in (4,5):
                for i in range(16):
                    xx,yy=R(-r,r),R(-10,16)
                    if xx*xx+yy*yy<(r-5)**2:
                        n=R(1,4)
                        d.egg(x+xx,y+yy,n,int(n*.70),mix(sun,low,.13))
    return d


def cloud(d,x,y,r,bottom=False):
    # Overlapping stepped lobes, cool bases and small breaks in the lit edge.
    hi,mid,lo=a[3:6]
    if bottom:
        hi,mid,lo=[mix(c,a[2],.40) for c in (hi,mid,lo)]
    for offset in (-W,0,W):
        j=x+offset
        d.box(j-3*r,y-r//3,r*6,r//3+2,mid)
        d.box(j-4*r,y-r//4,r*7,2,mid)
        d.box(j-r*2,y+4,r*3,1,lo)
    balls=[]
    for xx,yy,w in [(-1.95,-.22,.48),(-1.35,-.32,.86),(-.62,-.50,.91),
                    (0,-.84,1),(.9,-.61,.84),(1.5,-.22,.64),(2,-.22,.42),(2.44,-.11,.28)]:
        z=round(w*r*R(82,113)/100)
        balls.append((x+round(xx*r),y+round(yy*r*R(70,120)/100),z))
    for j in (-W,0,W):
        if not -r*4<x+j<W+r*4:
            continue
        for xx,yy,k in balls:
            d.egg(j+xx,yy,k,k,hi)
        for xx,yy,k in balls:
            d.egg(j+xx+1,yy+max(1,k//3),k,k,mid)
        for idx,(xx,yy,k) in enumerate(balls):
            d.egg(j+xx+1,yy+k//2,k*(7 if idx%2 else 8)//10,k*(5 if idx%2 else 4)//7,lo)
        for xx,yy,k in balls[1::3]:
            d.egg(j+xx-k//2,yy+k//3,k//2,k//3,mid)
            d.egg(j+xx-k//3,yy+k//2,k//2,k//3,lo)
            d.box(j+xx-k,yy+k//3,k//3,1,hi)
        d.box(j+x-2*r,y,r*4,max(2,r//3),lo)
        d.box(j+x-2*r-r//2,y-1,r,1,mid)
        d.box(j+x+2*r,y-2,r,1,hi)
        d.box(j+x+r//2,y+3,r,1,mid)


def vapor(s):
    d = Sheet()
    for i in range(31):
        x,y=R(0,W-60),R(26,112)
        c=mix(a[3],a[5],R(1,9)*.1)
        d.box(x,y,R(4,43),1,c)
        if i%3==0:
            d.box(x+8,y-1,R(2,10),1,c)
    for j in range(6):
        cloud(d, R(80*j,80*j+60),R(98,113),R(13,21),True)
    layouts=[
        [(25,78,17),(96,70,24),(144,74,11),(205,60,5),(357,88,16),(431,66,19),(495,85,13)],
        [(120,88,19),(71,63,13),(293,75,14),(398,70,22),(471,61,11)],
        [(23,70,16),(105,69,17),(167,94,24),(374,87,8),(471,65,12)],
        [(30,46,25),(113,71,22),(214,74,24),(306,65,15),(411,66,30)],
        [(53,70,16),(117,75,8),(316,76,18),(396,58,15),(472,47,18)],
        [(54,88,10),(131,86,15),(341,90,10),(451,83,13)],
        [(40,86,17),(120,80,20),(163,89,12),(323,95,10),(455,81,19)],
        [(67,97,9),(151,102,8),(316,112,9),(420,93,13)],
    ]
    for x,y,r in layouts[s]:
        cloud(d,x,y,r)
    return d

def mountain(d,x,y,w,bottom,s,shadow,face,distant=False):
    # Carve the larger planes and then break the ridge lines into ledges.
    h=bottom-y
    snow = s in (0,3,4,5)
    cap = a[3] if snow else mix(face,a[3],.40)
    bright = mix(face, cap, .70 if snow else .28)
    dark = mix(face,shadow,.30)
    if distant:
        bright=mix(bright,face,.40)
        cap=mix(cap,face,.40)
    ridge = []
    for t in (-1,-.87,-.73,-.59,-.47,-.39,-.33,-.22,-.12,0,.12,.19,.27,.36,.43,.56,.68,.73,.85,1):
        shift=R(-h//10,h//13) if abs(t)>.16 else 0
        ridge.extend([x+round(t*w),y+round(h*abs(t)**.84)+shift])
    d.poly(shadow,*ridge,x+w,bottom+22,x-w,bottom+22)
    d.poly(face,*ridge[:20],x+w//5,y+h//2,x+w//6,y+h*2//3,x+int(w*.46),bottom,x-w,bottom)
    if not distant and h>35:
        # Forked ridges instead of a straight divide down the peak.
        def ridge_facet(color,*pts):
            poly=[]
            for u,v in pts:
                poly.extend((x+round(u*w*.01),y+round(v*h*.01)))
            d.poly(color,*poly)
        ridge_facet(shadow,(-8,15),(-12,35),(-16,39),(-19,54),(-27,59),
                       (-35,80),(-38,74),(-49,83),(-40,79),(-29,53),(-18,43))
        ridge_facet(dark,(-6,28),(-11,49),(-18,52),(-20,61),(-33,80),(-28,57))
        ridge_facet(shadow,(-4,28),(4,40),(5,54),(7,60),(4,73),(0,62),
                    (-1,44),(-6,52),(-13,64),(-4,39))
        ridge_facet(dark,(6,28),(25,48),(22,50),(43,81),(35,75),(20,57))
        ridge_facet(bright,(3,24),(21,56),(20,61),(28,78),(18,65),(15,51))
        if snow:
            ridge_facet(bright,(-4,8),(1,25),(-4,37),(-4,30),(-13,43),(-8,24))
            ridge_facet(cap,(-7,20),(-9,35),(-13,36),(-19,49),(-28,56),(-19,44),(-13,32))
            ridge_facet(bright,(-27,45),(-31,56),(-46,71),(-41,62),(-49,68))
            ridge_facet(bright,(-4,49),(-7,58),(-18,65),(-15,59))
            ridge_facet(cap,(2,22),(9,34),(11,48),(8,45),(6,35))
    for i in range(1,18):
        j,k=ridge[2*i:2*i+2]
        f,g=ridge[2*i+2:2*i+4]
        side=-1 if i<9 else 1
        sz=int((bottom-k)*R(3,9)/10)
        if sz<2:
            continue
        c=pick([face,bright,dark]) if side==-1 else pick([dark,shadow,face])
        d.poly(c,j,k,f,g,j+side*sz*2//3,k+sz,j+side*sz//3,k+sz//3)
        length = R(1,4)+int((bottom-k)**2/h*(.25 if snow else .05))
        c=cap if i in (6,7,8,9) else bright
        b=j+int(length*.77)*side
        d.poly(c,j,k,f,g,b,k+length,j+side*length//3,k+length//2,b-side*6,k+length+2)
        if not distant:
            for n in range(4):
                q=R(0,length)
                xx=j+int(q*.77)*side+R(-6,5)
                d.line(c,xx,k+q+4,xx+side*2,k+q+2)
    if snow:
        d.poly(cap,x,y,x+4,y+10,x+3,y+10,x+8,y+19,x,y+13,x+1,y+17,x-5,y+11,x-11,y+15)
        d.poly(bright,x-13,y+17,x-12,y+13,x-18,y+17,x-23,y+25)
        d.line(cap,x-1,y+4,x-3,y+8,x-14,y+17)


def pine(d,x,y,h,shade,face,snow=None):
    d.box(x,y-h,1,h,shade)
    for n in range(3):
        r=max(1,int(h*(.12+.05*n)))
        high=y-h+n*h//5
        low=y-h+(n+2)*h//5
        d.poly(shade,x,high,x-r,low,x+r,low)
        d.poly(face,x,high,x-r,low,x-1,low,x-1,low-1)
        if snow:
            d.line(snow,x,high,x-r,low,x-1,low-1,x+r-1,low)
            d.dot(x+1,high+1,snow)


def tower(d,x,y,w,h,c,lit,roof,glow):
    d.box(x-w//2,y-h,w,h,c)
    d.box(x-w//2,y-h,max(1,w//3),h,lit)
    d.box(x-w//2-1,y-h,w+2,2,roof)
    d.poly(roof,x,y-h-int(w*1.4),x-w//2-1,y-h,x+w//2+1,y-h)
    d.line(c,x,y-h-int(w*1.4),x-w//2-1,y-h)
    for j in range(y-h+3,y-1,5):
        d.box(x,j,1,2,glow)


def beacon(d,x,y,r,base,lit,roof,glow):
    d.box(x-r,y-r,r*2,r,base)
    d.box(x-r,y-r,r//2,r,lit)
    for j in range(-r,r,3):
        d.box(x+j,y-r-2,2,2,base)
        d.box(x+j,y-r+2,1,2,glow)
    for off,ht in [(0,2.5),(-.55,1.9),(.50,1.75),(-1,1.1),(.82,1.3)]:
        tower(d,x+round(off*r),y,max(2,round(r*.42)),int(r*ht),base,lit,roof,glow)


def isle(d,x,y,r):
    shadow,face = a[7],a[8]
    d.egg(x,y,r,r//4,shadow)
    for j in range(-r+1,r):
        drop=int((1-abs(j)/r)*r*.80)+R(2,5)
        d.box(x+j,y,1,drop,shadow if j>0 or R(0,5)<1 else face)
        if j%3==0:
            d.box(x+j,y+drop+2,1,1,shadow)
    d.box(x-r+1,y-r//5,r*2-1,1,a[3])
    if r>10:
        beacon(d,x,y-1,r//2,shadow,face,shadow,a[6])
        d.box(x-r//2,y+1,1,r+6,a[3])
        d.box(x-r//2+1,y+1,1,r,a[6])
    else:
        tower(d,x,y,3,r+6,shadow,face,shadow,a[3])


def peaks(s):
    d=Sheet()
    for i in range(10):
        mountain(d,i*58,R(68 if s==4 else 81,107),R(52,87),136,s,a[9],mix(a[9],a[2],.32),True)
    sets=[
        [(343,87,94),(251,79,88),(175,56,100),(90,91,64),(451,61,97)],
        [(89,72,91),(188,109,79),(345,89,69),(447,81,72)],
        [(44,52,85),(158,84,90),(222,107,86),(422,75,105)],
        [(105,76,94),(224,104,95),(444,66,91)],
        [(326,43,106),(404,73,80),(229,84,87),(126,60,101),(62,78,79)],
        [(392,84,93),(286,88,83),(116,76,81),(54,48,84)],
        [(194,65,94),(398,72,110),(445,57,95)],
        [(87,74,119),(176,106,54),(383,84,89),(460,38,92)],
    ]
    for x,y,w in sets[s]:
        mountain(d,x,y,w,136,s,a[8],mix(a[8],a[9],.60))
    if s==6:
        # A split caldera, hot core and rivers of glass.
        for k in range(16):
            y=65-k*2
            r=R(4,8)+k//2
            x=192+k*3+int(6*sin(k*.6))
            for j in range(3):
                q=x+R(-k,k)
                u=y+R(-6,5)
                d.egg(q,u,r,r,mix(a[4],a[0],min(.95,k/17)))
                d.egg(q+2,u-3,r,r,mix(a[5],a[0],min(.94,k/16)))
        for x in range(244,320,3):
            y=30+R(-3,3)
            r=R(1,7)
            d.egg(x,y,r*2,r,a[0])
        d.poly(a[7],87,134,141,100,150,93,181,62,206,62,251,104,294,132)
        d.poly(a[8],87,134,141,100,150,93,181,62,197,62,171,96,174,90,160,121,181,105,170,134)
        for i in range(4):
            x=181+6*i
            for y in range(62,115):
                delta=pick([-1,-1,-2,0,0,0,1])+int(i==3)
                d.box(x,y,4,1,a[3])
                d.box(x,y,2,1,a[2])
                x+=delta
        d.box(181,61,25,2,a[6])
        for i in range(35):
            d.box(R(165,226),R(36,63),1,R(1,3),pick([a[3],a[2],a[6]]))
        light(d,193,61,21,a[2],145)
    if s==7:
        for x,y,r in [(76,56,7),(126,68,13),(166,84,8),(308,62,5),(365,68,15),(423,52,6)]:
            isle(d,x,y,r)
    if s in (1,2,3,5,6):
        x,h,r={1:(341,105,13),2:(146,92,12),3:(306,106,16),5:(175,101,18),6:(348,98,11)}[s]
        d.poly(a[7],x-r,h,x+r,h,x+r*4,133,x-r*4,133)
        beacon(d,x,h+1,r,a[7],a[8],mix(a[7],a[8],.35),a[6])
    for x in range(0,W):
        y=round(118+sin(x*.04)*4+cos(x*.08+2)*2)+R(0,2)
        d.box(x,y,1,30,a[7])
        if x%4==0 and s<6:
            pine(d,x,y+1,R(4,10),a[7],a[7])
    return d


def village(d,x,y,wall,tile):
    d.box(x-4,y-5,8,5,wall)
    d.box(x-4,y-5,3,5,mix(wall,tile,.52))
    d.box(x+1,y-3,2,3,a[7])
    d.box(x-3,y-3,1,1,a[6])
    d.poly(tile,x-6,y-5,x-3,y-8,x+2,y-8,x+5,y-5)
    d.line(mix(tile,a[6],.38),x-6,y-5,x-3,y-8,x+2,y-8)
    d.box(x-2,y-10,1,3,tile)


def shrub(d,x,y,r,colors):
    base,mid,lit=colors
    d.egg(x,y,r,r*4//5,base)
    for i in range(max(4,r)):
        n=R(max(1,r//4),max(2,r//2))
        j,k=R(-r+1,r-1),R(-r//2,r//4)
        d.egg(x+j,y+k,n,n,base if j+k>r//3 else mid)
        if j+k<r//4:
            d.box(x+j-n+1,y+k-n,max(n,2),1,lit)
            d.box(x+j-n,y+k-n+1,2,1,lit)
    d.box(x-r,y+1,2*r,1,base)


def broadleaf(d,x,y,r,s):
    trunk=mix(p[0],p[1],.55)
    d.box(x-1,y-r-3,2,r+5,trunk)
    d.line(trunk,x,y-r//2,x-r//2,y-r-2)
    d.line(trunk,x,y-r//2+1,x+r//2,y-r-1)
    for i,j,k in [(0,-1.1,.71),(.64,-1,.5),(-.68,-1.1,.54),(-.08,-1.63,.71)]:
        shrub(d,x+round(i*r),y+round(j*r),int(k*r),p[1:4] if s!=4 else [p[1],p[2],p[4]])


def mill(d,x,y):
    wall,shade,tile=('fff4cd','d5ab89','b95a60') if stage==0 else ('ffeaa3','d88259','983f4a')
    d.poly(shade,x-5,y+2,x-3,y-9,x+3,y-9,x+5,y+2)
    d.poly(wall,x-5,y+2,x-3,y-9,x+1,y-9,x+3,y+2)
    d.box(x-1,y-3,2,6,a[7])
    d.box(x+2,y-6,1,2,a[7])
    d.poly(tile,x,y-16,x-5,y-9,x+5,y-9)
    d.line(p[4],x,y-16,x-5,y-9)


def middle(s):
    d=Sheet()
    # Far bank. A continuous horizontal body of water gives the eye a rest.
    for x in range(W):
        h=int(129+4*sin(x*.035+s)+4*cos(x*.012+2)+.6*cos(.19*x))
        if s in (0,1) and abs(x-(289 if s==0 else 140))<57:
            h=min(h,121+int(abs(x-(289 if s==0 else 140))*.12))
        d.box(x,h,1,42,p[1])
        d.box(x,h+1,1,6,p[2])
        if x%3==0 and s not in (6,7):
            pine(d,x,h+2,R(4,16),mix(a[7],p[1],.6),mix(a[8],p[2],.65),p[3] if s==4 else None)
    if s in (0,1):
        x=289 if s==0 else 140
        d.egg(x,130,82,11,p[2])
        d.egg(x-4,130,50,10,p[3])
        for q,j in [(-48,126),(-31,123),(-22,123),(26,124),(38,125)]:
            village(d,x+q,j,'fff3d1','cd6154')
        mill(d,x,121)
        for off in (7,16,39,49,50,-9,-28):
            shrub(d,x+off,125,R(2,4),p[1:4])
    elif s in (3,5):
        for i in range(23):
            x=R(115,400)
            if (s==3 and (x<182 or x>255)) or (s==5 and x<260):
                tower(d,x,130,R(3,6),R(8,23),p[1],p[2],p[1],a[6])
    for y in range(130,154):
        d.box(0,y,W,1,mix(a[10],p[1],max(0,(136-y)/10)))
        for i in range(13):
            x=R(0,W)
            col=pick([a[10],mix(a[10],a[11],.35),mix(a[10],p[1],.35)])
            d.box(x,y,R(3,26),1,col)
    for i in range(72):
        d.box(R(0,W),R(130,147),R(2,9),1,a[11])
    if s==2:
        for x,y,r in [(100,148,22),(143,143,15),(205,139,11),(404,139,26),(378,144,12)]:
            broadleaf(d,x,y,r,s)
    if s in (2,3):
        # A small arched viaduct with balustrades and lit post caps.
        x=298 if s==2 else 202
        for j in range(-67,68):
            t=(j+67)%27-13
            yy=round(117+j*j*.0023)
            hh=round(15-sqrt(max(0,11*11-t*t)))
            d.box(x+j,yy,1,hh,p[1])
            d.box(x+j,yy,1,2,p[2])
            if (j+67)%27 in (0,26):
                d.box(x+j,yy-2,1,142-yy,p[1])
                d.box(x+j,yy-4,1,2,a[6])
            if j%4==0:
                d.box(x+j,yy-2,1,3,p[2])
            d.dot(x+j,yy-3,p[3])
    for x in range(W):
        y=int(148+4*sin(x/37+s)+2*cos(x/12)-.00042*(x-256)**2)
        d.box(x,y,1,45,p[2])
        d.box(x,y,1,2,p[3])
        if x%10==0:
            d.box(x,y+2,R(3,12),1,p[3])
    for x in range(0,W,6):
        if s==1 and abs(x-140)<27:
            continue
        if 172<x<380 and R(0,10)<9:
            continue
        y=int(148+4*sin(x/37+s)+2*cos(x/12)-.00042*(x-256)**2)+R(2,6)
        if s in (6,7):
            rock(d,x,y,R(5,19),p[:4],R(1,3))
        elif s in (3,4,5) or s==0 and x>288:
            pine(d,x,y,R(10,28),p[1],p[2],p[3] if s==4 else None)
        elif R(0,4)==0:
            broadleaf(d,x,y,R(6,14),s)
    for x in range(0,W,9):
        y=151+round(2*sin(x/14))
        if s>=6:
            rock(d,x,y,R(3,9),p[:4],R(1,2))
        elif x<143 or x>361 or R(0,4)==0:
            shrub(d,x,y,R(3,10),p[2:5] if s==4 else p[1:4])
    if s in (0,1,2):
        # Post and beam pasture fence, framing the far ends of the road.
        for start,end in [(92,174),(355,406)]:
            d.box(start,147,end-start,2,mix(p[1],p[2]))
            d.box(start,147,end-start,1,mix(p[3],a[6],.38))
            for x in range(start,end,13):
                d.box(x,144,2,10,p[1])
                d.box(x,144,1,9,p[3])
                d.box(x,144,2,1,p[4])
    return d


def rock(d,x,y,r,colors,stretch=1):
    shade,main,face,lit=colors
    w=r
    h=int(r*.72*stretch)+1
    t=R(-r//3,r//3)
    d.poly(shade,x-w,y,x-w+1,y-h//2,x+t-w//3,y-h,x+t+w//3,y-h+1,
           x+w-1,y-h//3,x+w,y-1,x+w//2,y+1,x-w//2,y+1)
    d.poly(main,x-w+1,y,x-w+2,y-h//2,x+t-w//3,y-h+1,x+t+w//3,y-h+1,
           x+w//2,y-h//3,x,y-h//3,x-1,y)
    d.poly(face,x-w+1,y-h//3,x+t-w//3,y-h,x+t+w//3,y-h+1,
           x+t,y-h//2,x-w//2,y-h//2)
    d.line(lit,x+t-w//3,y-h,x+t+1,y-h)
    if r>6:
        d.line(face,x+t+2,y-h+2,x+w-3,y-h//3)
        d.line(shade,x-1,y-h//3,x+1,y-h//2,x+2,y-h//2)
        d.box(x-w+1,y,3,1,main)


def tuft(d,x,y,r,c):
    d.box(x,y,r,1,c)
    d.line(c,x,y,x-1,y-r//2)
    d.line(c,x+1,y,x+2,y-r+1)
    d.line(c,x+2,y,x+r,y-r//2)


def bloom(d,x,y,color,tiny):
    d.box(x,y,1,3,p[1])
    d.box(x-1,y+1,2,1,p[2])
    if tiny:
        d.box(x-1,y,2,1,color)
    else:
        d.box(x-1,y,3,1,color)
        d.box(x,y-1,1,3,color)
        d.dot(x,y,a[3] if color==p[11] else 'ffb53a')


def road(s):
    d=Sheet()
    # Broad uninterrupted midtones behind the actors' silhouettes.
    d.box(0,153,W,128,p[6])
    for x in range(W):
        y=round(154+1.5*cos(x/12))+R(-1,1)
        d.box(x,y-2,1,R(2,7),p[5])
        if x%2==0:
            d.box(x,y-3,R(1,3),1,p[7])
    for x in range(0,W,5):
        y=R(152,156)
        tuft(d,x,y,R(2,5),pick((p[5],p[6],p[7])))
        if s<4 and R(0,4)==1:
            bloom(d,x,y-1,pick([p[11],a[6],'ffab3c']),True)
        if s==1:
            for i in range(4):
                h=R(5,13)
                d.line(p[3],x+i,y,x+i+2,y-h)
                d.box(x+i+2,y-h,1,3,p[4])
        if s>=6:
            rock(d,x,155,R(2,4),p[:4])
    for _ in range(135):
        x,y=R(0,W),R(157,202)
        d.box(x,y,R(2,18),1,p[7] if R(0,1) else p[5])
    for x in range(W):
        y=round(172+2*sin(x/30)+2*cos(x/16)+2*sin(x/5))+R(-1,1)
        y2=round(188+1.7*cos(x/27)+1.5*sin(x/10+1)+1.25*sin(x/4))+R(-1,1)
        d.box(x,y-1,1,y2-y+1,mix(p[5],p[8]))
        d.box(x,y,1,y2-y,p[8])
        d.box(x,y2-1,1,R(1,3),p[9])
        if x%4==0:
            d.box(x-4,y+R(-3,1),R(2,11),1,p[8])
            d.box(x-4,y2+R(0,4),R(2,10),1,p[9])
    for i in range(120):
        x,y=R(0,W),R(172,188)
        d.box(x,y,R(2,10) if i%3 else 1,1,p[9] if i%4 else p[10])
        if i%5==0:
            d.box(x,y+1,2,1,p[8])
    if s in (3,4,5):
        for x,y,r in [(163,179,10),(293,191,17),(112,168,9),(357,177,9),(230,164,14)]:
            d.egg(x,y,r,2,mix(a[10],p[8],.4))
            d.box(x-r+3,y-1,r+4,1,mix(a[11],p[8]))
            d.box(x+5,y,4,1,a[11])
    for _ in range(44):
        x,y=R(0,W),pick([R(157,166),R(189,197)])
        tuft(d,x,y,3,p[5])
        d.box(x+1,y-2,2,1,p[7])
        d.box(x-1,y+1,R(2,6),1,p[5])
    return d


def framing(s):
    d=Sheet()
    for x in range(W):
        y=199+round(2.0*sin(x/25)+1.4*sin(x/9))+R(-1,1)
        d.box(x,y,1,82,p[2])
        d.box(x,y,1,R(2,6),p[4] if s==4 else p[3])
        if x%5==0:
            d.box(x,y,3,1,p[4])
            tuft(d,x,y,R(2,4),pick([p[3],p[4]]))
    for i in range(13):
        x=i*44+R(-12,21)
        if s>=6 or i in (0,2,7,10,11,12):
            rock(d,x,204,R(5,11),[p[0],p[1],mix(p[2],a[8]),mix(p[3],a[4])])
    if s in (0,1,2):
        for i in range(24):
            x=R(4,W)
            for j in range(R(2,5)):
                bloom(d,x+R(-11,11),R(197,203),pick([p[11],'fffddc','ffb428']),j>1)
    elif s>=6:
        for x in range(0,W,13):
            d.line(a[10],x-1,206,x+R(-4,4),202,x+4,201)
    for i in range(3):
        for x in range(-8,W+24,10):
            y=219+i*24+int(5*sin(x/29+i)+R(-2,5))
            colors=[p[1],p[2],p[3]] if i==0 else [p[0],p[1],p[2]]
            if s>=6 or R(0,7)==0:
                rock(d,x,y+5,R(9,18),[p[0],*colors])
            else:
                shrub(d,x,y,R(9,18),colors)
            d.box(x-7,y+4,15,45,colors[0])
    return d


# Paired keep palettes. Interior edges are lighter than the shared silhouette.
# Outline, occlusion, dark, shadow, stone, highlight, roof shadow/middle/light,
# metal shadow/light, heraldry dark/light, lantern, emissive.
FORT=[
    '241d38 44334e 80718c b59eac e9d7c8 fff2dc 154685 176fc0 4bc9ef b56234 ffc647 1c4a9b 177ec6 fff7b5 ff952c',
    '20172f 382345 503459 6f4c6d 935e7a c98b87 742040 bd2a46 fa5849 9a3047 ff7747 8a2042 d93446 ffdf7a ff5830',
]
IVORY=['ffeecd','e1b296','a67776']


def dome(d,bad,damage):
    # One wide, curved silhouette and three courses of glazed tiles.
    x,y=38,74
    for j in range(30):
        w=round(2+25*(j/29)**(.80 if bad else .65))
        q=x-w
        d.box(q-2,y+j,2*w+5,1,c[0])
        d.box(q,y+j,2*w+1,1,c[6])
        d.box(q,y+j,int(1.48*w),1,c[7])
        d.box(q+1,y+j,1+w//4,1,c[8])
        if j in (8,17,26):
            d.box(q,y+j,2*w+1,1,c[6])
            d.box(q+2,y+j,3*w//4,1,c[8])
            d.box(q-2,y+j,2,1,c[0])
        elif j>=9:
            shift=0 if j<17 else 4
            for n in range(-16+shift,17,9):
                if abs(n)<w-3:
                    d.dot(x+n,y+j,c[6])
            if j in (10,19):
                d.box(x-6+shift,y+j,4,1,c[8])
    d.box(9,103,59,3,c[0])
    d.box(11,103,55,1,c[10])
    if bad:
        # A little three-pronged finial.
        d.box(x-2,64,5,12,c[0])
        d.box(x-7,66,15,3,c[0])
        for j in (-6,0,6):
            h=56 if j==0 else 59
            d.box(x+j-1,h+3,3,5,c[0])
            d.poly(c[0],x+j,h,x+j-2,h+4,x+j+2,h+4)
        d.box(x,67,1,6,c[10])
    else:
        d.box(x-1,60,3,16,c[0])
        d.box(x,60,1,15,c[10])
        d.egg(x,60,3,3,c[0])
        d.egg(x,60,1,1,c[10])
        d.box(x-4,71,9,5,c[0])
        d.box(x-3,72,7,3,c[9])
        d.box(x-2,72,4,2,c[10])
        d.dot(x-2,72,c[13])
    if damage==2:
        # Take a bite out of the right-hand slope, revealing split roof timbers.
        d.poly((0,0,0,0),44,77,78,77,78,111,47,111,48,105,44,99,47,93,43,90,46,85)
        d.line(c[0],43,78,46,85,43,90,47,93,44,99,48,105,48,111)
        d.poly(c[0],50,119,43,100,52,93,54,97,50,101,54,107,61,100,64,105,57,112,60,119)
        d.poly('804034',51,117,45,101,51,95,52,97,48,101,55,115)
        d.line('bc653a',51,97,46,101,52,113)
        d.line('bb5b31',61,104,55,110,57,115)


def horn(d,x,y,sign):
    def shape(color,*pairs):
        path=[]
        for u,v in pairs:
            path.extend((x+u*sign,y+v))
        d.poly(color,*path)
    shape(c[0],(0,0),(8,3),(14,1),(18,-5),(18,-12),(14,-19),(4,-27),
          (1,-27),(5,-19),(6,-13),(4,-10),(-3,-9),(-4,-3))
    shape(IVORY[2],(0,-2),(8,1),(13,-1),(16,-6),(16,-12),(12,-18),(5,-24),
          (8,-16),(8,-12),(5,-8),(-2,-7),(-2,-4))
    shape(IVORY[1],(1,-3),(7,-1),(13,-3),(15,-8),(14,-13),(5,-24),
          (8,-16),(8,-12),(5,-8),(-2,-7))
    shape(IVORY[0],(0,-6),(10,-4),(13,-8),(13,-15),(5,-24),
          (8,-16),(8,-12),(5,-8))
    d.box(x+3*sign,y-7,2,2,'fffadd')


def wall(d,bad):
    # Slight batter towards the foot. The upper keep sits behind both corners.
    d.poly(c[0],0,166,6,132,8,110,17,100,60,100,68,110,71,132,77,168,77,179,0,179)
    d.poly(c[2],2,166,8,132,9,111,17,102,59,102,66,112,69,132,75,168,75,177,2,177)
    d.poly(c[3],3,165,8,132,10,112,17,102,58,102,63,112,66,130,70,167,66,176,3,176)
    d.poly(c[4] if not bad else c[3],3,164,9,131,11,112,17,104,56,104,59,147,64,169,6,171)
    if not bad:
        d.poly(c[5],5,160,11,129,40,124,45,137,26,155,25,166,11,166)
    d.box(3,167,68,2,c[2])
    d.box(2,171,73,6,c[3] if bad else c[4])
    for x in range(10,69,11):
        d.box(x,171,1,6,c[2])
        d.box(x+1,171,6,1,c[4] if bad else c[5])
    for x,y in [(10,157),(6,159),(13,146),(28,131),(61,147),(66,144)]:
        d.box(x,y,5,2,c[3] if not bad else c[2])
        d.box(x,y,4,1,c[4])
    if bad:
        d.box(16,102,45,23,c[0])
        d.box(18,104,41,19,c[2])
        d.box(21,104,32,18,c[3])
        for pos in (28,49):
            arch(d,pos,112,5,118,c[0])
            arch(d,pos,112,3,117,c[14])
            d.box(pos-2,112,3,6,c[13])
            d.box(pos-1,111,2,2,'fffaaf')
    else:
        for pos in (17,63):
            d.box(pos-2,129,5,13,c[3])
            d.box(pos-1,130,3,11,c[1])
            d.box(pos-5,134,11,3,c[1])
            d.box(pos,131,1,8,c[0])


def merlons(d,x,y,count,damage):
    w=count*11-2
    d.box(x,y+2,w,11,c[0])
    d.box(x+2,y+13,w-4,2,c[2])
    d.box(x+1,y+4,w-2,7,c[3])
    d.box(x+2,y+4,w-4,5,c[4])
    d.box(x+3,y+4,w-8,2,c[5])
    for i in range(count):
        u=x+i*11
        if i==count-1 and damage:
            d.box(u+1,y+2,8,5,c[2])
            d.line(c[0],u,y+3,u+3,y+7,u+8,y+7)
            continue
        d.box(u+1,y-4,8,10,c[0])
        d.box(u+2,y-5,6,1,c[0])
        d.box(u+2,y-3,6,10,c[4])
        d.box(u+2,y-3,5,2,c[5])
        d.box(u+2,y-3,1,9,c[5])
        d.box(u+7,y-2,1,7,c[3])


def crest(d,x,y,bad):
    star='fff5c0' if not bad else 'ffcf76'
    if bad:
        for sign in (-1,1):
            d.line(star,x+3*sign,y+1,x+5*sign,y-1,x+5*sign,y-4)
            d.box(x-1+4*sign,y-1,2,2,star)
        d.box(x-3,y,7,4,star)
        d.box(x-2,y-1,5,6,star)
        d.box(x-1,y+5,1,2,star)
        d.box(x+1,y+5,1,2,star)
        d.box(x-2,y+1,2,2,c[11])
        d.box(x+1,y+1,2,2,c[11])
        d.dot(x,y+4,c[11])
    else:
        d.poly(star,x-2,y-2,x,y-6,x+2,y-2,x,y+6)
        d.box(x-4,y,9,2,star)
        d.box(x-5,y-1,3,2,star)
        d.box(x+3,y-1,3,2,star)
        d.box(x-2,y+3,5,1,star)
        d.box(x,y-1,1,2,c[10])


def standard(d,x,y,bad,torn):
    tail=4 if torn else 0
    d.poly(c[0],x-10,y,x+10,y,x+10,y+21-tail,x+1,y+17,x-10,y+22)
    d.poly(c[11],x-8,y,x+8,y,x+8,y+19-tail,x,y+15,x-8,y+19)
    d.poly(c[12],x-7,y,x+6,y,x+6,y+17-tail,x,y+14,x-7,y+17)
    d.box(x-7,y,1,14,c[10])
    d.box(x-12,y-2,25,4,c[0])
    d.box(x-9,y-1,19,1,c[9])
    for pos in [x-12,x+8]:
        d.box(pos,y-3,5,5,c[0])
        d.box(pos+1,y-2,3,3,c[9])
        d.box(pos+1,y-2,2,2,c[10])
    crest(d,x,y+8,bad)
    if torn:
        d.poly(c[0],x-1,y+17,x+2,y+11,x+6,y+18,x+8,y+12,x+9,y+18)
        d.box(x-5,y+16,1,4,c[0])


def arch(d,x,y,r,bottom,color):
    d.egg(x,y,r,r,color)
    d.box(x-r,y,2*r+1,bottom-y+1,color)


def gate(d,bad):
    x,y=47,157
    arch(d,x,y,18,179,c[1])
    arch(d,x,y,16,178,c[5] if not bad else c[4])
    arch(d,x,y,14,178,c[4] if not bad else c[2])
    for degrees in range(0,181,22):
        vx=cos(degrees*pi/180)
        vy=-sin(degrees*pi/180)
        d.line(c[2],x+round(vx*12),y+round(vy*12),x+round(vx*16),y+round(vy*16))
    arch(d,x,y,12,178,c[1])
    arch(d,x,y+1,11,178,c[0])
    d.box(x-10,173,21,5,c[6] if bad else c[2])
    d.box(x-10,176,21,2,c[3])
    if bad:
        for j in range(18):
            d.box(37,176-j,21,1,mix(c[0],c[7],(17-j)*.05))
        d.box(37,174,21,3,c[14])
    for xx in range(-8,10,4):
        offset=4 if abs(xx)==8 else 0
        d.box(x+xx-1,146+offset,2,11-offset,c[9])
        d.box(x+xx-1,147+offset,1,8-offset,c[10] if bad else c[4])
        d.dot(x+xx-1,157,c[9])
    d.box(37,152,21,2,c[9])
    d.box(37,152,21,1,c[10] if bad else c[4])
    d.box(44,138,7,7,c[1])
    d.box(45,139,5,5,c[9])
    d.box(46,139,3,4,c[10])
    d.box(47,139,1,2,c[13])
    for pos in [26,68]:
        d.box(pos-1,152,3,10,c[1])
        d.box(pos-3,151,7,4,c[0])
        d.box(pos-3,151,7,1,c[10])
        d.box(pos-2,152,5,1,c[9])
    for pos in [29,60]:
        d.box(pos,170,6,9,c[1])
        d.box(pos+1,171,4,7,c[3])
        d.box(pos+1,171,3,6,c[4])
        d.box(pos+1,171,3,1,c[5])


def fault(d,*coords):
    d.line(c[5],*[n+(1 if i%2 else 0) for i,n in enumerate(coords)])
    d.line(c[1],*[n+(1 if i%2==0 else 0) for i,n in enumerate(coords)])
    d.line(c[0],*coords)


def fort(bad,damage=0):
    d=Sheet(80,184)
    wall(d,bad)
    dome(d,bad,damage)
    if bad:
        horn(d,21,106,-1)
        if damage<2:
            horn(d,56,106,1)
        merlons(d,1,115,2,False)
        merlons(d,55,115,2,damage)
    else:
        merlons(d,1,109,7,damage)
        d.box(10,105,57,2,c[2])
        for i in range(1,6):
            d.box(2+i*11,104,8,2,c[0])
            d.box(3+i*11,105,6,2,c[5])
    standard(d,37,121 if bad else 116,bad,damage==2)
    gate(d,bad)
    if not bad:
        for x,y,r in [(6,174,7),(14,173,6),(21,176,4),(73,176,4)]:
            shrub(d,x,y,r,['283e4e','559159','bdd64d'])
    else:
        for x in [6,13,20]:
            rock(d,x,178,R(4,7),c[1:5],1)
    if damage:
        fault(d,72,128,66,132,66,139,60,142,61,145,57,149)
        fault(d,66,139,70,142)
        for x in [58,65,71,75]:
            rock(d,x,179,R(3,6),c[1:5],1)
    if damage==2:
        fault(d,4,139,11,145,9,147,14,153,16,162,24,169)
        fault(d,14,153,10,157)
        fault(d,18,122,25,127,23,131)
        # Broken battlements, exposed beams and char.
        d.poly(c[0],43,104,53,111,54,104,62,114,74,110,71,123,62,121,56,116,49,115)
        d.poly('773431',45,105,51,109,54,113,55,111,64,117,57,115,50,114)
        d.line('b95c2c',64,116,57,113,54,108)
        for x in (4,11,24,30):
            rock(d,x,178,R(4,7),c[:4])
    return d


def strike():
    d=Sheet(80,184)
    white='ffe7a8'
    arch(d,47,157,18,178,white)
    arch(d,47,157,12,178,(0,0,0,0))
    d.box(44,138,7,6,white)
    d.box(37,152,21,1,white)
    d.box(37,178,21,1,white)
    for pos in [26,68]:
        d.box(pos-3,151,7,1,white)
    return d


def windows(bad):
    glow=Sheet(80,184)
    for x,y in ([(28,113),(49,113)] if bad else [(17,135),(63,135)]):
        light(glow,x,y,14,c[14],153)
        glow.box(x,y-1,1,3,c[13])
    for x in [26,68]:
        light(glow,x,149,19,c[14],127)
    return glow


def rubble(bad):
    d=Sheet(80,184)
    for x,y,r in [(27,173,18),(43,159,14),(56,173,13),(14,175,12)]:
        rock(d,x,y,r,c[:4],2)
    if bad:
        horn(d,22,165,-1)
    for i in range(17):
        x=R(7,71)
        y=round(168+.18*abs(x-37)+R(-5,4))
        rock(d,x,y,R(4,9),c[1:5],1)
    d.poly(c[0],33,161,43,120,47,120,38,163)
    d.line('995536',35,160,45,121)
    d.egg(45,120,3,3,c[0])
    d.egg(45,120,1,1,c[10])
    d.poly(c[0],46,121,67,125,65,147,60,143,56,147,54,141,42,145)
    d.poly(c[12],46,123,65,127,63,144,60,141,56,145,54,139,44,143)
    crest(d,55,133,bad)
    for i in range(15):
        rock(d,R(6,73),R(175,180),R(3,7),c[1:5])
    return d


def pennant(t):
    d=Sheet(30,16)
    for x in range(29):
        dy=round((1.8+sin(x/9))*sin(x/4-t)+sin(t)) if x>1 else 0
        y=4+dy
        h=10-max(0,x-21)
        if x>19:
            y+=round((10-h)*.34)
        d.box(x,y,1,h,c[6])
        d.box(x,y,1,h-1,c[12] if sin(x/4-t)<.5 else c[11])
        if x<17 or x%3:
            d.dot(x,y,c[10])
        if x<19:
            d.dot(x,y+h-2,c[9])
        if abs(x-7)+1<=4:
            radius=max(0,3-abs(x-7)*2)
            d.box(x,y+4-radius,1,1+2*radius,c[13])
    return d


def flame(frame):
    d=Sheet(14,20)
    r=R(1,3)
    d.egg(7,16,3,3,c[14])
    d.poly(c[14],4,15,6,11,7+r,8,8+r,16)
    d.poly(c[10],5,16,8,10,9,16)
    d.egg(7,16,2,2,c[13])
    d.box(7+r,8-frame%6,1,2,c[10])
    return d


def vane(frame, s):
    d=Sheet(40,40)
    ox=oy=20
    for i in range(4):
        t=frame*tau/(4*24)+i*pi/2
        u,v=cos(t),sin(t)
        def point(x,y):
            return (ox+round(x*u-y*v),oy+round(y*u+x*v))
        border='80556a' if s==0 else '984b4a'
        linen='fff7da' if s==0 else 'ffde8a'
        d.poly(border,*point(2,-1),*point(15,-1),*point(15,3),*point(5,3))
        d.poly(linen,*point(5,0),*point(14,0),*point(14,2),*point(5,2))
        d.line(border,*point(0,0),*point(16,0))
        for j in [6,10,13]:
            d.dot(*point(j,1),mix(border,linen,.7))
    d.egg(ox,oy,2,2,border)
    d.dot(ox,oy,linen)
    return d


def keep_atlas():
    global c
    atlas=Sheet(512,528)
    for i in (0,1):
        rng.seed(12571+i)
        c=FORT[i].split()
        # Left art created in right-facing coordinates. Right art mirrored
        # once here, preserving integer sampling during the match.
        for j,d in enumerate([fort(i),fort(i,1),fort(i,2),rubble(i),strike(),windows(i)]):
            if i:
                d.im=d.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            atlas.paste(d,432 if j==5 else j*80,i*184)
        for j in range(12):
            flag=pennant(j*tau/12)
            if i:
                flag.im=flag.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            atlas.paste(flag,320+30*(j%6),i*184+(j//6)*16)
            atlas.paste(flame(j),320+j*14,i*184+33)
        # 24 angles cover one quarter rotation.
        for j in range(24):
            atlas.paste(vane(j,i),(j%12)*40,368+i*80+(j//12)*40)
    glow=Sheet(32,32)
    glow.halo(16,16,15,'ffab41',170)
    atlas.paste(glow,400,54)
    return atlas


# Source y, height and packed y. Keep these coordinates in sync with land.gd.
STACK=[(0,132,0),(6,125,132),(0,158,257),(74,94,415),(138,80,509),(185,95,589)]


def world(i):
    global a,p,stage
    stage=i
    rng.seed(2907+i*122)
    a=AIR[i].split()
    p=EARTH[i].split()
    return [fn(i) for fn in (sky,vapor,peaks,middle,road,framing)]


def atlas_set():
    for i in range(8):
        atlas=Sheet(512,684)
        for d,(y,h,pos) in zip(world(i),STACK):
            atlas.im.paste(d.im.crop((0,y,512,y+h)),(0,pos))
        yield 'field_'+str(i), atlas
    yield 'forts',keep_atlas()


def preview(i):
    # Native in-memory compositing proof. No other art or input image is used.
    out=Image.new('RGBA',(480,270))
    props=keep_atlas().im
    def sprite(x,y,sx,sy,w,h):
        out.alpha_composite(props.crop((sx,sy,sx+w,sy+h)),(x,y))
    for j,(layer,(y,h,sy)) in enumerate(zip(world(i),STACK)):
        out.alpha_composite(layer.im.crop((16,y,496,y+h)),(0,y))
        if j==3 and i<2:
            sprite((289 if i==0 else 140)-36,90,0,408+i*80,40,40)
        if j==4:
            for z in (0,1):
                sprite(400*z,0,0,184*z,80,184)
                if z==0:
                    sprite(39,58,320,0,30,16)
                for u in (26,68):
                    x=479-u if z else u
                    sprite(x-7,133,320,184*z+33,14,20)
                    sprite(x-16,132,400,54,32,32)
    return out


def check(name,atlas):
    with Image.open(OUT / (name+'.png')) as saved:
        assert saved.size==atlas.im.size and saved.tobytes()==atlas.im.tobytes(), name+' has changed'
    if name=='forts':
        for side in range(2):
            y=side*184
            states=[atlas.im.crop((x,y,x+80,y+184)) for x in (0,80,160,240)]
            assert len({s.tobytes() for s in states})==4
            assert all(s.getbbox()[1]<=74 for s in states[:3])
            assert states[3].getbbox()[1]>100
            assert atlas.im.crop((320,y+136,400,y+184)).getbbox() is not None
        return
    # Full coverage even at both extremes of the continuous parallax range.
    # Test without clouds, which can move anywhere across the sky.
    for pan in range(-12,13):
        view=Image.new('RGBA',(480,270))
        for shift,(y,h,off) in zip((0,None,4,8,0,12),STACK):
            if shift is not None:
                x=16+round(pan*shift/12)
                view.alpha_composite(atlas.im.crop((x,off,x+480,off+h)),(0,y))
        assert view.getchannel('A').getextrema()==(255,255), (name,pan,'gap between layers')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true',help='Verify saved atlases without writing.')
    mode.add_argument('--proof',action='store_true',help='Also render a static contact sheet.')
    args=parser.parse_args()
    if not args.check:
        OUT.mkdir(parents=True,exist_ok=True)
    for name,atlas in atlas_set():
        if args.check:
            check(name,atlas)
        else:
            atlas.save(name)
    if args.proof:
        proof=Sheet(960,832)
        for i in range(8):
            proof.im.paste(preview(i).crop((0,0,480,208)),((i%2)*480,(i//2)*208))
        (OUT/'proof').mkdir(exist_ok=True)
        (OUT/'proof'/'.gdignore').touch()
        proof.save('proof/worlds-07')
    print('8 fields + 2 keeps x 4 damage states verified.' if args.check else '9 atlases rendered.')
