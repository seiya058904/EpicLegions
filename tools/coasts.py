"""Eight seafaring battlefields, drawn natively in six integer parallax planes."""
from argparse import ArgumentParser
from math import pi, cos, sin, tau
from PIL import Image
import landscape as l
from landscape import Sheet, STACK, R, pick, mix, rock, shrub

# sunset, zenith, cloud caps and accents, far valley, sea
AIR=[
'258dde 54cfff fff6c3 fffff3 c4ebff 9dd2f8 fffdb1 307ba6 56ade1 87d4ee 0d98cc 7bfff0',
'5492e0 9ae6fc fdf4bd fffadf e0eaff b7dcfc fff4e1 416795 6583bd 95c9eb 409cdb bbffef',
'3bace0 aeeafa fff483 fffcea cff0fa a2e5f6 fff7a0 357876 66a698 8dd0c2 308cbc 86edfd',
'79a8dc ffd392 fff0a8 ffedc4 fac18e f69860 fffee3 b45f56 d98355 f2ac66 218496 9ce8cf',
'13163d 216091 29a6ba 2b66ac 254778 243260 98faff 121c49 204378 266d9e 253c78 58e5eb',
'181543 484485 db738f 7a568e 4c4583 443875 ffe9a0 231e49 383268 564783 342b62 f9a758',
'131836 204e82 61bbdd 4384aa 2e5d86 254879 f8ffd7 24487e 396297 5094bf 184b85 72eeed',
'442564 a54b7e ffaf66 ffa76a ee765a bb5165 ffd06b 5f335d 85476b c16969 94466a ff9454',
]
LAND=[
'153c59 1a765d 48a558 91cf5c d8f97c 82b751 a9d964 e3f080 e9bd7a ffe1a2 c9985c fffdc0',
'124355 226452 389e65 70be50 c8eb6a 749648 9fc855 d7e874 dbb579 f3d497 b28b5a f988ae',
'153747 225848 409250 81b845 c8ed65 7ab24b b9ce54 ebe971 dca764 f6cc87 b68452 fffeb8',
'602f42 994247 c87746 ed9d55 ffd990 d59155 f5b96c ffda8a f6bc79 ffcc83 d7935a fff267',
'161031 302054 513176 8b51af cd78d5 734c98 9268b2 c784da 795494 9162ac 533c75 70fdff',
'231539 452044 79365a b44658 ff9559 674264 8e5574 a96882 81435c 975776 67384e ff8e55',
'0d2549 204488 386abb 6ba8e5 c5f8fb 6697c7 9cc6ee e6f4ff 88b2e5 b6daf5 6e95c9 fff8c8',
'26173e 4e2854 734068 a25672 e38c81 935574 c67379 fea074 b56874 d37a79 974c6c ffeaaa',
]
SUN=[(249,54,16),(164,70,18),(326,60,16),(192,56,16),(262,88,0),(290,55,18),(274,51,14),(163,75,29)]
PALE='fdf9d1'
BLUE='1f3960'
SAKURA=['994070','ef6c9a','ffa9bb','ffecd4']
SAND=['894946','b86047','e48b52','ffd16b','ffe390']
MARBLE=['374376','746b91','c69678','f0c87d','ffeba5']
PINE=['184858','307956','5d9d40','c3d65d']
ICE=['1a4166','2273b3','44a8de','87dffd','deffff']
FOAM='dcffff'
ROSE='eb4b42'


def sky(i):
    d,v=Sheet(),Sheet()
    a=l.a
    for y in range(0,132,3):
        col=mix(a[0],a[1],y/85) if y<85 else mix(a[1],a[2],(y-85)/47)
        d.box(0,y,512,3,col)
    x,y,r=SUN[i]
    if i>=4:
        for n in range(71):
            px,py=R(2,510),R(18,112)
            d.dot(px,py,a[5] if n%3 else a[6])
            if n%19==0:
                d.box(px-1,py,3,1,a[4])
                d.box(px,py-1,1,3,a[3])
                d.dot(px,py,PALE)
    if i!=4:
        d.egg(x+16,y,r+4,r+4,mix(a[1],a[6],.36))
        d.egg(x+16,y,r,r,a[6])
    if i not in (4,6):
        for n in range(5):
            l.cloud(v,9+R(0,30)+n*109,R(65,96),R(10,19) if i<4 else R(6,13))
        for n in range(23):
            x,y=R(6,470),R(28,96)
            v.box(x,y,R(9,34),1,a[pick([3,4])])
            if n%3==0: v.box(x+6,y-2,12,2,a[4])
    return d,v


def water(d,i,y,col=None):
    a=l.a
    d.box(0,y,512,37,col or a[10])
    d.box(0,y,512,1,a[11])
    for n in range(130):
        px,py=R(-5,512),R(y,y+30)
        d.box(px,py,R(2,18),1,mix(a[10],a[11],R(10,50)/100))
    center=SUN[i][0]+16
    for k in range(19):
        d.box(center+R(-12,8),y+k*2,R(1,13),1,a[11])


