"""Wind Court. Eight 480px vistas, painted on the same integer strips as the mainland.
The 16px apron is part of the landscape. All moving parts have separate cels in skyline.py.
"""
from argparse import ArgumentParser
from math import sin, cos, pi, tau, sqrt
import landscape as l
import coasts
from landscape import Sheet, R, pick, mix, shrub, STACK

# Zenith, low sky, horizon, cloud top, body and shade, light source, near/mid/far.
SKIES=[
    '1289c9 42d1e2 bdfdea fffad4 adeded 65c4dc fffdd5 387ca8 5aaabb 7acddb',
    '2d81d1 64bee8 fff3be ffffdf ffe5b8 f1bb90 ffffca 7f84aa 809ac1 a2c4df',
    '594680 a688ce f2c3d3 ffe5cf e9c0e0 bf9fd9 fff7d3 70609b 9986c3 bda2d8',
    'db689c ff9b9e fff2be fff1d4 f9c9cf c79bcc fff5c4 696296 a185b7 c597ba',
    '1c1349 3b2990 8464ad e6ada6 a785cc 7057a1 ffebb8 352262 5d4798 7055af',
    '102447 23568c 4b96af 6096b8 386b9d 263f74 99eeed 162950 21517d 4175a2',
    '3d1836 9d2840 f47838 ff9340 df4a30 982843 ff6030 682039 9d243a df4833',
    '1948c7 489bfa ffdfdc fffbd6 ffc8c7 eba5cd fff8d1 566bc4 7799e5 acbdf8',
]
SUN=[(345,60,16),(122,52,13),(240,76,0),(326,65,23),
     (310,57,11),(227,62,0),(240,74,43),(240,72,0)]
SKIES=[s.split() for s in SKIES]
PAVING=[
    '553444 914c37 b76d41 db975a eeb570 ffde92',
    '6f3835 a5632a ce943f eebf62 ffde79 fff5a5',
    '332449 584274 9074a1 b796b5 e7c4ce fff2d5',
    '463457 775279 c78498 f2b1ac ffd9bd fff2c5',
    '2d153e 5d1b47 8b2552 b63659 d95055 ffca55',
    '101931 172955 2a4871 48608d 617ea3 98bada',
    '381731 71203a 943139 b74938 dc682f ffaf40',
    '494087 75599a 9e8eca d7c0d9 f9e5d5 fffacb',
]
PAVING=[s.split() for s in PAVING]
IVORY='fff8df'
GOLD='ffc448'
INK='292039'
ICE='99deff'
CARMINE='be2a43'
MILK='ffedbf'
BROWN='713445'
BRASS=('83333e','c66434','ffb338','fff788')
JADE=('174851','256c54','389c51','a7d442')
ROSE=('972657','d94971','ff8fa4','ffdbbf')
WHEAT=('97452d','cb6926','f9aa22','ffdf52','fffaba')
ROCK=('413e7c','6a6dad','948ecd','c3c2ec')
CLOUD=('b667b2','efa0c9','ffd7cd','ffffdb')
# In atlas pixels, before subtracting the gutter. Used again to align the vanes.
MILLS=[(103,86,16),(395,72,18),(263,72,39)]


def stamp(d,x,y,art,col,flip=False,scale=1):
    for j,row in enumerate(art.split()):
        if flip: row=row[::-1]
        for k,v in enumerate(row):
            if v!='.': d.box(x+k*scale,y+j*scale,scale,scale,col[v])


def diamond(d,x,y,r,c):
    d.poly(c,x,y-r,x+r,y,x,y+r,x-r,y)


