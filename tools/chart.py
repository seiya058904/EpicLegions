"""Archipelago navigation and small wind-powered props. Original chart, no downsampled concepts."""
from argparse import ArgumentParser
from math import sin, cos, pi
from PIL import Image
import landscape as l
from landscape import Sheet, R, mix, rock, shrub
from heraldry import ROUTE, INK, GOLD, LIT, SKY, CREAM, NAVY, BLUE, hill, fortress_mark
import coasts as sea
from cabinets import plate as railway_plate
from cloud_stages import plate as court_plate
from revel_stages import plate as fair_plate

WAVES=['184879','14749a','218fbd','47c8d0','98e8cb']
DUSK=['a65e9c','ec9081','ffb397','ffd984','fff7a6']
RED='ed4435'


def sail(d,x,y,k):
    # A different rig for the sloop, red junk and longship.
    hull=['693646','391e3f','56314a'][k]
    if k==0:
        d.box(x-1,y-20,2,21,INK)
        d.poly(INK,x-1,y-20,x-14,y-4,x-1,y-4)
        d.poly(INK,x+1,y-16,x+10,y-4,x+1,y-4)
        d.poly(CREAM,x-2,y-17,x-12,y-5,x-2,y-5)
        d.poly('fffef4',x+1,y-14,x+8,y-5,x+1,y-5)
        d.poly('d9aae3',x-2,y-18,x-5,y-5,x-2,y-5)
        d.poly(INK,x,y-22,x+11,y-20,x,y-17)
        d.poly(BLUE,x+1,y-21,x+8,y-20,x+1,y-18)
    elif k==1:
        for u,h in ((x-9,18),(x+3,28)):
            d.box(u,y-h-2,2,h+3,INK)
            d.poly(INK,u-7,y-7,u-6,y-h+5,u+6,y-h,u+8,y-6)
            d.poly('c43c52',u-6,y-8,u-5,y-h+6,u+5,y-h+2,u+7,y-7)
            for j in range(3):
                v=y-9-j*(h//6)
                d.line(hull,u-5,v,u+6,v-3)
                d.line('ff7548',u-5,v-1,u+5,v-4)
        d.box(x-14,y-4,25,5,hull)
        for n in range(-12,11,4): d.box(x+n,y-3,2,2,'ffd64a')
    else:
        d.box(x-1,y-25,2,28,hull)
        d.box(x-13,y-23,26,2,hull)
        for v in range(18):
            o=round(sin(v*.18)*3)
            d.box(x-11+o,y-21+v,22,1,INK)
            d.box(x-10+o,y-21+v,20,1,CREAM)
            for kx in [-9,-2,5]: d.box(x+kx+o,y-21+v,2,1,'df7852')
        d.poly(INK,x,y-27,x+11,y-25,x,y-23)
        d.box(x+2,y-26,6,2,SKY)
        d.line(hull,x+17,y-1,x+19,y-7,x+22,y-8)
        d.egg(x+21,y-8,3,2,'ce6d3c'); d.dot(x+21,y-9,INK)
    w=15 if k==0 else 19
    d.poly(INK,x-w-1,y-4,x-w+8,y-2,x+w+1,y-4,x+w-6,y+4,x-w+6,y+4)
    d.poly(hull,x-w+1,y-2,x-w+8,y-1,x+w-2,y-3,x+w-6,y+3,x-w+7,y+3)
    d.box(x-w+5,y,2*w-10,1,'c87b46')
    if k==2:
        for u in range(-2,3):
            d.egg(x+u*5,y,2,2,INK); d.egg(x+u*5,y,1,1,GOLD)
    d.box(x-w+7,y+5,w,1,WAVES[3])
    d.box(x+6,y+5,7,1,WAVES[4])


def islet(d,x,y,i):
    p=sea.LAND[i].split()
    r=[30,24,29,28,26,28,25,30][i]
    for n in range(8):
        d.egg(x+R(-r,r),y+R(-2,6),R(4,9),R(2,4),WAVES[3])
    d.egg(x,y,r+3,10,'d4f9e4')
    d.egg(x,y,r+2,9,INK)
    d.egg(x,y-2,r+2,10,p[0])
    d.egg(x-1,y-5,r,10,p[2])
    d.egg(x-1,y-6,r-1,9,p[4])
    for dx in [-23,20]:
        rock(d,x+dx,y,7,p[1:5],1.75)
        if i in [0,2]: sea.palm(d,x+dx,y-5,14,1 if dx<0 else -1)
        if i==1: sea.tree(d,x+dx,y-2,11,sea.SAKURA)
        if i==3: d.poly('ffbc5f',x+dx-11,y,x+dx,y-15,x+dx+13,y)
        if i==4: sea.mushroom(d,x+dx-1,y,8,10,['181b47','266baa','32c9d9','9dffed'])
        if i==5:
            d.box(x+dx,y-18,2,19,INK)
            sea.lantern(d,x+dx,y-16,RED)
        if i==6: d.poly('b8f2ff',x+dx-6,y-4,x+dx-2,y-17,x+dx+5,y-8,x+dx,y-11)
        if i==7:
            d.egg(x+dx,y-2,13,6,'c0c7ff')
            d.egg(x+dx,y-5,11,5,'fff7ed')


def amber_plate(k):
    # Small, darker stages for the six gold silhouettes. Keep the central
    # sixty pixels and the floor uncontested by the larger skyline details.
    d=Sheet(192,102)
    night=k in (1,4)
    sky,low,ridge,near,edge,sun,floor=[
        '392348 b95461 b54f58 75384c 4b2443 ffce5c ed9c49',
        '171b44 45699e 3b5982 1e415d 122d49 fcf5b1 56bcad',
        '24183f cb5756 b6585a 794054 3b2140 ff9334 cb6552',
        '402044 e26e55 b75355 8b5336 384033 ffd477 df9349',
        '17153f 925080 774271 453267 242347 fff0a4 e48960',
        '321a44 b75053 b34e4e 842d43 522241 ffb547 ee985b'][k].split()
    for j in range(0,102,3): d.box(0,j,192,3,mix(sky,low,min(j/62,1)))
    for n in range(33):
        x,y=R(3,188),R(3,38)
        d.dot(x,y,LIT if n%5 else sun)
    x=[46,144,47,36,135,33][k]
    y=[31,19,21,36,15,19][k]
    r=9 if night else 13
    l.light(d,x,y,r+11,sun,93)
    d.egg(x,y,r,r,sun)
    if k==4: d.egg(x+4,y-3,8,8,mix(sky,low,.22))
    if k in (2,5):
        d.egg(x-1,y,10,10,sky)
        for n in range(14):
            a=n*pi/7
            d.line(sun,x+round(12*cos(a)),y+round(12*sin(a)),x+round(16*cos(a)),y+round(16*sin(a)))
    for n in range(6):
        x,y=R(0,187),R(22,46)
        c=mix(low,sun,.12 if night else .19)
        d.poly(c,x-21,y,x-12,y-2,x-7,y-6,x+1,y-6,x+12,y-1,x+26,y)
    for n,c in enumerate((ridge,near)):
        for x in range(-14,240,42):
            y=R(34,50)+n*13
            d.poly(c,x-46,81,x-13,y+10,x,y,x+33,y+12,x+67,81)
    d.box(0,70,192,32,edge)
    if k==0:
        for x in (7,23,44,132,177):
            y=R(48,59)
            d.box(x-7,y,16,24,near)
            d.box(x-8,y,15,2,floor)
            d.box(x-4,y+5,2,3,sun)
        for x,y,h in [(9,84,49),(36,79,28),(167,78,37)]:
            sea.palm(d,x,y,h,1 if x<100 else -1)
    if k==1:
        d.box(0,59,192,19,'225370')
        d.box(0,59,192,1,'4aa8a7')
        for j in range(41): d.box(R(26,160),R(60,77),R(1,10),1,'408b9b')
        for x in (14,29,170,179): rock(d,x,78,R(12,24),[edge,near,'324767','536485'])
        for j in range(9):
            x=33+j
            d.box(x,60+R(-2,1),1,15,['205a72','35a4a6','96edf2'][j%3])
        d.egg(37,73,11,2,'97f2df')
        sea.palm(d,16,66,34)
        sea.palm(d,180,76,31,-1)
    if k==2:
        for x,y,r in [(8,42,32),(160,31,46),(189,43,32)]:
            d.poly(near,x-r,78,x,y,x+r,78)
            d.poly(floor,x-r,78,x,y,x-4,78)
            d.line(sun,x-r,78,x,y)
            d.line(sun,x-4,y+5,x+4,y+5)
        for x in (9,24,176):
            h=R(20,38)
            d.box(x,78-h,5,h,edge)
            d.box(x-2,76-h,9,3,edge)
            d.box(x-2,76-h,9,1,sun)
            d.box(x+4,79-h,1,h,floor)
    if k==3:
        for x,yy in [(35,58),(158,49)]:
            d.egg(x,74,50,14,'5d6931')
            for t in range(5):
                y=yy+4*t
                d.egg(x,y,6+t*2,4,'af5024')
                d.egg(x-1,y-1,6+t*2,3,'e28132')
                d.box(x-t-3,y-3,5,1,'ffe173')
            d.egg(x,yy+17,3,4,edge)
        for j in range(64):
            x,y=R(-2,193),R(70,81)
            d.box(x,y,1,9,'5e7b33')
            if j%3:
                d.box(x-2,y,5,1,sun)
                d.box(x,y-2,1,5,sun)
                d.dot(x,y,'f17729')
        for x in (0,191):
            d.box(x-4,33,9,50,'411c31')
            for z in range(8): d.egg(x+R(-30,30),R(-5,20),16,17,'253935')
    if k==4:
        for x in range(0,190,13):
            y=R(45,60)
            d.box(x,y,14,12,near)
            d.poly(near,x-1,y,x+6,y-R(6,25),x+14,y)
            d.box(x+4,y+2,2,3,sun)
        for x,base in ((20,48),(169,34)):
            d.box(x-9,base,19,46,edge)
            d.box(x-8,base,3,46,'876171')
            d.poly('1d2759',x-12,base,x,base-26,x+12,base)
            d.poly('368793',x-11,base,x,base-24,x-2,base)
            d.box(x-11,base,23,3,'fec365')
            d.box(x,base-29,1,6,sun)
            d.egg(x,base+13,10,10,edge)
            d.egg(x,base+13,7,7,sun)
            d.line(edge,x,base+7,x,base+13,x+4,base+13)
            d.box(x-2,base+25,5,12,'f79f55')
    if k==5:
        sea.idol(d,160,76)
        for x in (5,25,40):
            y=R(34,61)
            d.box(x,y,7,80-y,near)
            d.box(x,y,2,80-y,floor)
            d.box(x-2,y-3,11,4,near)
            d.box(x-2,y-3,11,1,sun)
    for n in range(3):
        d.egg(95,91+n*4,105-n*5,13,edge if n!=1 else floor)
    d.egg(95,86,99,10,floor)
    d.egg(95,85,94,8,mix(floor,sun,.36))
    d.egg(95,84,81,6,mix(floor,near,.24))
    for x in (15,29,160,179): d.box(x,R(81,90),7,1,sun)
    return d


def grove_plate(k):
    """Miniature views through the six windows of the forest chapter."""
    d=Sheet(192,102)
    top,low,hill,near,mid,shade,turf=[
        '438bb3 b1f5dc 62b3a8 397b82 4ebad1 1a5868 c4e353',
        '181641 8b68a8 655582 433a65 625879 342748 db9f94',
        '88cdc2 fff0b1 89c996 538e70 489975 233d46 c2df6b',
        'fca562 fff0aa e9ad79 987179 38a1b1 722f42 ff9360',
        '151533 8567a7 4f4278 292950 343d75 291d44 e08f4d',
        'ea5656 ffc678 c76c66 7e4a62 7b4542 32273e e8ab56'][k].split()
    for j in range(0,102,6):
        d.box(0,j,192,6,mix(top,low,min(1,j/54)))
    if k==1:
        d.egg(125,30,23,23,'ffe486')
        d.egg(114,24,21,21,mix(top,low,.34))
    if k==5:
        d.egg(42,24,14,14,'ffde73')
    if k in (1,4):
        for j in range(48):
            x,y=R(2,188),R(2,43)
            d.dot(x,y,'ffc684' if j%3==0 else 'ffefdd')
    else:
        for x,y in [(24,17),(128,13),(165,27),(64,32)]:
            d.poly('fff2be',x-23,y,x-9,y-3,x-4,y-6,x+4,y-6,x+9,y-1,x+22,y)
    for j,c in enumerate((hill,near)):
        for x in range(-21,224,32):
            y=R(40,59)+j*9
            d.poly(c,x-29,73,x-13,y+9,x,y,x+26,y+16,x+42,73)
    d.box(0,67,192,35,mid)
    if k in (0,3,4):
        for i in range(98):
            x,y=R(1,191),R(68,94)
            d.box(x,y,R(3,10),1,mix(mid,'ffffd8',.28 if k!=4 else .19))
    if k==0:
        d.poly('38283f',0,0,54,0,26,10,14,41,0,64)
        d.poly('6f4040',0,0,48,0,22,8,11,38,0,52)
        for x,h in [(16,51),(31,35),(38,23),(49,41),(64,18),(72,31),(87,11),(161,17),(170,12),(180,32)]:
            d.line('294444',x,0,x-4,h)
            for y in range(4,h+1,6):
                u=x-y*4//h
                for a in [-1,1]:
                    d.poly('234936',u,y-3,u+4*a,y,u+5*a,y+7,u+a,y+4)
                    d.poly('a4cb45',u,y-3,u+3*a,y,u+4*a,y+5,u+a,y+2)
        for x,y in [(28,74),(46,79),(144,75),(173,70)]:
            d.egg(x,y,12,3,'155543')
            d.egg(x,y-1,10,2,'94cd38')
            if x in (28,144):
                for n in range(-1,2):
                    d.poly('e8607b',x-4,y-3,x+n*6,y-11+abs(n),x+4,y-3)
                    d.poly('ffeabd',x-3,y-3,x+n*6,y-9+abs(n),x+3,y-3)
    if k==1:
        for x,y in [(55,57),(157,48),(176,21),(189,32)]:
            d.box(x-8,y,16,69-y,shade)
            d.poly(shade,x-11,y+1,x,y-17,x+11,y+1)
            for v in range(y+1,68,13):
                d.box(x-4,v,2,5,'ffd48b')
        d.box(8,14,35,69,'352442')
        for x in [8,38]:
            d.box(x,14,6,69,'a88a9a')
            d.box(x,15,2,67,'ffc993')
        d.poly(INK,0,18,5,2,44,2,51,18)
        d.poly('b32f43',1,15,8,4,41,4,48,15)
        for x in range(6,49,6): d.box(x,13,3,2,'ea6846')
        d.box(25,17,2,11,GOLD)
        d.egg(26,35,7,9,GOLD)
        d.box(17,41,19,3,'ffdd73')
        d.box(25,44,3,3,'ff9427')
        d.box(4,52,46,31,near)
        for x in [8,24,40]: d.box(x,56,6,26,shade)
        d.box(0,50,53,4,turf)
    if k==2:
        for j in range(2):
            for x in ((3,16,38,51,69,127,145,161,183) if j==0 else (6,24,48,139,164,185)):
                c='55936b' if not j else '16414a'
                w=4 if not j else 7
                d.box(x,0,w,84,c)
                d.box(x+1,0,w-2,83,'afe097' if not j else '659c35')
                for y in range(R(6,15),80,19):
                    d.box(x-1,y,w+2,2,c)
                    d.box(x,y,w,1,'d5e584')
                for y in [R(0,17),R(20,43)]:
                    for dx in [-12,-8,10,16]:
                        d.poly(c,x,y,x+dx,y+dx//2,x+dx,y+R(9,19),x+dx//2,y+2)
    if k==3:
        fall=['7d2843','c13a3e','ed5631','ffb528']
        for x,y,r in [(12,82,34),(171,77,25),(184,85,39),(6,63,42)]:
            sea.tree(d,x,y,r,fall)
        for x in range(12,181):
            y=83+round((x-96)**2*.0016)
            d.box(x,y,1,8,shade)
            d.box(x,y,1,3,'e94d32')
            d.box(x,y,1,1,'ffb451')
            if x<53 or x>139:
                d.box(x,y-16,1,3,shade)
                d.dot(x,y-16,RED)
                if x%10==0: d.box(x,y-14,3,15,shade)
        for x in [47,144]:
            d.box(x-3,62,7,25,shade)
            d.box(x-2,61,5,25,'cc4238')
            d.egg(x,61,4,4,INK); d.egg(x,60,3,3,GOLD)
    if k==4:
        for x in range(0,192,9):
            y=R(47,64)
            d.box(x,y,9,67-y,near)
            d.box(x+4,y+2,2,4,GOLD)
            d.box(x+3,69+R(0,9),4,1,GOLD)
        for x,y,r,c in [(39,29,18,'ffbc52'),(134,17,13,'80cbdf'),(164,34,16,'fb6980')]:
            for j in range(12):
                a=j*pi/6
                for s in range(3,r+1,5):
                    p,q=round(x+cos(a)*s),round(y+sin(a)*s)
                    d.box(p,q,2,2,c)
                    d.dot(p,q,LIT)
            d.box(x-1,y-1,3,3,'fffad5')
        for x in (15,176):
            d.box(x-2,53,5,37,shade)
            d.box(x-8,54,17,16,shade)
            d.box(x-6,54,13,14,GOLD)
            d.box(x-5,56,11,10,'ffeca6')
            d.box(x,54,1,14,'d68930')
            d.box(x-6,60,13,1,'d68930')
            d.poly(INK,x-11,54,x-5,47,x+5,47,x+11,54)
            d.poly('3575a5',x-8,53,x-4,49,x+4,49,x+8,53)
    if k==5:
        for x in [133,166]:
            d.box(x,42,5,37,shade)
            d.box(x+1,42,2,37,'a33138')
        d.poly(shade,123,38,153,41,180,37,177,43,151,46,126,43)
        d.box(125,49,53,3,shade)
        for j in range(4): d.box(134-j*2,70+j*3,36+j*4,2,'ec8658')
        for x in (11,38,187): sea.tree(d,x,81,22,['28283f','343751','4a4759','806357'])
    if k!=3:
        d.box(0,83,192,19,shade)
        d.box(0,83,192,1,INK)
        d.box(0,84,192,8,turf)
        d.box(0,92,192,2,mix(shade,turf,.61))
        for n in range(53): d.box(R(0,191),R(86,91),R(2,5),1,mix(turf,shade,.18))
    if k in (0,2,3,5):
        for x in [3,20,174,189]:
            shrub(d,x,81,R(8,12),['17344a','3a713d','7ca42b'])
            rock(d,x,91,8,['252540','464466','786475','ac9497'],1.5)
    return d


def chart():
    l.rng.seed(3081)
    d=Sheet(512,1914)
    for y in range(0,188,2):
        if y<65:
            c=mix('254395','f9997e',y/65)
        else:
            c=mix('2183a5','143675',(y-65)/123)
        d.box(0,y,480,2,c)
    for j in range(85): d.dot(R(3,470),R(1,57),LIT)
    d.egg(274,62,19,17,'ffdd84')
    for y in range(66,80,2): d.box(251,y,43,2,mix('2183a5','143675',(y-65)/123))
    l.a=sea.AIR[7].split()
    for x in (3,91,191,347,454):
        l.cloud(d,x,R(49,58),R(6,14))
    for x in (19,127,211,322,399,488):
        d.poly('493968',x-63,66,x-14,61,x-9,58,x+21,60,x+40,62,x+65,66)
        d.box(x-1,57,1,6,'45416a')
        d.poly('48366b',x-1,53,x-6,62,x+6,62)
    d.box(0,66,480,1,'f5b78a')
    for j in range(220):
        x,y=R(0,476),R(67,178)
        d.box(x,y,R(2,14),1,mix(WAVES[3],'ff988e',.68 if y<77 else .03))
        if j%7==0:
            d.box(x+2,y-1,4,1,WAVES[3])
            d.dot(x+4,y-2,'bffbe3')
    for j in range(0,34,3): d.box(267+R(-12,8),67+j,R(8,19),1,'ffd788')
    for i in range(7):
        x,y=ROUTE[i]
        u,v=ROUTE[i+1]
        for n in range(12):
            t=n/11
            a=round(x+(u-x)*t)
            b=round(y+(v-y)*t-8*sin(t*pi*2))
            d.egg(a,b+1,2,2,'572d53')
            d.egg(a,b,2,2,'a94e4e')
            d.box(a-1,b-1,3,3,GOLD)
            d.box(a-1,b-1,2,2,LIT)
    for i,(x,y) in enumerate(ROUTE):
        islet(d,x,y,i)
        d.paste(fortress_mark(i+8),i*54,192)
    for i in range(3): sail(d,26+i*54,290,i)
    # The spokes are baked once in equal angular steps; no filtered rotation.
    for i in range(12):
        x=20+i*42
        y=330
        for r,c in [(19,INK),(17,'d6974c'),(14,'67373e'),(12,'46293e')]: d.egg(x,y,r,r,c)
        for n in range(8):
            a=n*pi/4+i*pi/48
            u=round(cos(a)*17)
            v=round(sin(a)*17)
            d.line('7e4535',x-1,y,x+u-1,y+v)
            d.line('ffc863',x,y,x+u,y+v)
            d.line('b36035',x+1,y,x+u+1,y+v)
            d.box(x+u-1,y+v-1,3,3,'f5a750')
        d.egg(x,y,4,4,INK)
        d.egg(x,y,2,2,'ffcd5a')
    for i in range(6): d.paste(amber_plate(i),i%2*192,384+i//2*102)
    for i in range(6): d.paste(grove_plate(i),i%2*192,690+i//2*102)
    for i in range(6): d.paste(railway_plate(i),i%2*192,996+i//2*102)
    for i in range(6): d.paste(court_plate(i),i%2*192,1302+i//2*102)
    for i in range(6): d.paste(fair_plate(i),i%2*192,1608+i//2*102)
    return d


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    out=chart()
    if args.check:
        with Image.open(l.OUT/'chart.png') as saved:
            assert out.im.tobytes()==saved.tobytes()
        assert out.im.crop((0,0,480,188)).getchannel('A').getextrema()==(255,255)
        assert out.im.crop((0,384,384,1914)).getchannel('A').getextrema()==(255,255)
        print('Voyage map, landmarks, sails, waterwheel and thirty pocket stages match.')
    else: out.save('chart')