def coast_rock(d,x,y,w,h,p):
    d.poly(p[0],x-w,y,x-w+2,y-h//2,x-w//2,y-h+1,x+w//3,y-h,x+w-1,y-h//2,x+w,y)
    d.poly(p[1],x-w+3,y-1,x-w+4,y-h//2,x-w//2,y-h,x+w//3,y-h,x+w//4,y)
    d.poly(p[2],x-w+5,y-1,x-w+5,y-h//2+1,x-w//2,y-h,x+1,y-h-1,x+w//4,y-h//2,x-2,y-h//2-1,x-3,y-1)
    d.poly(p[3],x-w+6,y-h//2+1,x-w//2,y-h-1,x+w//3,y-h,x+w//3-2,y-h+3,x-w//3,y-h+4)
    if len(p)>4: d.box(x-w//2,y-h-1,w//2+1,1,p[4])
    for j in range(1,5):
        u=x-w*3//5+(j*(w//4))
        d.box(u,y-h//2+R(-2,2),R(2,6),1,p[2] if j%2 else p[3])
        d.box(u+3,y-h//2+3,1,R(1,max(1,h//3)),p[0] if j%2 else p[1])
    for n in range(max(3,w//2)):
        u=R(-w*2//3,w//2)
        t=R(3,max(3,h//2))
        d.box(x+u,y-t,R(1,4),R(1,3),p[1] if n%2 else p[2])


def palm(d,x,y,h,j=1):
    e=x+j*(h//6)
    for n in range(h):
        q=x+j*round((n/h)**2*(h//6))
        d.box(q-2,y-n,4,1,'653344')
        d.box(q-1,y-n,2,1,'ab6546' if n%4 else 'e39b56')
    for s in [-1,1]:
        for dist,arc,fall in ((10,8,-9),(17,8,-2),(16,4,4),(8,4,8)):
            dist=max(4,dist*h//26)
            for a in range(dist):
                k=a/dist
                v=y-h+round(fall*k-arc*k*(1-k)*3)
                u=e+s*a
                w=1+round(sin(k*pi)*4)
                d.box(u,v,1,w+int(a%4!=1),PINE[0])
                if a%4 or a<3:
                    d.box(u,v-1,1,w-1,PINE[2] if fall<1 else PINE[1])
                    d.dot(u,v-1,PINE[3] if fall<1 else PINE[2])
    d.egg(e,y-h+1,2,2,'83452f')
    d.dot(e-1,y-h,'ffb048')


def cove(d,m,i):
    for x in (32,116,297,435):
        r=R(35,70)
        d.poly(l.a[9],x-r,112,x-r//2,100,x-r//3,102,x,90,x+r,112)
    water(d,i,111)
    for k in range(8):
        m.box(0,123+k*4,512,4,mix('0798ce','8afdd5',k/8))
        for n in range(18): m.box(R(0,505),124+4*k+R(-1,1),R(2,14),1,'92efea')
    # A natural arch. Chisel the opening through its own plane so the sail can pass behind it.
    arch=Sheet()
    x=346
    p=['385189','706c85','db9663','ffd681','fff3ad']
    for j in (-1,1):
        coast_rock(arch,x+j*34,118,22,29,p)
        coast_rock(arch,x+j*22,103,24,28,p)
    coast_rock(arch,x+5,90,31,24,p)
    arch.egg(x,110,21,25,(0,0,0,0))
    arch.box(x-20,110,42,18,(0,0,0,0))
    for j in range(4): shrub(arch,x-R(3,17),68+R(-1,1),R(3,6),PINE[1:])
    d.paste(arch)
    for x,h in ((82,45),(122,34),(144,27),(173,15),(416,23),(444,30)):
        coast_rock(m,x,125,26,h,p)
        for j in range(4):
            shrub(m,x-10+j*5,125-h+R(0,2),R(3,6),PINE[1:])
    for x,y in ((141,96),(117,90)):
        l.mill(m,x,y)
        for j in range(4):
            a=.42+j*pi/2
            u=x+round(cos(a)*10)
            v=y-11+round(sin(a)*10)
            m.line(BLUE,x,y-11,u,v)
            m.line(PALE,x+round(cos(a)*4),y-12+round(sin(a)*4),u,v-1)
        m.egg(x,y-11,1,1,ROSE)
    for x in (103,136,384,420):
        m.egg(x,149,29,6,'fce19f')
        rock(m,x+11,148,12,p[1:])
        palm(m,x,144,R(23,35),1 if x<260 else -1)
        shrub(m,x-6,146,7,PINE[1:])
    for j in range(50):
        x=R(0,512)
        m.box(x,143+R(-3,4),R(2,16),1,'efffea')


def tree(d,x,y,r,colors):
    trunk='59344f' if colors is SAKURA else '483645'
    for sign in (-1,1):
        for n in [-1,0,1]:
            d.line(trunk,x+n,y,x+n+sign*2,y-r//2,x+n+sign*(r//2),y-r)
        shrub(d,x+sign*r//2,y-r,r//2,colors[:3])
    shrub(d,x-2,y-r-r//3,r//2+2,colors[1:])
    for j in range(r):
        d.box(x+R(-r,r),y-r+R(-r//2,r//4),R(1,3),1,colors[pick([2,3])])


def pagoda(d,x,y,r,col,lit):
    for n in range(3):
        w=r-n*2
        k=y-n*(r//2+2)
        d.box(x-w+3,k-r//2,w*2-5,r//2+1,col)
        for u in range(x-w+5,x+w-3,4): d.box(u,k-r//2+1,2,r//2-1,lit)
        d.poly(col,x-w-2,k-r//2-2,x-w+1,k-r//2-2,x,k-r,x+w-1,k-r//2-2,x+w+2,k-r//2-2,x+w-1,k-r//2,x-w+2,k-r//2)
        d.box(x-w+1,k-r//2,2*w-1,1,mix(lit,col,.61))
    d.box(x,y-2*r-10,1,9,col)


def cascade(d,m,i):
    p=['284778','3567a0','5784bf','83b7d4','b9e8da']
    for x in range(18,512,27):
        r=R(15,39)
        h=R(42,76)
        d.egg(x,118-h//2,r,h//2,l.a[9])
        d.box(x-r,118-h//2,2*r,h//2,l.a[9])
    for x,h,w in [(60,61,43),(123,77,33),(158,55,30),(270,49,37),(373,64,29),(404,86,30),(458,71,32)]:
        coast_rock(d,x,130,w,h,p)
        shrub(d,x-4,131-h,7,PINE[1:])
    water(d,i,125)
    for x,y,w in [(186,87,55),(278,102,66),(233,119,72),(345,87,38)]:
        d.box(x-w//2,y,w,134-y,p[1])
        d.box(x-w//2,y,w-4,133-y,p[2])
        for n in range(7): d.box(x+R(-w//2,w//2-4),y,R(1,4),R(5,132-y),pick(p[:3]))
        for j in range(5):
            q=x+R(-w//2+2,w//2-3)
            d.box(q,y+5,R(2,5),R(6,20),pick(p[1:3]))
        d.box(x-w//2-1,y-3,w+2,4,PINE[2])
        d.box(x-w//2,y-3,w-3,2,PINE[3])
    for x,y,r in ((180,114,9),(164,123,14),(243,111,7),(322,115,18),(280,130,11),(227,144,8),(298,138,12),(158,138,14)):
        rock(d,x,y,r,p[:4],1.8)
        shrub(d,x,y-r,6,PINE[:3])
    for x,y,w,end in [(194,86,17,119),(266,101,16,121),(219,118,26,136)]:
        for n in range(w):
            d.box(x+n,y,1,end-y,pick(['52bded','66e5f9','c5fdff','effeff']))
        d.box(x-2,y,w+4,2,FOAM)
        for j in range(7): d.egg(x+R(0,w),end,R(2,6),R(1,3),FOAM)
    pagoda(d,351,89,14,'3e3159','ffbc6e')
    for s in (-1,1):
        for j in reversed(range(5)):
            x=256+s*(70+j*13)
            y=141-j*7
            for u in range(-33,207):
                py=y+round(sin(u/14)*2)
                cut=max(0,5-(u+33)//3)
                m.box(x+s*u,py+cut,1,155-py,'397661')
                m.box(x+s*u,py+cut,1,5,'86c949')
                m.box(x+s*u,py+cut,1,2,'d8eb72')
            for u in range(5): m.box(x+R(-24,27),y+R(3,6),3,2,'6cbc42')
        for x in (112,138,168):
            tree(m,256+s*x,119-R(0,7),R(14,26),SAKURA)
        for x in range(75,184,9):
            shrub(m,256+s*x,R(142,151),R(6,10),PINE[:3])
    for j in range(13):
        x=R(184,329)
        m.box(x,143+R(-4,3),R(2,10),1,'e0fdf7')


def house(d,x,y,w,h,tile='396c9f',light='ffe8b1',shade='c78769',ink='573149'):
    d.box(x-w,y-h,w*2,h,shade)
    d.box(x-w+3,y-h,w*2-3,h,light)
    d.box(x-3,y-7,5,7,ink)
    for dx in (-w+4,w-4):
        d.box(x+dx,y-h+4,2,4,ink)
    d.box(x+w//3,y-h-6,3,7,shade)
    d.poly(ink,x-w-3,y-h,x-3,y-h-9,x+w-3,y-h-9,x+w+3,y-h)
    d.poly(tile,x-w-1,y-h-1,x-4,y-h-8,x+w-4,y-h-8,x+w+1,y-h-1)
    d.line('72b8dc',x-w-2,y-h-1,x-4,y-h-8,x+w-4,y-h-8)
    d.poly(light,x-w+1,y-h,x-w+7,y-h-6,x-w+12,y-h)
    d.dot(x-w+7,y-h-3,ink)


def orchard(d,m,i):
    for j in range(2):
        for x in range(0,570,37):
            r=R(30,71)
            h=R(32,64)-14*j
            d.egg(x,129,r,h,l.a[9-j])
    for x in range(18,512,5):
        if R(0,1):
            y=118+round(sin(x*.046)*4)
            d.poly('59887a',x,y,x+4,y-R(14,28),x+8,y)
    water(d,i,121)
    for x in range(13,520,13):
        if x>186 and x<268: continue
        shrub(d,x,117,R(9,16),PINE[:3])
    for x in (298,324,341,369,394):
        h=R(12,20)
        coast_rock(m,x,135,24,h,["234656","536c72","a1a483","c0c284"])
        house(m,x,136-h,R(11,17),R(10,18))
    for x in range(357,493,12):
        shrub(m,x,132,R(6,10),PINE[1:])
    m.box(306,122,22,12,'448dd2')
    for n in range(7): m.box(R(306,326),123,R(1,3),R(9,17),pick([FOAM,'68f9fa']))
    # A sunlit oak. The masses of leaves reach across planes, not the command strip.
    for k in (0,1):
        g=m if k else d
        g.poly('4f3445',110,141,124,121,130,74,148,71,141,116,154,136)
        g.poly('975041',122,136,129,108,132,76,142,76,136,100,139,128)
        g.line('d78244',128,131,134,109,134,91)
        for j in range(-2,3):
            g.line('643545',134+j,95,149+j,80,166+j,69)
            g.line('663548',136+j,97,126+j,90,106+j,69)
    for x,y,r in ((88,75,27),(117,71,33),(150,67,28),(177,81,18),(134,52,23),(111,57,19)):
        shrub(d,x,y,r,PINE[:3])
        shrub(d,x+4,y-7,r-2,PINE[1:])
        for j in range(3):
            px,py=x+R(-r//2,r//2),y+R(-9,4)
            d.box(px,py-1,1,4,PALE)
            d.box(px-1,py,4,1,PALE)
            d.dot(px,py,'ffb646')
    m.box(140,85,38,3,'563246')
    m.box(171,87,2,8,'784031')
    for j,w in enumerate([5,8,9,9,7,5]):
        m.egg(172,96+3*j,w,3,'7f3d38')
        m.egg(172,95+3*j,w-1,2,'ffaa32')
        m.box(171-w//2,94+3*j,w//2+2,1,'fff683')
    m.box(171,104,4,4,'572f39')
    for x in range(87,220,12):
        shrub(m,x,R(131,137),R(6,11),PINE[1:])
    for x in range(99,278,14):
        m.box(x,135,4,16,'71383a')
        m.box(x+1,135,2,14,'d58944')
    for y in (138,144):
        m.box(100,y,172,3,'71383a')
        m.box(100,y,172,1,'efb858')


def idol(d,x,y,r=1):
    # Sandstone keeper on a stepped plinth. Ears and eye slots survive in silhouette.
    p=['7d4352','9a5150','c97847','e89750','ffbd69','ffe599']
    d.poly(p[1],x-16,y,x-15,y-22,x-10,y-35,x-15,y-39,x-14,y-57,x-6,y-50,
           x+7,y-49,x+15,y-57,x+14,y-33,x+24,y-18,x+25,y)
    d.poly(p[3],x-11,y-1,x-12,y-18,x-9,y-34,x+4,y-38,x+16,y-19,x+21,y-1)
    d.poly(p[4],x-9,y-1,x-8,y-32,x+3,y-33,x+9,y-3)
    d.poly(p[4],x-14,y-38,x-13,y-54,x-8,y-49,x+8,y-48,x+13,y-53,x+11,y-35,x-8,y-32)
    d.poly(p[5],x-14,y-39,x-11,y-48,x+3,y-47,x+5,y-36,x-10,y-34)
    d.box(x-11,y-43,4,1,p[0]); d.box(x-1,y-43,4,1,p[0])
    d.box(x-6,y-41,3,2,p[0]); d.box(x-5,y-39,1,1,p[0])
    d.line(p[0],x-8,y-38,x-5,y-37,x-1,y-38)
    d.poly('28697a',x-11,y-33,x-4,y-30,x+12,y-35,x+14,y-31,x-5,y-24,x-12,y-29)
    d.egg(x-4,y-26,4,5,p[1]); d.egg(x-4,y-27,3,4,'ffde51')
    for j in (-11,1):
        d.box(x+j,y-15,7,15,p[3])
        d.box(x+j,y-13,4,12,p[5])
        d.egg(x+j+1,y-2,5,3,p[2])
        d.egg(x+j+1,y-3,4,2,p[5])
    for j in range(4):
        d.box(x-25-j*4,y+j*3,58+j*8,3,p[3-j%2])
        d.box(x-25-j*4,y+j*3,39+j*6,1,p[5])


def dunes(d,m,i):
    for j in range(3):
        for x in range(-40,520,123):
            q=x+40*j
            y=R(65,77)+j*16
            d.poly(SAND[2],q-121,140,q-74,y+17,q,y,q+104,140)
            d.poly('ffb964',q-95,132,q-73,y+17,q,y,q-2,y+6,q-24,y+14,q+10,y+31,q+13,135)
            d.line('ffe078',q-72,y+17,q,y,q-4,y+7)
    water(d,i,127)
    idol(d,330,116)
    for s in (-1,1):
        px=331+s*40
        d.box(px-3,91,8,26,SAND[1]); d.box(px-3,91,5,24,SAND[4])
        d.box(px-6,89,14,4,SAND[1]); d.box(px-6,89,14,2,SAND[4])
    for x,h in [(54,54),(78,72),(100,58),(130,38),(157,23),(416,29),(451,44),(487,62)]:
        coast_rock(d,x,126,21,h,SAND)
    for x in (89,111,144,173,417):
        y=125-abs(x-171)//3 if x<300 else 107
        m.box(x-17,y,37,138-y,SAND[2])
        m.box(x-10,y-13,19,13,'ffcb74')
        m.box(x-10,y-14,15,13,'ffe396')
        m.box(x-4,y-8,4,8,SAND[0]); m.box(x+2,y-10,2,3,SAND[0])
        m.box(x-4,y-20,3,7,'bf623e')
        m.box(x-3,y-20,2,6,SAND[4])
    for x,y,w in ((89,112,24),(123,120,19),(150,129,21),(163,134,25),(411,119,21)):
        m.poly(SAND[2],x-w,y,x+w,y,x+w+19,139,x-w-15,139)
        m.poly(SAND[3],x-w,y,x-1,y,x+w,137,x+2,140,x-w-8,138)
        m.box(x-w+2,y,w*2-4,2,SAND[4])
    for j in range(18):
        x=89+j*7
        m.egg(x,139+R(-1,3),R(9,20),R(2,6),SAND[3])
    for x,h in [(120,25),(184,32),(215,17),(372,26),(402,36)]:
        m.egg(x,140,32,7,'ffd571')
        palm(m,x,142,h,1 if x<250 else -1)
    for x in [236,276]:
        m.egg(x,143,18,4,SAND[4])
        m.box(x,111,2,32,SAND[1])
        m.poly('c8323f',x+2,111,x+16,114,x+11,124,x+1,122)
        m.box(x+6,114,2,6,'ffdd47')


def mushroom(d,x,y,w,h,p):
    # Lit from beneath. The cap sits off-centre toward the open water.
    s=1 if x<256 else -1
    t=y-h
    a=x+s*w//4
    d.poly(p[1],x-w//3,y,a-w//6,t-1,a+w//7,t-1,x+w//3,y)
    d.poly(p[2],x-w//5,y,a-w//7,t+2,a+1,t+4,x+2,y)
    d.line(p[3],x+1,y-3,a-1,t+3)
    d.egg(a,t,w,max(2,w//3),p[0])
    d.egg(a,t-2,w-2,w//2,p[1])
    d.egg(a-1,t-2,w-4,w//2,p[2])
    for j in [-2,1,4]:
        d.egg(a+j*w//7,t-w//4-2,max(1,w//10),max(1,w//15),p[3])
    d.egg(a,t+1,w-1,max(1,w//5),p[1])
    d.egg(a,t,w-2,max(1,w//5),p[3])
    for k in range(-4,5):
        u=round(a+k*w/5)
        v=t-round((1-abs(k)/6)*w/6)
        d.line(p[1],a,t+w//5,u,v)
    d.egg(a,t+w//5,w//7,max(1,w//10),p[2])


def cavern(d,m,i):
    far=['201d49','263671','22568c','2789ae']
    mid=['122042','283268','7253a1','ac68b5']
    glow=['1b3785','238ec2','40d0db','a4ffdf']
    for k in range(3):
        for x in range(-12,522,20):
            n=round(abs(x-256)*.19)+R(-6,13)
            y=127-n+k*9
            d.poly(far[3-k],x-24,131,x,y,x+8,y+2,x+26,131)
            top=round(abs(x-256)*.25)+R(3,25)-k*9
            d.poly(far[2-k],x-23,0,x+32,0,x+8,top,x+2,top+R(2,23),x-4,top+1)
    for j in range(6):
        x=252+j*2
        w=64-j*10
        r=72-j*12
        c=['163361','194476','1c5c97','2384a4','34b5bd','95ffdd'][j]
        d.egg(x,124,w,r,c)
        for n in range(9):
            u=x-w+n*2*w//8
            k=round(r*max(0,1-((u-x)/w)**2)**.5)
            d.poly(c,u-4,124-k+5,u,124-k-R(1,8),u+5,124-k+5)
    for x in range(88,480,28):
        if abs(x-254)<49: continue
        mushroom(d,x,123,R(10,17),R(19,43),['263571','225387','298dbc','4ab8e0'])
    water(d,i,123)
    for s in (-1,1):
        for x in range(45,265,13):
            px=256+x*s
            y=145-round(x*.20)+R(-6,6)
            d.box(px-8,y,17,153-y,mid[1])
            d.box(px-4,y+6,3,151-y,mid[0])
            rock(d,px,y+4,11,mid)
        mushroom(d,256+s*97,125,38 if s>0 else 34,60 if s>0 else 51,glow)
        for n in range(5):
            x=256+s*(73+n*28)
            mushroom(m,x,133-R(1,7),R(6,13),R(13,28),glow)
        for x in range(62,265,15):
            px=256+x*s
            y=151-R(0,11)
            m.box(px-9,y-4,19,155-y,mid[0])
            rock(m,px,y+6,R(11,19),mid)
            shrub(m,px,y-5,R(5,8),mid[1:])
        for n in range(4):
            mushroom(m,256+s*(84+11*n),146,5+n,10+n*2,glow)
    for x in range(200,305,7):
        if x%3:
            m.box(x,R(134,146),R(5,14),1,'56ced6')
    for x in range(0,512,9):
        h=R(5,18)+round(abs(256-x)*.16)
        d.poly('171637',x-9,0,x+16,0,x+3,h)
        if x%5==0:
            d.poly('45296c',x-10,0,x+7,0,x+1,h+11)
            d.line('8052ab',x+1,h+10,x+4,h//2)


def lantern(d,x,y,c,scale=1):
    d.box(x-2*scale,y-3*scale,4*scale,7*scale,'541838')
    d.egg(x,y,2*scale,3*scale,c)
    d.box(x-scale,y-2*scale,2*scale,5*scale,'ffd04b')
    d.box(x,y-2*scale,1,4*scale,'fff8a9')
    d.box(x,y+4*scale,1,2*scale,c)


def port(d,m,i):
    for x in range(-16,534,21):
        h=R(21,47)
        d.egg(x,133,33,h,l.a[8])
        if x%3==0: pagoda(d,x,123-h//2,11,'372859','fdb57d')
    for x in (184,214,231,343,313): pagoda(d,x,119,9,'35275e','cd8451')
    water(d,i,121)
    for s in (-1,1):
        for n in range(3):
            x=256+s*(119+n*31)
            y=118-[0,11,5][n]-(4 if s>0 else 0)
            m.box(x-23,y-21,48,31,'21193c')
            for j in range(4):
                u=x-18+j*11
                m.box(u,y-18,7,13,'9a4351')
                m.box(u+1,y-16,4,12,'ffe074')
                m.box(u+3,y-14,1,11,'f78444')
            m.box(x-20,y+4,42,4,'874a5b')
            if n!=0:
                pagoda(d,x,y-19,18 if s==1 else 16,'241c47','f6975d')
            else:
                pagoda(d,x-s*26,y-22,14,'3b3054','fcc17a')
            for z in (-19,19):
                m.box(x+z,y-22,3,31,'753654')
            m.poly('432951',x-31,y-24,x-22,y-22,x-1,y-32,x+21,y-23,x+27,y-25,x+25,y-20,x-26,y-20)
            m.box(x-27,y-21,52,2,'995366')
        for n in range(9):
            x=256+s*(89+n*17)
            m.box(x-9,128,22,4,'382042')
            m.box(x-9,128,22,1,'dd7554')
            m.box(x-2,118,5,29,'21143c')
            m.box(x,118,2,13,'854851')
            m.box(x-2,118,5,1,'ffb854')
    # A bridge and the two arcs of lanterns stop before the sails.
    for x in range(135,260):
        y=135-round(7*sin((x-135)/125*pi))
        m.box(x,y,1,6,'3b2044')
        m.box(x,y,1,2,'ed9252')
        if x%13==0:
            m.box(x-1,y-9,3,11,'7d3647')
            m.box(x-1,y-10,3,2,'f89b54')
        m.box(x,y-6,1,2,'b4443c')
    for x,y in [(135,73),(245,79),(334,86),(397,65)]:
        m.box(x-1,y,3,132-y,'452141')
        m.box(x-1,y,1,132-y,'984a4f')
        m.box(x-4,y,9,2,'cd764e')
    for a,b,ya,yb in ((135,245,74,80),(334,397,87,66)):
        for x in range(a,b):
            t=(x-a)/(b-a)
            y=round(ya+(yb-ya)*t+sin(t*pi)*13)
            m.dot(x,y,'2b1741')
            if x%13==2:
                m.box(x,y,1,4,'361939')
                lantern(m,x,y+6,ROSE,1 if x%2 else 2)
    for x in (94,381,436):
        tree(m,x,141,22,['532245','a03052','d44846','ff874d'])


def floe(d,x,y,r):
    d.egg(x,y+2,r,4,'1d6da9')
    d.egg(x,y,r,3,'7edded')
    d.egg(x-2,y-1,r-3,2,'f0ffff')


def ice(d,m,i):
    # Behind the crevasses is a second bank of ice, visible through the arch.
    for x in range(25,549,45):
        y=R(78,112)
        d.poly('2d6699',x-45,126,x-19,y+9,x+5,y,x+23,y+13,x+33,y+9,x+62,126)
        d.poly('5193bb',x-33,115,x-18,y+10,x+5,y,x-6,y+7,x-2,y+9,x-15,y+15)
    water(d,i,122)
    ridge=Sheet()
    outline=[(166,121),(193,116),(221,107),(240,84),(279,82),(294,69),
             (326,68),(320,51),(358,49),(388,54),(413,57),(432,52),(453,46),(515,48)]
    ridge.poly('2193d2',*[p for pt in outline for p in pt],515,122,166,122)
    for ((u,y),(v,z)) in zip(outline,outline[1:]):
        if u>=v: continue
        short=R(1,5)
        for j in range(u,v,7):
            top=y+round((z-y)*(j-u)/(v-u))
            h=max(0,121-top)
            if h<5: continue
            o=R(5,19)
            color=pick(['398fcc','62c3eb','64b8e5','4fa7e4','69cbeb'])
            ridge.poly(color,j,top+3,j+7,top+2,j+7-o,121,j-o,121)
            if j%2: ridge.line('84d6ee',j+3,top+4,j+3-o,121)
            if j%3==0:
                ridge.poly('2a79b7',j,121,j+4,121,j+6,top+h//2)
        ridge.poly('defaff',u,y,v,z,v,z+short,u,y+short+1)
        ridge.line('f5ffff',u,y,v,z)
        if v-u>14:
            ridge.poly('adebff',u,y+2,v-4,z+3,u+6,y+8)
    for a,w in [(248,21),(337,49)]:
        ridge.egg(a,122,w,w*4//5,'163f79')
        ridge.egg(a+5,126,w*3//4,w*2//3,'205b96')
        ridge.egg(a+10,127,w//2,w//2,(0,0,0,0))
        for n in range(14):
            u=R(a-w+4,a+w-4)
            k=round(w*.8*(max(0,1-((u-a)/w)**2)**.5))
            ridge.poly('83d8f8',u-2,121-k,u+2,121-k,u,121-k+R(2,9))
    ridge.box(0,123,512,24,(0,0,0,0))
    d.paste(ridge)
    d.poly('4db6e5',0,87,77,91,110,104,137,119,172,122,0,121)
    d.line(FOAM,0,87,77,91,110,104,137,119)
    for x in (31,58,89):
        d.poly('2a7cbd',x,120,x-8,96,x+6,99,x+13,120)
    for x in range(13,519,39): floe(m,x,R(128,148),R(6,14))
    for x,y in [(79,127),(112,145),(384,150),(410,140),(440,124),(468,115)]:
        rock(m,x,y,32,['172952','214376','335d91','8cddfa'],1.35)
        m.poly('b1efff',x-29,y-11,x-14,y-30,x+4,y-33,x+17,y-26,x+4,y-26,x-12,y-24)
        m.line(FOAM,x-24,y-17,x-14,y-30,x+4,y-33)
        if x in (79,440,410): l.pine(m,x-6,y-30,R(15,27),ICE[0],ICE[1],ICE[4])
    for x in range(384,512,13):
        rock(m,x,150,R(14,22),ICE[0:4])

def clockface(d,x,y,r,p):
    for k,col in zip([r+4,r+2,r,r-2,r-3,r-6,r-7],[p[0],p[2],p[4],p[0],p[1],p[4],p[0]]):
        d.egg(x,y,k,k,col)
    for n in range(12):
        a=n*pi/6
        j=r-6
        d.line(p[4],x+round(cos(a)*j),y+round(sin(a)*j),x+round(cos(a)*(r-2)),y+round(sin(a)*(r-2)))
        if n%3==0:
            d.egg(x+round(cos(a)*(r-4)),y+round(sin(a)*(r-4)),1,1,p[4])
    d.egg(x,y,2,2,p[4])


def wing(d,x,y,s,r,p):
    for k in range(4):
        u=x+s*(r-k*4)
        v=y+k*7-r//2
        d.poly(p[0],x,y+k*4,u,v,u-3*s,v+8,x,y+k*4+7)
        d.poly(p[3],x,y+k*4+2,u-2*s,v+2,u-5*s,v+6,x,y+k*4+6)
        d.line(p[4],x+2*s,y+k*4+2,u-2*s,v+2)


def aerie(d,m,i):
    p=['5e305c','79406a','b25d69','ed996a','ffda81']
    for x in (84,155,212,355,439):
        h=R(30,56)
        y=R(67,110)
        d.poly(p[1],x-14,y,x+13,y,x+4,y+13,x+2,y+h//2)
        d.box(x-14,y,27,2,p[3])
        d.box(x-5,y-5,11,6,p[2])
        d.box(x-1,y-12,3,7,p[3])
        d.box(x-5,y+2,2,h,p[4])
    for x in (124,152,257,285,360,388,416):
        y=96 if x<202 else 89
        d.box(x,y,6,140-y,p[1])
        d.box(x,y,2,33,p[3])
        d.box(x-2,y-5,10,6,p[1])
        d.box(x-2,y-5,10,2,p[4])
        d.box(x+6,y-4,24,5,p[1])
        d.box(x+6,y-4,24,1,p[3])
        d.poly(p[1],x+6,y,x+15,y,x+7,y+10)
        d.poly(p[1],x+28,y,x+16,y,x+27,y+10)
    for x in (297,355):
        d.box(x-10,74,19,58,p[1])
        d.box(x-10,74,3,56,p[3])
        d.box(x-8,80,4,30,p[0])
        d.box(x-9,66,15,9,p[0])
        d.poly(p[3],x-10,67,x-2,49,x+9,67)
    d.box(305,68,41,57,p[0])
    d.box(314,68,22,57,p[3])
    d.box(317,68,15,57,p[0])
    for s in (-1,1): wing(d,326+s*23,61,s,38,p)
    clockface(d,326,72,23,p)
    for x in range(215,317,6):
        y=139-round((x-215)*.4)
        d.box(x,y,6,9,p[0])
        d.box(x-2,y,8,2,p[4])
        if (x-215)%24==0: d.box(x+2,y+9,3,22,p[1])
    for x in range(0,556,42):
        y=R(137,151)
        l.cloud(m,x,y,R(9,19))
    for x in range(0,552,21):
        m.egg(x,R(147,153),24,12,pick([p[1],p[2]]))


def track(i):
    p=l.p
    d=Sheet()
    if i in (5,7):
        mid='84485e' if i==5 else '696288'
        light='ae6670' if i==5 else '958ca7'
        edge='573a5c' if i==5 else '464667'
        d.box(0,151,512,129,edge)
        for j in range(9):
            y=153+j*6
            for x in range(-14*(j%2),526,28):
                d.box(x,y,27,5,mid)
                d.box(x+1,y,24,1,mix(mid,light,.6))
                d.box(x+1,y+4,26,1,mix(mid,edge,.48))
                if i==5: d.box(x+R(0,11),y+3,R(4,15),1,light)
                if i==7: d.box(x+R(1,16),y+R(0,2),R(1,5),1,mix(mid,light,.6))
        tint=Sheet()
        tint.box(0,159,512,35,(*l.rgb(mid),125))
        d.paste(tint)
        d.box(0,151,512,2,light)
        for x in range(6,512,52):
            d.box(x,145,10,12,edge)
            d.box(x+1,146,7,9,mid)
            d.box(x-1,145,12,2,light)
            d.box(x-1,147,12,1,edge)
        return d
    d.box(0,153,512,127,p[6])
    for x in range(0,513,3):
        y=150+round(sin(x/29)*2)+R(-1,1)
        d.box(x,y,3,7,p[5])
        d.box(x,y,3,1,p[7])
        if R(0,6)==0 and i<3:
            l.tuft(d,x,y,4,p[5])
            d.box(x+1,y-3,2,1,p[7])
    color=p[8] if i!=6 else '91b4e0'
    if i==3: d.box(0,156,512,48,p[8])
    for x in range(0,512,3):
        y=168+round(1.4*cos(x*.07)+sin(x*.17))
        end=189+round(1.2*sin(x*.05)+cos(x*.12))
        if i==6:
            y-=7
            end+=6
        d.box(x,y,3,end-y,color)
        if x%6:
            d.box(x-2,y-R(0,1),R(4,9),2,p[8])
            d.box(x,end-1,R(2,7),2,p[9])
    for j in range(95):
        x,y=R(0,511),R(157,195)
        is_road=i==3 or 168<=y<=189
        choice=pick((p[9],p[10])) if is_road else pick((p[5],p[7]))
        d.box(x,y,R(2,9),1,mix(color,choice,.78) if is_road else choice)
    for x in range(5,512,13):
        if i<3:
            y=R(151,161)
            l.tuft(d,x,y,3,p[5])
            if x%2: l.bloom(d,x+3,y-2,p[11],True)
        if i in (3,4,6):
            rock(d,x,153,R(2,5),p[1:5])
    return d


def rim(i):
    d=Sheet()
    p=l.p
    d.box(0,201,512,79,p[1])
    if i in (5,7):
        pal=('532342','6f365a','ac5264','ed836e') if i==5 else ('191933','343354','6a6391','bcb8c7')
        d.box(0,199,512,6,pal[2])
        d.box(0,198,512,1,pal[0])
        d.box(0,199,512,1,pal[3])
        for x in range(-8,528,17):
            d.box(x,199,1,6,pal[1])
            d.box(x+1,199,1,4,pal[3])
        for x in range(11,520,43):
            d.box(x,196,9,13,pal[0])
            d.box(x+1,197,7,9,pal[2])
            d.box(x+1,197,7,2,pal[3])
    else:
        for x in range(0,514,4):
            y=199+round(sin(x*.1))+R(-1,1)
            d.box(x,y,4,8,p[2])
            d.box(x,y,4,2,p[4] if x%12 else p[3])
        for x in (77,109,196,305,384,437):
            rock(d,x,203,R(6,10),p[:4])
        for x in range(10,512,16):
            if i<3:
                l.tuft(d,x,201,5,p[3])
                if x%3: l.bloom(d,x+2,198,p[11],False)
            if i==4 and R(0,3)==0: mushroom(d,x,205,5,7,['211440','46257f','26779e','67f7ed'])
            if i==3: d.box(x+3,198,R(2,7),2,p[2])
    for y in range(217,282,21):
        for x in range(2,531,14):
            if i<3: shrub(d,x,y,15,p[:3])
            else: rock(d,x,y+6,R(8,19),p[:4])
    return d


ARTISTS=[cove,cascade,orchard,dunes,cavern,port,ice,aerie]


def world(i):
    l.rng.seed(61720+i*51)
    l.a=AIR[i].split()
    l.p=LAND[i].split()
    l.stage=0
    s,v=sky(i)
    d,m=Sheet(),Sheet()
    ARTISTS[i](d,m,i)
    # Each view covers the full viewport without depending on a moving cloud.
    sea=Sheet()
    sea.box(0,130,512,29,l.a[10] if i!=7 else '7d3969')
    sea.paste(d)
    d=sea
    return [s,v,d,m,track(i),rim(i)]


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--check',action='store_true')
    p.add_argument('--proof')
    args=p.parse_args()
    panel=Sheet(960,824)
    for i in range(8):
        target=Sheet(512,684)
        preview=Sheet(480,206)
        for layer,(y,h,o) in zip(world(i),STACK):
            target.im.paste(layer.im.crop((0,y,512,y+h)),(0,o))
            preview.im.alpha_composite(layer.im.crop((16,y,496,y+h)),(0,y))
        panel.paste(preview,i%2*480,i//2*206)
        key='field_'+str(i+8)
        if args.check: l.check(key,target)
        else: target.save(key)
    if args.proof: panel.im.save(args.proof)
    print('Voyage: eight coastal strips on a 512 x 684 atlas grid.')