def bank(d,y,r,tones,curve=0,edge=156):
    """Overlapping cloud banks with upward hooks and a few flat-bottom vapour streaks."""
    high,mid,low=tones
    lobes=[]
    x=-r
    while x<512+r:
        z=R(max(3,r//2),r*3//2)
        base=y+R(-r//3,r//4)-round(curve*((x-256)/256)**2)
        lobes.append((x,base,z))
        x+=z+R(1,z//2)
    for delta,c in ((0,high),(2,mid),(max(3,r//2),low)):
        for x,k,z in lobes:
            d.egg(x,k+delta,z+2,z,c)
            d.box(x-z-1,k+delta,2*z+3,max(1,edge-k-delta),c)
            d.egg(x-z,k+delta+z//4,z//2,z//2,c)
    for x,k,z in lobes:
        if z>9:
            d.egg(x+z//3,k+2,z//2,z//3,mid)
            d.egg(x+z//3+1,k+4,z//2-1,z//3,low)
        d.box(x-z,k+z//2,z,1,mid)


def atmosphere(i):
    sky,fluff=Sheet(),Sheet()
    a=SKIES[i]
    l.a=a
    # The shared blossom and shrub brushes read the mainland foliage palette.
    l.p=list(JADE)+[IVORY]*7+[ROSE[2]]
    for y in range(0,133,4):
        c=mix(a[0],a[1],y/80) if y<80 else mix(a[1],a[2],(y-80)/52)
        sky.box(0,y,512,4,c)
        for _ in range(3):
            sky.box(R(0,512),y-1,R(8,35),1,c)
    x,y,r=SUN[i]
    x+=16
    if r>0:
        if i==6:
            for h in (10,5,2): sky.egg(x,y,r+h,r+h,mix(a[6],a[1],h/14))
        sky.egg(x,y,r,r,a[6])
        if i==4: sky.egg(x+4,y-4,10,10,a[1])
        if i==3:
            for j in [2,7,16,19]: sky.box(x-29,j+y,56,1,a[2])
        if i==6:
            for j in range(-r,r):
                z=round(sqrt(r*r-j*j))
                sky.box(x-z,y+j,2*z+1,1,mix('ed3744','ffbe36',int((j+r)/6)*3/r))
    if i in (2,4,5,7):
        for k in range(48):
            x,y=R(0,512),R(16,88)
            if k%11==0 and i!=5:
                sky.box(x-1,y,3,1,a[3])
                sky.box(x,y-2,1,5,a[3])
            else: sky.dot(x,y,a[4])
    if i in (4,6):
        for k in range(37):
            x,y=R(0,512),R(34,97)
            fluff.box(x,y,R(4,29),1,pick(a[4:6]))
    else:
        for j in range(5 if i!=5 else 9):
            l.cloud(fluff,j*104+R(0,43),R(54,99),R(6,16))
        if i==5:
            for j in range(-1,17):
                x,y=j*32,R(15,29)
                for off,c in ((3,'396591'),(0,'182951')):
                    for n in range(-1,2): fluff.egg(x+12*n,y+off-10,17,17-n*4,c)
    return sky,fluff


def causeway(d,x,y,end,span,shade,light,high):
    for j in range(x,end,span):
        h=span//2
        d.box(j-3,y,7,high,shade)
        d.box(j-2,y,3,high,light)
        d.box(j-6,y+6,13,3,light)
        for u in range(1,span):
            v=h-round(sqrt(h*h-(u-h)**2))
            d.box(j+u,y,1,6+v,shade)
            d.box(j+u,y,1,4+v,light)
    d.box(x,y,end-x,2,shade)
    d.box(x,y,end-x,1,light)


def island(d,x,y,r,p,green=True):
    for j in range(-r,r+1):
        h=round((r-abs(j))*.76)+R(2,4)
        d.box(x+j,y,1,h,p[1 if j<0 else 0])
    for j in range(-r+2,r-2,4):
        h=round((r-abs(j))*R(34,71)/100)+R(1,4)
        d.poly(p[2 if j<0 else 1],x+j,y,x+j+2,y,x+j+(3 if j<0 else -1),y+h)
        if j<0: d.box(x+j,y,1,h//2,p[3])
    d.egg(x,y-1,r+2,max(2,r//9),p[2])
    d.box(x-r,y-2,r*2,2,p[3])
    if green:
        for j in range(-r,r,3):
            d.egg(x+j,y-2,4,R(2,4),JADE[2])
            d.dot(x+j,y-4,JADE[3])
            if R(0,3)==0:
                t=R(3,r//2+2)
                d.box(x+j,y,2,t,JADE[1])
                d.box(x+j-1,y+2,1,t-1,JADE[2])
                d.box(x+j+1,y+t-3,2,1,JADE[2])


def pennants(d,x,y,x2,y2,sag,c=INK):
    prev=None
    for xx in range(x,x2):
        v=(xx-x)/(x2-x)
        k=y+round((y2-y)*v+4*v*(1-v)*sag)
        if prev: d.line(c,xx-1,prev,xx,k)
        if (xx-x)%10==4 and xx+4<x2:
            col=pick([GOLD,CARMINE,IVORY,'4774d0'])
            d.poly(col,xx-2,k+1,xx+3,k+1,xx,k+7)
            d.dot(xx,k+2,IVORY)
        prev=k

def dock(d,m,i):
    a=SKIES[i]
    for x in range(0,540,34):
        y=R(85,121)
        d.egg(x,y+25,35,25,a[9])
        d.egg(x+1,y+31,28,21,a[8])
    causeway(d,79,109,440,21,a[7],a[8],38)
    bank(d,129,11,a[3:6])
    for x,y,r in ((61,78,28),(166,106,17),(337,112,13),(406,90,25),(489,72,17)):
        island(d,x,y,r,('384988','687cb4','b48988','ffcf92'))
        for j in range(4):
            u=x+R(-r+5,r-5)
            h=R(8,18)
            w=R(4,7)
            d.box(u-w,y-h-3,2*w,h,BROWN)
            d.box(u-w+1,y-h-3,2*w-3,h-1,'ffc78d')
            d.box(u-w+1,y-h-3,w,h-1,MILK)
            d.poly(CARMINE,u-w-2,y-h-4,u,y-h-4-w,u+w+1,y-h-4)
            d.line('ff6b34',u-w-1,y-h-4,u,y-h-4-w)
            d.box(u-2,y-h,2,3,INK)
            d.box(u+2,y-h,2,3,INK)
        u=x
        d.box(u,y-32,1,11,BROWN)
        d.poly(CARMINE,u+1,y-32,u+12,y-29,u+1,y-27)
    bank(m,151,9,('fffee3','b1edf1','77d7d9'),12)
    for x in (11,110,402,501):
        m.box(x,104,3,48,BROWN)
        m.box(x,104,1,48,'ffca6b')
        diamond(m,x+1,103,3,BROWN)
        diamond(m,x+1,103,2,GOLD)
    for x in (11,402): pennants(m,x,106,x+99,106,17,BROWN)
    for x in (0,76,422,448):
        for j in range(3):
            u=x+j*19
            m.box(u,135,18,17,BROWN)
            m.box(u+1,136,16,15,'e99645')
            m.box(u+3,138,12,11,'995037')
            m.line('efad61',u+2,148,u+14,138)
            m.line('efad61',u+2,149,u+15,139)
            m.box(u+2,136,14,1,'ffe170')


def stalk(d,x,y,h,lean):
    d.line(WHEAT[0],x,y,x+lean,y-h)
    for j in range(1,h//3):
        u=x+round(lean*j*3/h)
        for s in (-1,1):
            d.line(WHEAT[1],u,y-j*3,u+3*s,y-j*3-2)
            d.line(WHEAT[3],u,y-j*3-1,u+3*s,y-j*3-3)
    d.box(x+lean,y-h,1,3,WHEAT[-1])


def windmill(d,x,y,r):
    q=r//3
    base=y+r
    for j in range(-r-r//3,r+r//3,4):
        # Slatted golden island cinched around its waist.
        u=x+j
        v=base+round((j/r)**2*r*.092)
        end=x+round(.43*j)
        d.poly(WHEAT[0],u-3,v-1,u+3,v-1,end+2,base+q+3,end-3,base+q+3)
        d.line(WHEAT[2],u-2,v,u+1,v,end,base+q+2)
        d.line(WHEAT[3],u,v,end-1,base+q)
        d.egg(u,v-2,3,3,WHEAT[2])
        d.box(u-1,v-5,2,3,WHEAT[4])
    if r>20:
        d.poly(WHEAT[1],x-r-10,base+2,x+r+10,base+2,x+r//2,base+q+3,x-r//2,base+q+3)
        for j in range(-6,7):
            u=x+8*j
            t=x+3*j
            d.poly(WHEAT[3 if j<=2 else 2],u-3,base,u+3,base,t+1,base+q,t-2,base+q)
            d.line(WHEAT[4 if j<0 else 3],u-3,base+1,t-2,base+q)
    d.box(x-2*q,base+q,4*q+1,3,BROWN)
    d.box(x-2*q,base+q+1,4*q+1,1,CARMINE)
    for j in range(max(1,r//2)):
        u=x+R(-r,r)
        d.egg(u,base-R(3,7),4,3,WHEAT[3])
        d.box(u,base-8,1,3,WHEAT[4])
    if r>20:
        for s in (-1,1):
            for j in range(3): stalk(d,x+s*(r-j*6),base-3,R(12,25),s*6)
    o=q+2
    for dx,color in ((1,INK),(0,'c47962')):
        d.poly(color,x-q-dx,y-2,x+q+dx,y-2,x+o+dx,base-4+dx,x-o-dx,base-4+dx)
    d.poly(MILK,x-q,y-2,x+q//2,y-2,x+q//2+1,base-4,x-o,base-4)
    d.poly(IVORY,x-q+1,y-2,x-q//2,y-2,x-q//2,base-4,x-o+1,base-4)
    d.egg(x,y+q,max(1,r//13),max(2,r//9),BROWN)
    d.box(x-r//8,base-r//3-3,r//4+1,r//3,BROWN)
    d.box(x-r//8,base-r//3-3,1,r//3,'e0764b')
    d.egg(x,y-2,o,q+1,BROWN)
    d.egg(x-1,y-2,o-2,q,CARMINE)
    d.egg(x-o//3,y-q+2,max(2,q//2),max(1,q//4),'ff7444')
    d.box(x-o-2,y,2*o+5,3,INK)
    d.box(x-o-1,y,2*o+3,1,'ffca6b')


def grain(d,m,i):
    a=SKIES[i]
    for r,color,h in [(36,a[9],85),(24,a[8],110)]:
        for x in range(0,565,r):
            top=h+R(-19,13)
            d.poly(color,x-r,137,x-6,top+3,x+2,top,x+r+16,137)
            d.poly(mix(color,a[3],.25),x-r,136,x-6,top+3,x+2,top,x,top+11,x-3,top+9)
    for x in range(-25,550,65):
        for j,c in enumerate(['f8d285','fddc83','dd9644','ffc944']):
            d.egg(x,157+j*6,65,52-R(0,8),c)
    for x in (20,32,43,89,142,148,393,417,450,487):
        h=R(16,39)
        d.egg(x,122-h//2,4,h//2,'246970')
        d.egg(x-2,122-h//2-2,2,h//2,'4c9b69')
    for u,v,r in MILLS: windmill(d,u,v,r)
    for x in range(-10,540,42):
        k=R(5,16)
        m.egg(x,151,28,k,'e79440')
        m.egg(x-2,151,24,k-4,'f7bd42')
    for x in (41,102,147,359,421,465):
        r=R(8,14)
        m.egg(x,151,r,r+6,WHEAT[0])
        m.egg(x-1,151,r-1,r+5,WHEAT[2])
        m.egg(x-3,148,r//2,r+1,WHEAT[3])
        m.box(x-r,142,2*r,2,WHEAT[1])
    for j in range(124):
        x=R(-5,513)
        stalk(m,x,153,R(6,16),-2)

HORSE="""
.........#..#....
........##.#w#...
.......#wa##ww#..
......#wbbbbbww#.
.....#wbbwbabbw#.
....#wbba#aabbww#
...#wbaaaabbabww#
..#wbaaabaaabbbww#
.#wbaaaabaababbb#
.#aaabb#baabbaab#
..####.#aaabbbab#
.......#aaabbabb#
......#aaabbaaab#
.....#aaabbbbaab#
....#aaabbbbaaab#
...#aaabbbbaaabb#
...#aabbbbaaaabb#
..#aabbbbaaabbba#
..#abbbbbaabbbba#
..###############
"""
NIGHT={'#':'3b2758','w':'ffcd72','a':'54386e','b':'765784'}
PAWN={'#':'785893','w':'fffade','a':'ffd4a4','b':'ffedc5'}


def pedestal(d,x,y,r,p):
    for j,(u,h,c) in enumerate(((3,4,'#'),(1,3,'a'),(0,1,'w'),(2,2,'a'))):
        d.box(x-r-u,y+j*2,2*(r+u)+1,h,p[c])
        d.box(x-r-u,y+j*2,2,1,p['w'])


def pawn(d,x,y,r,p,crown=False):
    d.poly(p['#'],x-r,y,x-r//2,y-r*2,x+r//2,y-2*r,x+r,y)
    d.poly(p['a'],x-r+2,y,x-r//2+1,y-r*2,x+r//2-1,y-2*r,x+r-1,y)
    d.poly(p['b'],x-r+3,y,x-r//2+1,y-r*2,x,y-r*2,x+2,y)
    if crown:
        d.box(x-r,y-2*r-4,r*2+1,4,p['#'])
        d.box(x-r+1,y-2*r-3,r*2-1,2,p['w'])
        a=y-2*r-4
        for s in (-1,1):
            d.poly('643052',x,a,x+s*12,a,x+s*19,a-15,x+s*7,a-9,x,a-20)
            d.poly('e79032',x,a-1,x+s*11,a-1,x+s*17,a-13,x+s*7,a-7,x,a-18)
            d.poly('ffe063',x,a-4,x+s*8,a-2,x+s*16,a-12,x+s*7,a-7,x,a-18)
            d.egg(x+s*18,a-14,2,2,BRASS[0])
            d.egg(x+s*18,a-15,2,2,BRASS[-1])
        diamond(d,x,a-8,6,BROWN)
        diamond(d,x,a-9,5,ICE)
        diamond(d,x,a-8,3,'438aff')
        d.box(x-2,a-11,2,2,IVORY)
        diamond(d,x,a-20,3,GOLD)
    else:
        d.egg(x,y-2*r-3,r+1,r+2,p['#'])
        d.egg(x,y-2*r-4,r,r+1,p['a'])
        d.egg(x-2,y-2*r-5,r-2,r-2,p['b'])
        d.egg(x-3,y-2*r-6,2,2,p['w'])
    pedestal(d,x,y,r,p)


def checker(d,x,y,width,h,c,col,lines=4):
    for row in range(lines):
        y0=y+round(h*(row/lines)**1.55)
        y1=y+round(h*((row+1)/lines)**1.55)
        w0=width+(y0-y)*.47
        w1=width+(y1-y)*.47
        for j in range(-c,c):
            d.poly(col[(row+j)%2],x+round(j*w0),y0,x+round((j+1)*w0),y0,
                   x+round((j+1)*w1),y1,x+round(j*w1),y1)


def board(d,m,i):
    a=SKIES[i]
    causeway(d,6,86,501,31,a[8],a[9],68)
    for x,y in [(74,44),(140,68),(191,49),(327,60),(422,54)]:
        island(d,x,y,14,('706493','a388bf','ffdfcc','fff7cc'),False)
        d.poly('725583',x-8,y-4,x-5,y-16,x+5,y-16,x+8,y-4)
        d.poly(MILK,x-7,y-5,x-4,y-16,x+2,y-16,x+4,y-5)
        d.box(x-8,y-6,17,3,IVORY)
        d.box(x-9,y-20,19,5,'725583')
        d.box(x-9,y-20,19,3,MILK)
        for j in (-7,0,7):
            d.box(x+j-2,y-25,5,6,IVORY)
            d.box(x+j+2,y-25,1,6,'725583')
    bank(d,120,12,a[3:6])
    for j in (-1,1):
        x=256+j*64
        d.box(x-1,67,3,56,NIGHT['#'])
        diamond(d,x,67,4,NIGHT['#'])
        diamond(d,x,67,2,GOLD)
        for k in range(5):
            for z in range(3):
                d.box(x-8+z*6,73+k*6,6,6,IVORY if (z+k)%2 else NIGHT['a'])
        d.box(x-11,71,24,2,NIGHT['#'])
        d.box(x-8,103,18,1,GOLD)
        d.poly(NIGHT['a'],x-8,104,x+10,104,x+2,110)
    pawn(d,256,112,13,PAWN,True)
    checker(d,256,120,14,25,5,('785f9b','fce5c6'),5)
    d.box(107,144,299,11,NIGHT['#'])
    d.box(107,144,299,2,MILK)
    for s in (-1,1):
        x=256+s*132
        m.box(x-28,128,57,32,NIGHT['#'])
        m.box(x-27,130,55,17,NIGHT['a'])
        diamond(m,x,139,6,MILK)
        stamp(m,x-17,83,HORSE,NIGHT,s==-1,2)
        pedestal(m,x,122,21,NIGHT)
        pawn(m,x-s*46,137,7,PAWN)
    bank(m,158,10,a[3:6],13)


def pavilion(d,x,y,r):
    for j in range(2):
        h=r//2+1
        w=r-3*j
        v=y-h-j*(h+5)
        d.box(x-w+3,v,2*w-6,h+4,'762442')
        d.box(x-w+5,v,2*w-10,h+2,MILK)
        for u in range(-w+6,w,6):
            d.box(x+u,v,2,h+1,CARMINE)
        d.box(x-2,v+3,5,h,'522e50')
        d.box(x-w+2,v+h,2*w-4,2,'fd5948')
        d.box(x-w+2,v+h+2,2*w-4,1,'7f2544')
        for n in range(-w-5,w+6):
            a=abs(n)
            z=round((a/w)**.53*h)
            lip=max(0,a-w+1)
            top=v+z-h-lip+1
            d.box(x+n,top,1,4+h-z,'83314b')
            d.box(x+n,top,1,2+h-z,'de3246')
            if n<0: d.box(x+n,top,1,1,'ff8862')
            d.dot(x+n,v-lip+3,'ffb469')
    d.box(x-1,v-h-7,2,10,NIGHT['#'])
    diamond(d,x,v-h-6,2,BRASS[2])


def garden(d,m,i):
    a=SKIES[i]
    for y,color,r in ((129,a[9],90),(140,a[8],77)):
        for x in range(0,540,47):
            h=R(43,r)
            if 162<x<372: h=h//2
            d.egg(x,y-h+14,14,14,color)
            d.poly(color,x-14,y-h+14,x+14,y-h+14,x+25,y,x-31,y)
            d.line(mix(color,'f4c3cf',.46),x-14,y-h+13,x-19,y-h//2,x-18,y-h//2+6)
    bank(d,111,12,a[3:6],-7)
    causeway(d,99,104,414,34,'745678','d08184',43)
    for x,y,r in ((117,101,24),(389,101,20),(255,111,49)):
        island(d,x,y,r,ROCK)
        for s in [-1,1]:
            coasts.tree(d,x+round(s*r*.63),y-4,r//3,ROSE)
        pavilion(d,x,y-6,19 if r>30 else 12)
    bank(m,150,13,a[3:6],11)
    for s in (-1,1):
        x=256+s*184
        for j in range(3):
            d.line('4b2453',x+50*s,93+j,x+12*s,55+j,x-43*s,45+j)
        for j in range(10):
            h=x+R(-54,24)*s
            k=43+R(-7,14)
            shrub(d,h,k,12,ROSE[1:])
            if j%2:
                d.box(h,k+9,1,17,JADE[1])
                for t in range(4): d.box(h+(1 if t%2 else -1),k+11+4*t,2,3,JADE[2])

RUBY=('411442','751345','b11b50','ed3759','ff7d66')


def arch(d,x,y,r,h,p):
    for n in range(-r,r+1):
        k=y+round(r-sqrt(r*r-n*n))
        d.box(x+n,k,1,5,p[0])
        d.box(x+n,k,1,3,p[1])
        d.dot(x+n,k,p[3])
        if abs(n)==r:
            w=max(2,r//12)
            d.box(x+n-w,k,2*w+1,h+r,p[0])
            d.box(x+n-w+1,k,2*w-2,h+r,p[1])
            d.box(x+n-w+1,k,2,h+r,p[2])
            d.box(x+n-w-2,k-2,2*w+5,6,p[0])
            d.box(x+n-w-1,k-2,2*w+3,3,p[-1])
    for s in (-1,1):
        j=x+s*r
        diamond(d,j,y+r-9,4,p[2])
        diamond(d,j,y+r-9,2,p[3])
    diamond(d,x,y-1,6,p[1])
    diamond(d,x,y-2,4,p[3])


def velvet(d,m,i):
    a=SKIES[i]
    bank(d,124,19,a[3:6],17)
    for x in [102,374]: causeway(d,x,109,x+73,23,'663778','ad6a97',36)
    for x in [152,360]: arch(d,x,59,43,50,('853169','c46570','f6a571','ffcc96'))
    arch(d,256,41,60,50,('933663','ee875a','ffba55','fff199'))
    for j in range(-7,8):
        x=256+round(50*sin(j*.175))
        y=99-round(48*cos(j*.175))
        diamond(d,x,y,3 if j%2 else 2,'fbab6e')
    for s in [-1,1]:
        x=256+s*110
        d.box(x-12,31,25,57,BRASS[2])
        d.poly(GOLD,x-12,87,x,94,x+12,87)
        d.poly('68206a',x-11,31,x+11,31,x+11,86,x,91,x-11,86)
        diamond(d,x,66,6,GOLD)
        d.box(x-10,65,21,2,MILK)
        d.box(x,55,1,23,MILK)
        d.box(x-1,94,3,7,BRASS[2])
        # Suspended theatre curtains. Pleats end in an individually stitched gold fringe.
        for u in range(152):
            x=256+s*(104+u)
            h=round(14+99*(u/153)**2.7+5*sin(u/15))
            d.box(x,0,1,h+3,BRASS[0])
            d.box(x,0,1,h+2,BRASS[-1] if u%4==0 else BRASS[2])
            for z in range(h):
                fold=sin(u*.126+z*.1)+.34*sin(u*.21+z*.13)
                color=RUBY[0 if fold<-.88 else (1 if fold<0 else (2 if fold<.73 else 3))]
                if z>h-3: color=RUBY[0]
                d.dot(x,z,color)
            if u%16==5:
                d.box(x,h+2,1,9,GOLD)
                diamond(d,x,h+11,3,GOLD)
                d.box(x-2,h+13,5,6,BRASS[1])
                d.box(x-1,h+13,2,5,BRASS[-1])
    for x,y,r in [(56,144,26),(159,148,14),(369,146,21),(427,151,25)]:
        m.box(x-r,y-r*2,2*r,r*2,RUBY[1])
        for u in [-r*2,0]:
            m.box(x-r-3,y+u-3,r*2+6,6,BRASS[1])
            m.box(x-r-3,y+u-3,r*2+6,3,BRASS[2])
            m.box(x-r,y+u-3,r*2,1,BRASS[3])
        for j in range(y-2*r+4,y-4,4):
            m.box(x-r+2,j,r*2-6,2,RUBY[2])
            m.box(x-r//2,j,r//2,2,RUBY[3])
            m.line(RUBY[0],x-r,j+2,x+r-1,j)
    for j in range(5):
        w=24+8*j
        m.box(256-w,121+j*6,w*2,6,RUBY[1])
        m.box(256-w,121+j*6,w*2,2,'ffb35e')
        m.box(256-w,121+j*6,w*2,1,MILK)
        m.box(256-w//2,121+j*6,w,6,RUBY[2])
        m.box(256-w//2,121+j*6,w,2,RUBY[3])
    # Court dress on a gilded stand. Its train ripples in a separate strip.
    d.box(253,65,7,58,BRASS[1])
    d.box(254,65,2,57,BRASS[2])
    d.egg(256,120,14,3,BRASS[2])
    diamond(d,256,62,3,GOLD)
    d.poly('79305b',239,73,256,65,273,73,265,101,245,101)
    d.poly(MILK,241,73,256,66,271,73,263,97,248,97)
    d.poly(RUBY[2],268,70,273,73,266,97,245,104,245,92,260,83)
    d.line(GOLD,266,70,259,82,245,91)
    d.line(GOLD,267,70,260,82,245,92)


MIDNIGHT=('0b193b','152957','29497c','4774ab')
LAMPS=[(111,61,5),(148,67,7),(191,53,4),(332,46,4),(365,64,5),(419,62,6)]


def spire(d,x,y,r,base,p,lit):
    d.box(x-r,y,2*r+1,base-y,p[0])
    d.box(x-r+2,y,r,base-y,p[1])
    d.box(x-r+2,y,2,base-y,p[2])
    d.poly(p[0],x-r-3,y+1,x,y-r*2-7,x+r+3,y+1)
    d.poly(p[1],x-r-1,y,x,y-r*2-6,x+1,y-5)
    d.line(p[2],x-r-2,y-2,x,y-r*2-6)
    d.box(x-r-2,y+1,2*r+5,2,p[2])
    if r>3:
        d.box(x,y-2*r-11,1,10,p[0])
        d.box(x-3,y-2*r-8,7,1,p[0])
        for j in [x-3,x+1]:
            d.box(j,y+7,2,8,lit)
            d.dot(j,y+6,lit)


def lamp(d,x,y,r):
    d.egg(x,y-r,r+1,r,MIDNIGHT[0])
    d.box(x-r,y-r,r*2+1,r*2+1,MIDNIGHT[0])
    d.box(x-r+1,y-r+1,r*2-1,2*r-1,'ff9b43')
    d.box(x-r+2,y-r+2,r*2-3,2*r-3,'fff699')
    d.box(x-r-2,y-r,2*r+5,1,MIDNIGHT[0])
    d.box(x-r+2,y-r,1,2*r,BRASS[0])
    d.box(x+r-2,y-r,1,2*r,BRASS[0])
    d.box(x-r-1,y+r,r*2+3,2,MIDNIGHT[0])
    diamond(d,x,y+r+2,2,'e7ad40')


def storm(d,m,i):
    a=SKIES[i]
    bank(d,118,21,a[3:6],14)
    for s in (-1,1):
        for j in range(6):
            x=256+s*(110+j*25)
            spire(d,x,R(74,115),R(3,8),150,a[7:10],a[6])
    causeway(d,60,98,451,35,a[7],a[8],52)
    for x in [202,310,232,280]: spire(d,x,94 if x%4 else 72,9,150,MIDNIGHT,GOLD)
    d.poly(MIDNIGHT[0],189,143,256,94,323,143)
    d.poly(MIDNIGHT[1],209,144,256,102,305,144)
    d.poly(MIDNIGHT[0],222,74,256,31,290,74)
    d.poly(MIDNIGHT[2],223,71,256,31,238,61)
    d.poly(MIDNIGHT[1],233,72,256,46,281,72)
    d.box(223,71,67,6,MIDNIGHT[0])
    d.box(223,71,67,2,MIDNIGHT[2])
    for j in [-1,0,1]:
        x=255+j*6
        y=56+4*abs(j)
        d.box(x-1,y,3,68-y,GOLD)
        d.box(x,y-1,1,69-y,MILK)
    for s in [-1,1]:
        d.box(252+s*23,73,8,50,MIDNIGHT[0])
        d.box(253+s*23,73,3,48,MIDNIGHT[2])
        d.line(MIDNIGHT[2],256+s*22,86,256+s*10,77)
        d.box(255,77,3,8,BRASS[1])
        for j in [23,32,49]:
            d.box(255+s*j,117,3,17,GOLD)
            d.box(256+s*j,116,1,16,MILK)
        pts=[]
        for j in range(0,171,4):
            x=256+s*(60+j)
            y=round(25+21*sin(j*.021))
            if pts: d.line(MIDNIGHT[0],*pts,x,y)
            d.egg(x,y,2,1,MIDNIGHT[0])
            d.dot(x,y,'5772a7')
            pts=[x,y]
    for x,y,r in LAMPS:
        start=round(25+21*sin((abs(256-x)-60)*.021))
        d.box(x,start,1,y-r-start,MIDNIGHT[0])
        for j in range(start,y-r,5): d.egg(x,j,1,2,MIDNIGHT[0])
        lamp(d,x,y,r)
    bank(m,148,16,('416f9a','285282','1d3762'),28)

PYRES=[(116,117),(165,133),(347,133),(396,117)]


def plume(d,x,y,s):
    # Splayed primaries are deliberately separated by two-pixel cuts.
    rows=[
        [(3,9),(8,3),(19,-1),(27,-8),(33,-12),(46,-13),(59,-15),(70,-20),(83,-28),(80,-20),(73,-13),(58,-7),(47,-4),(39,3),(24,10),(9,12)],
        [(29,8),(41,-3),(63,-5),(77,-11),(69,-1),(58,4),(47,5),(37,9)],
        [(20,10),(42,4),(60,7),(70,5),(61,12),(46,14),(28,12)],
        [(16,11),(28,11),(44,16),(57,16),(48,21),(39,21),(28,17)],
        [(10,11),(21,12),(33,21),(40,23),(27,24),(17,19)],
        [(5,11),(12,12),(24,25),(15,23),(5,17)]]
    for n in range(5,-1,-1):
        for off,c in [(2,'591a35'),(1,'b43026'),(0,'ffbf25'),(-1,'ffda3e')]:
            pts=[(x+s*a,y+b+off) for a,b in rows[n]]
            d.poly(c,*pts)
            if off==2: d.line('501632',*pts,pts[0])
            if off==-1:
                d.line('fff174',*pts[:9 if not n else 4])
                d.line('f69119',*pts[-4:])
    d.line('ad2d1c',x+s*4,y+10,x+s*17,y+11,x+s*29,y+7,x+s*39,y-1,x+s*50,y-5)


def statue(d,x,y):
    for s in (-1,1):
        plume(d,x,y,s)
        for a in (26,15,6):
            d.poly('85202a',x,y+11,x+s*(a-7),y+34,x+s*(a+4),y+34)
            d.poly('ffc62a',x,y+13,x+s*(a-5),y+32,x+s*(a+3),y+32)
            d.line('fff781',x,y+12,x+s*(a+2),y+32)
    bird=[(-6,28),(-8,17),(-6,5),(-2,1),(-2,-9),(-6,-14),(-5,-21),(-14,-18),(-19,-19),
          (-9,-24),(-20,-24),(-25,-27),(-12,-27),(-2,-31),(7,-32),(12,-35),(14,-32),(19,-32),
          (22,-27),(14,-29),(9,-25),(2,-20),(2,-14),(7,-4),(9,3),(8,12),(3,19),(4,25)]
    for j,c in [(2,'581735'),(1,'dd4516'),(0,'ffcc20'),(-1,'ffe748')]:
        pts=[(x+a,y+b+j) for a,b in bird]
        d.poly(c,*pts)
        if j==2: d.line('581735',*pts,pts[0])
    d.box(x+6,y-31,3,2,'741535')
    d.line('fffb99',x+2,y-22,x,y-18,x,y-12,x+5,y-3,x+6,y+2)
    diamond(d,x,y+10,4,'b13e22')
    diamond(d,x,y+10,2,IVORY)


def brazier(d,x,y,p):
    d.box(x-6,y,13,42,p[0])
    d.box(x-4,y,3,42,p[1])
    d.box(x+4,y,1,42,p[1])
    d.poly(p[0],x-15,y,x+15,y,x+6,y+9,x-6,y+9)
    d.box(x-15,y,31,3,p[1])
    d.box(x-15,y,31,1,p[3])
    d.box(x-7,y+8,15,2,p[2])
    d.box(x-9,y+10,19,2,p[0])


def flame(d,m,i):
    for s in (-1,1):
        for j in range(8):
            x=256+s*(j*29+73)
            y=110-j*8
            r=R(12,36)
            d.egg(x,y,r,r,'ff9429')
            d.egg(x,y+4,r,r,'de4825')
            d.egg(x,y+12,r,r,'942335')
        for j in range(10):
            x=256+s*(j*24+96)
            k=R(101,127)-2*j
            d.poly('671f38',x-22,147,x,k-15,x+23,147)
            d.poly('8e2632',x-20*s,147,x,k-15,x-7*s,k+17)
        for j in range(5):
            x=256+s*(82+31*j)
            y=102-8*j
            d.box(x-4,y,8,153-y,'55203a')
            d.box(x-3,y,3,153-y,'8f2938')
            d.box(x-7,y-3,15,6,'612137')
            d.box(x-7,y-4,15,2,'ffa034')
            d.line('702436',x,y,x+31*s,y-8)
    bank(d,153,16,('ffac39','fc692c','ba3228'),4)
    # Keep the statue and the solar disc on adjoining planes.
    statue(d,256,82)
    for j in range(7):
        w=25+j*6
        m.box(256-w,113+j*6,2*w,6,'692036')
        m.box(256-w,113+j*6,2*w,2,'fe8931')
        m.box(256-2*w//3,113+j*6,w*4//3,5,'b63038')
        m.box(256-2*w//3,113+j*6,w*4//3,2,'e54524')
        m.box(257-2*w//3,113+j*6,2,6,'ffe25b')
        m.box(253+2*w//3,113+j*6,2,6,'ffe25b')
    for x,y in PYRES: brazier(m,x,y,('361532','7c1b36','cc4032','ffba3a'))


WATER=[(102,79,14),(175,103,17),(230,80,13),(269,80,13),(320,103,17),(396,79,14)]
STONE=('624891','9a80c4','e6cccd','fff7d1')


def terrace(d,x,y,w,p):
    causeway(d,x,y,x+w,24,p[0],p[1],62)
    for j in range(x,x+w,24):
        d.box(j-2,y+5,4,73,p[2])
        d.box(j-1,y+6,2,68,p[3])
        d.box(j-4,y+3,9,5,p[2])
        d.box(j-5,y+3,10,2,p[3])
    d.box(x-4,y-3,w+8,5,p[2])
    d.box(x-4,y-3,w+8,2,p[3])
    for u in range(x+6,x+w-1,7):
        shrub(d,u,y-6,R(4,7),JADE[1:])
        if R(1,3)>1: l.bloom(d,u,y-9,pick(['ffc7c4','fff89e']),True)


def gazebo(d,x,y,r,p=STONE):
    roof=Sheet(2*r+5,r+2)
    roof.egg(r+2,r+1,r+2,r+1,'db6226')
    roof.egg(r+2,r+1,r+1,r,'ffb033')
    roof.egg(r-1,r+1,r-4,r,BRASS[3])
    d.paste(roof,x-r-2,y-3*r-1)
    for j in range(-1,2):
        d.box(x+r*j-2,y-2*r,5,2*r,p[0])
        d.box(x+r*j-1,y-2*r,3,2*r,p[3])
    d.box(x-r-5,y-2*r,2*r+11,4,p[3])
    d.box(x-r-5,y-2*r,2*r+11,1,GOLD)
    diamond(d,x,y-3*r-5,3,GOLD)


def crown(d,m,i):
    a=SKIES[i]
    for x in [72,136,312,376]:
        causeway(d,x,99, x+72,24,a[7],a[8],43)
    bank(d,125,14,a[3:6],43)
    for x in [63,119,320,369,412]:
        for j in range(3):
            h=R(14,41)
            u=x+R(0,18)
            d.egg(u,100-h//2,5,h//2,JADE[0])
            d.egg(u-1,100-h//2-3,3,h//2-2,JADE[1])
            d.box(u-3,86-h//2,1,9,JADE[2])
    for x in (87,425): gazebo(d,x,78,12)
    for x,y,w in [(23,80,120),(371,80,120),(92,104,120),(300,104,120)]: terrace(d,x,y,w,STONE)
    causeway(d,193,121,318,21,'795fbd','f2d5dc',29)
    d.box(193,119,129,4,IVORY)
    for x,y,w in WATER:
        d.box(x,y,w,74,'5598e8')
        d.box(x+1,y,w-4,74,'81ddf9')
        d.box(x,y,2,74,'cdf1ff')
        d.box(x+w-3,y,1,74,'ebfff9')
        d.box(x-2,y,w+4,2,IVORY)
    bank(m,150,14,a[3:6],20)

def cord(d,x,y,span,droop,p):
    for j in range(span+1):
        t=j/span
        v=y+round(droop*(1-(2*t-1)**2))
        d.box(x+j,v,1,3,p[0])
        d.dot(x+j,v,p[4] if j%4 else p[2])


def fence(d,i,y):
    p=PAVING[i]
    for x in range(-4,528,40):
        if i==0:
            cord(d,x,y-10,40,6,p)
            d.box(x-3,y-14,7,17,p[0])
            d.box(x-2,y-13,5,16,p[2])
            d.box(x-2,y-13,1,15,p[3])
            d.box(x-3,y-13,7,2,p[-1])
            d.box(x-2,y-10,5,3,p[1])
            d.box(x-3,y-9,7,1,p[4])
        elif i==1:
            d.box(x,y-5,40,2,p[0])
            d.box(x,y-5,40,1,p[2])
            d.box(x-2,y-9,5,12,p[0])
            d.box(x-1,y-9,2,11,p[1])
            d.box(x-2,y-9,5,1,p[4])
        elif i==2:
            d.box(x,y-5,40,8,NIGHT['a'])
            d.box(x,y-5,40,1,PAWN['a'])
            d.box(x,y-4,40,1,PAWN['w'])
            diamond(d,x+20,y-1,2,GOLD)
            d.box(x-4,y-9,9,10,NIGHT['#'])
            d.box(x-3,y-8,7,8,PAWN['a'])
            d.box(x-3,y-8,3,8,PAWN['w'])
            d.box(x-5,y-7,11,2,NIGHT['a'])
        elif i==3:
            for h in (3,7):
                d.box(x,y-h,40,3,BROWN)
                d.box(x,y-h,40,1,'f66349')
            d.box(x-2,y-11,5,12,BROWN)
            d.box(x-1,y-10,3,10,CARMINE)
            d.box(x-1,y-10,1,9,'ff855c')
            diamond(d,x,y-11,3,BROWN)
            diamond(d,x,y-12,2,GOLD)
            if x%80==36:
                shrub(d,x,y-11,5,JADE[1:])
                for j in range(-1,2): l.bloom(d,x+3*j,y-14+abs(j),ROSE[2] if j else IVORY,False)
        elif i==4:
            cord(d,x,y-9,40,6,[RUBY[0],0,CARMINE,0,GOLD])
            d.box(x-1,y-9,3,9,BRASS[0])
            d.box(x,y-9,1,9,BRASS[-1])
            d.egg(x,y-10,2,2,GOLD)
            d.dot(x-1,y-11,IVORY)
        elif i==5:
            for j in range(0,40,8):
                d.box(x+j,y-6,1,7,p[0])
                diamond(d,x+j,y-6,1,p[0])
            d.box(x,y-4,40,1,p[0])
            d.box(x-2,y-9,5,11,p[0])
            d.box(x,y-8,2,8,p[2])
            d.box(x-3,y-9,7,2,p[4])
        elif i==6:
            d.box(x,y-6,40,8,p[0])
            d.box(x,y-6,40,1,p[4])
            for j in range(5):
                d.box(x+8*j,y-5,4,4,p[2])
            d.box(x-2,y-9,5,12,p[0])
            d.box(x-1,y-9,3,3,p[-1])
        else:
            for j in range(0,40,8):
                d.box(x+j-1,y-6,3,6,p[2])
                d.box(x+j-1,y-6,1,6,p[-1])
            d.box(x,y-8,40,3,p[2])
            d.box(x,y-8,40,2,p[5])
            d.box(x-3,y-11,7,11,p[1])
            d.box(x-2,y-10,5,10,p[4])
            d.box(x-2,y-9,2,8,p[5])
            diamond(d,x,y-11,3,BRASS[1])
            diamond(d,x,y-12,2,GOLD)
            if x%80==36:
                shrub(d,x,y-11,5,JADE[1:])
                for j in range(-1,2): l.bloom(d,x+3*j,y-14+abs(j),ROSE[2] if j else IVORY,False)


def avenue(i):
    d=Sheet()
    p=PAVING[i]
    d.box(0,149,512,70,p[3])
    fence(d,i,149)
    d.box(0,149,512,3,p[0])
    d.box(0,150,512,1,p[5])
    d.box(0,152,512,2,p[2])
    if i==0:
        for y in range(154,207,7):
            d.box(0,y,512,1,mix(p[2],p[3],.35))
            d.box(0,y+1,512,1,mix(p[4],p[3],.42))
            for x in range(R(0,87),516,92):
                d.box(x,y,1,7,p[2])
                for j in (-2,2): d.dot(x+j,y+3,p[1])
            for j in range(18): d.box(R(0,512),y+R(2,6),R(2,18),1,mix(p[4 if j%2 else 2],p[3],.49))
    elif i==2:
        checker(d,256,153,18,48,19,(mix(p[2],p[3],.46),mix(p[3],p[4],.36)),5)
        d.box(0,153,512,1,p[5])
    elif i in (1,3):
        if i==3:
            for n in range(6):
                y=155+n*9
                d.box(0,y,512,1,mix(p[2],p[3],.37))
                d.box(0,y+1,512,1,p[4])
                for j in range(-30+n%2*30,512,60): d.line(p[2],j,y,j+(j-256)//68,y+9)
        for j in range(220 if i==1 else 28):
            x=R(0,512)
            y=R(153,202)
            c=mix(p[3],p[pick([2,4,5])],.77 if y<=158 or y>=192 else .42)
            d.box(x,y,R(2,12),1,c)
            if j%3==0: d.box(x+5,y-1,R(1,5),1,c)
        for y in (154,199):
            for x in range(0,524,7):
                d.box(x,y-2,R(6,15),R(2,5),p[2])
                d.box(x,y-2,R(5,10),R(1,3),p[4])
        if i==3:
            for j in range(37):
                x,y=R(0,512),R(156,201)
                d.box(x,y,3,1,ROSE[2])
                d.box(x,y-1,2,1,ROSE[3])
    elif i==4:
        for y in (157,191):
            d.box(0,y-3,512,7,p[2])
            d.box(0,y-4,512,1,p[5])
            d.box(0,y+4,512,1,p[5])
            for x in range(-12,522,18):
                diamond(d,x,y,3,p[4])
                diamond(d,x,y,2,p[5])
                d.box(x+4,y,11,1,p[4])
        for x in range(-8,540,28):
            d.line(p[4],x-7,174,x,169,x+7,174,x,179,x-7,174)
            diamond(d,x,174,2,p[4])
    else:
        for j in range(7):
            y=154+j*8
            for x in range(j%2*21-42,512,42):
                mid=mix(p[3],p[4 if R(0,1) else 2],R(2,17)/100)
                d.box(x,y,42,8,mid)
                d.box(x,y,41,1,mix(p[4],p[3],.42))
                d.box(x,y+7,42,1,mix(p[2],p[3],.53))
                d.box(x,y,1,8,mix(p[3],p[2],.67))
                d.box(x+R(2,15),y+R(2,4),R(4,15),1,mix(p[4],p[3],.77))
                if i==5 and R(0,3)==0:
                    d.box(x+7,y+4,16,1,p[4])
                    d.box(x+12,y+3,6,1,p[4])
                if i==7:
                    d.line(p[4],x+15,y+4,x+21,y+1,x+27,y+4,x+21,y+7,x+15,y+4)
                    d.box(x+19,y+4,5,1,IVORY)
    return d


def rail(i):
    d=Sheet()
    p=PAVING[i]
    d.box(0,199,512,82,p[0])
    d.box(0,199,512,2,p[1])
    d.box(0,199,512,1,p[5])
    for x in range(-14,527,32):
        d.box(x,201,30,5,p[2])
        d.box(x+1,201,29,1,p[4])
        if i==0:
            d.box(x-2,198,6,12,p[0])
            d.box(x-1,200,4,9,p[2])
            d.box(x-3,199,8,2,p[-1])
            cord(d,x,196,32,7,p)
        if i==1:
            for j in range(9): stalk(d,x+j*4,R(204,208),R(6,13),R(-3,3))
        if i==2:
            d.box(x,199,16,7,NIGHT['#'])
            d.box(x+16,199,16,7,MILK)
            d.box(x,199,32,1,GOLD)
        if i==3 or i==7:
            shrub(d,x,204,R(4,8),JADE[1:])
            for j in range(3):
                l.bloom(d,x+R(-5,5),R(196,201),pick(ROSE[2:] if i==3 else [MILK,BRASS[-1]]),False)
        if i==4:
            d.egg(x,220,17,21,RUBY[0])
            d.egg(x,222,17,21,RUBY[2])
            d.egg(x,222,13,21,RUBY[1])
            diamond(d,x,200,3,GOLD)
        if i==5:
            d.box(x-3,197,5,12,p[0])
            d.box(x-2,197,3,10,p[2])
            d.box(x-4,196,7,2,p[0])
            d.box(x-4,196,7,1,p[4])
        if i==6:
            d.box(x,200,2,4,'ff7a33')
            diamond(d,x+15,201,4,p[0])
            diamond(d,x+15,201,2,GOLD)
    return d


def world(i):
    l.rng.seed(19091+i*707)
    s,v=atmosphere(i)
    d,m=Sheet(),Sheet()
    d.box(0,130,512,34,SKIES[i][4])
    [dock,grain,board,garden,velvet,storm,flame,crown][i](d,m,i)
    return s,v,d,m,avenue(i),rail(i)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    panel=Sheet(960,824)
    for i in range(8):
        target=Sheet(512,684)
        preview=Sheet(480,206)
        for layer,(y,h,o) in zip(world(i),STACK):
            target.im.paste(layer.im.crop((0,y,512,y+h)),(0,o))
            preview.im.alpha_composite(layer.im.crop((16,y,496,y+h)),(0,y))
        panel.paste(preview,i%2*480,i//2*206)
        key='field_'+str(i+24)
        if args.check: l.check(key,target)
        else: target.save(key)
    if args.proof: panel.im.save(args.proof)
    print('Court: eight six-plane vistas and 25 camera positions verified.' if args.check else 'Eight Wind Court landscapes painted.')
