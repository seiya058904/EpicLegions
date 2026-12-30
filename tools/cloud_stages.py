"""The six theaters of the Cloud Court in the military book."""
from math import sin,cos,pi
from cabinets import dais
from landscape import Sheet, R, mix, pine, tower, beacon
from heraldry import GOLD,LIT,INK

LIGHT='fff9df'
SKY=[
    '1779b8 70e2df 518dc2 3770a6 284f95 ffe5ac fffff0',
    '0e1650 7179e1 4852a6 333d89 2651a2 a7cbff fffdfc',
    '6958ad ffadc6 bf789f 733e91 8d437d ffd696 ffefc2',
    '161649 5952ba 312960 21194a 652956 ff9c34 ffd882',
    '7257bf ffdd85 9671b0 86588a 764053 f89d3b fffabb',
    '6e1434 ff7531 95213e 421537 301834 e45a29 ffd468']
PODIUM=[
    '402243 9a3541 da712d ffad41 fff49b',
    '1f2650 5963b8 a77899 ffbe72 fff8b0',
    '471e56 8e3c7a e97d57 ffa36c ffeed1',
    '241737 571d46 a75941 ffba50 fffbba',
    '42233b 8e4144 db7540 ffd479 fffcb4',
    '180e28 510e39 b53d39 e87323 ffe75a']


def star(d,x,y,r,c=LIGHT):
    d.line(c,x-r,y,x+r,y)
    d.line(c,x,y-r-1,x,y+r+1)
    if r>2: d.egg(x,y,1,1,'ffffed')


def cloud(d,x,y,w,colors):
    for dx,size in [(0,1.),(-1,.71),(1,.69),(-1.7,.4),(1.65,.38)]:
        r=max(2,round(size*w))
        ax=x+round(w*dx*.94)
        for j,c in enumerate(colors):
            d.egg(ax,y-round(j*w*.14),r,max(1,int(r*.78)),c)


def palace(d,x,y,w,p):
    # White gate and a little bit of the underside of its floating island.
    d.poly(p[3],x-w*2,y,x,y+w*2,x+w*2,y)
    d.poly(p[2],x-w*2,y,x-1,y+w*2,x+2,y)
    beacon(d,x,y-1,w,p[2],p[5],p[3],p[6])
    d.box(x-w*2,y-1,4*w,2,p[6])


def festival(d,p):
    for x,y,r in [(6,26,17),(44,43,12),(93,50,11),(149,18,13),(175,39,16),(101,12,6)]:
        cloud(d,x,y,r,['68b7db','bde7e8','fff8de'])
    for x,y,w in [(51,57,6),(142,43,7),(71,37,4),(121,22,3)]:
        palace(d,x,y,w,p)
    for s in [1,-1]:
        x=23 if s==1 else 169
        for i in range(7):
            u=x+s*i*7
            v=19+round(i*3-.17*i*i)
            d.line('5e3245',u,v,u+7*s,v+2-int(i>3))
            d.poly('ffb52b' if i%2==0 else LIGHT,u,v+1,u+s*3,v+6,u+s*5,v+2)
        tower(d,x,99,18,57,'db8e6e','ffefb7',p[3],p[6])
        d.box(x-1,13,2,11,'a84237')
        d.poly('ff981f',x,12,x+13*s,15,x,18)
        d.line('fff19b',x,12,x+11*s,15)
        for j in range(3):
            t=x-25*s+j*17*s
            d.box(t-9,64-j*3,19,40,'c66b5d')
            d.box(t-8,65-j*3,16,40,'ffd9a0')
            d.box(t-6,70-j*3,13,35,p[3])
            d.egg(t,72-j*3,6,6,p[3])
            d.box(t-9,63-j*3,18,3,LIGHT)
        q=x-14*s
        d.box(q-2,7,4,70,INK)
        d.box(q-1,8,2,65,GOLD)
        d.egg(q,7,4,4,INK)
        d.egg(q,7,3,3,GOLD)
        d.box(q-8,14,17,33,INK)
        d.box(q-7,15,15,30,GOLD)
        d.box(q-6,16,13,28,'1c409c')
        star(d,q,29,5,'ffce2f')
        cloud(d,x-15*s,92,19,['637ecf','ceeaef','fff6dc'])


def snow(d,p):
    for i in range(43): d.dot(R(0,191),R(1,44),p[-1])
    for x in range(0,192,2):
        y=round(16+5*sin(x*.073)+4*cos(x*.14))
        h=round(8+4*sin(x*.086)+2*cos(x*.25))
        for j,c in enumerate(['174690','207abe','369fac','5ee5b5','c3ffb2']):
            d.box(x,y-h+j*h//4,2,max(1,h-j*h//4),c)
    for x,y in [(48,34),(128,36),(92,46)]:
        d.poly(p[2],x-50,70,x,y,x+47,70)
        d.poly(p[3],x-29,64,x,y,x-8,58,x-1,54,x+8,70)
        d.poly('e7eaff',x-15,y+11,x,y,x+17,y+12,x+5,y+7,x,y+9,x-1,y+4)
    d.box(0,60,192,42,p[5])
    for x in range(0,192,8): d.egg(x,R(60,64),10,4,LIGHT)
    for x,h in [(5,50),(19,59),(27,37),(59,25),(135,26),(188,64),(171,50),(158,31)]:
        pine(d,x,71,h,'171e57','304597',LIGHT)
    for x in [25,166]:
        d.box(x,29,2,30,'30366d')
        d.poly('3465db',x+2,29,x+19,33,x+1,40)
        star(d,x+7,34,2)
        d.egg(x,74,27,26,p[3])
        d.egg(x,73,25,24,p[5])
        for y in range(0,4):
            r=[11,17,22,25][y]
            d.box(x-r,49+y*6,2*r,4,p[6])
            for z in range(x-r,x+r,10): d.box(z,49+y*6,2,5,p[5])
        d.egg(x,68,8,8,p[3])
        d.box(x-8,68,17,12,p[3])
        d.egg(x,69,6,6,'ff813a')
        d.box(x-6,68,13,12,'ffde67')
        d.box(x-2,65,1,11,LIGHT)
        for j in [-16,12,25,-27]: cloud(d,x+j,82,7,[p[2],p[5],p[6]])


def arch(d,p):
    for layer in range(3):
        for x in range(0,210,27):
            colors=[['d979aa','ffa5ad','fff1c7'],['a067ab','ed9fc2','ffccbd'],['9955a3','dd83ac','ffa6a4']][layer]
            cloud(d,x,R(15,38)+layer*24,R(7,13),colors)
    for u,v,w in [(48,41,4),(139,36,4),(160,50,3)]:
        palace(d,u,v,w,p)
    for s,x in [(1,27),(-1,164)]:
        for j in range(3):
            d.poly(p[4],x,49+j*6,x-s*23,33+j*7,x-s*14,47+j*6,x,55+j*6)
            d.poly(p[6],x,49+j*6,x-s*22,34+j*7,x-s*14,46+j*6,x,53+j*6)
        for r,c in [(49,p[4]),(47,p[6]),(44,p[5]),(42,'bd7a8b')]:
            for n in range(60):
                t=pi*.34*n/59
                d.egg(round(x+s*(53-r*cos(t))),round(56-r*sin(t)),2,2,c)
        for u,h in [(x,40),(x+25*s,72)]:
            d.box(u-6,h,13,41,p[4])
            d.box(u-4,h,9,39,p[5])
            d.box(u-3,h,4,41,p[6])
            d.box(u-8,h-3,17,7,p[3])
            d.box(u-7,h-2,15,3,p[6])
        cloud(d,x,88,19,['945688','ef98bc','ffe4cf'])


def studio(d,p):
    d.box(0,0,192,102,'24183c')
    for x in [62,96,130]:
        for r,c in [(18,'a25151'),(16,'ffb658'),(15,'392960'),(14,'162d70')]:
            d.egg(x,28,r,r+11,c)
            d.box(x-r,28,2*r+1,48,c)
        for i in range(7):
            d.box(x-14,27+i*6,29,6,mix('162d70','9f60bf',i*.138))
        d.box(x,8,1,58,'bf6857')
        d.box(x-14,39,29,1,'de836d')
        star(d,x,23 if x!=96 else 15,4,p[6])
        for k in range(6):
            z=x-13+k*5
            h=R(49,62)
            d.box(z,h,5,70-h,'271e50')
            d.poly('271e50',z,h,z+2,h-6,z+4,h)
            d.box(z+2,h+1,1,2,GOLD)
    d.box(0,67,192,36,INK)
    d.box(0,68,192,4,'9b4358')
    d.box(0,73,192,29,'661d45')
    for s,x in [(1,0),(-1,191)]:
        for k in range(4):
            d.poly('470e3e',x,0,x+s*(70-k*14),0,x+13*s,43,x+26*s,88,x,88)
            d.poly(['8f1c46','bc224e','e33650','ff6152'][k],x,0,x+s*(64-k*14),0,x+10*s,40,x+20*s,88,x,88)
        d.box(x+s*7-6,39,14,5,GOLD)
        d.box(x+s*7-5,39,12,2,LIT)
    for x,h,c in [(30,32,'eb3957'),(49,19,'f4976c'),(160,28,'5e80de')]:
        d.box(x-8,80-h,17,h,INK)
        for j in range(h//3):
            d.box(x-7,80-h+j*3,15,2,c)
            d.box(x-6,80-h+j*3,4,1,mix(c,LIGHT,.55))
        for y in [76-h,77]:
            d.box(x-10,y,21,5,INK)
            d.box(x-9,y+1,19,3,GOLD)
            d.box(x-8,y+1,11,1,LIT)
    for x in [142,176]:
        d.box(x-2,56,5,17,LIGHT)
        d.box(x-5,71,11,2,GOLD)
        d.poly('ff8538',x,42,x-4,52,x,56,x+4,52)
        d.egg(x,52,2,3,LIT)

def harvest(d,p):
    for i in range(12):
        cloud(d,R(-4,197),R(3,41),R(5,11),['eb93a1','ffbc9c','fff3d5'])
    d.egg(122,53,16,16,'fff6a9')
    for j in range(3):
        for x in range(192):
            y=round(58+11*j+sin(.068*x+1.4*j)*5)
            d.box(x,y,1,100-y,[p[2],p[3],p[4]][j])
    for x,h in [(5,16),(60,10),(134,12),(183,26)]: pine(d,x,68,h,p[4],p[3])
    for x,h in [(32,34),(56,17),(141,12),(165,33)]:
        y=68-h
        r=round(h*.65)
        d.poly(p[4],x-r//3-2,74,x-r//4,y,x+r//4,y,x+r//3+3,74)
        d.poly('fff2b4',x-r//3,73,x-r//5,y,x+r//5,y,x+r//3+1,73)
        d.poly('a92d47',x-r//2,y+4,x,y-r//2,x+r//2,y+4)
        d.box(x,h//4+y+2,2,4,p[4])
        for k in range(4):
            a=k*pi/2+.69
            for q in range(r):
                w=round(3*q/r)
                u=x+round(cos(a)*q)
                v=y+round(sin(a)*q)
                d.box(u-w-1,v-w-1,w*2+3,w*2+3,INK)
            for q in range(2,r):
                w=round(3*q/r)
                u=x+round(cos(a)*q)
                v=y+round(sin(a)*q)
                d.box(u-w,v-w,w*2+1,w*2+1,'ffb879')
                if q%4!=2: d.box(u-w+1,v-w+1,w*2,w*2,'ffffdd')
        d.egg(x,y,3,3,INK)
        d.egg(x,y,2,2,GOLD)
    for y in range(64,104,3):
        for x in range(0,192,2):
            v=y+round(11*sin(pi*x/192))
            j=R(-5,1)
            d.box(x,v+j,3,6,['c35438','ea7529','ff9a29'][R(0,2)])
            d.box(x,v+j,2,2,['ffaf37','ffde55','fff794'][R(0,2)])


def shrine(d,p):
    d.egg(104,27,26,26,'f55536')
    d.egg(104,27,23,23,'ffa242')
    d.egg(104,27,19,19,'fff08b')
    for i in range(30):
        u,v=R(0,191),R(0,56)
        d.line('ffca55',u,v,u+2,v-2)
    for x in range(0,193,3):
        d.box(x,R(52,64),3,52,p[2])
    for x in [9,52,140,182]:
        y=35 if x in [9,182] else 58
        d.box(x-6,y,13,44,p[3])
        d.box(x-4,y,2,40,p[5])
        d.box(x+1,y,2,40,p[2])
        d.box(x-8,y,17,3,p[6])
        d.box(x-9,y-4,19,4,p[3])
        d.poly('ff981b',x-5,y-5,x-3,y-11,x,y-17,x+4,y-10,x+4,y-5)
        d.egg(x,y-7,2,3,LIT)
    for s,x in [(1,28),(-1,163)]:
        d.box(x-9,62,19,32,p[4])
        d.box(x-10,63,21,3,p[3])
        d.box(x-4,66,6,14,'713044')
        d.poly(INK,x-19,51,x+19,51,x+11,65,x-12,65)
        d.poly(p[3],x-15,55,x+16,55,x+9,61,x-9,61)
        d.box(x-17,52,34,2,GOLD)
        for n,c in enumerate(['ed3328','ff7e1c','ffee75']):
            d.poly(c,x-13+n*3,50,x-13+n*3,39+n*3,x-9+n*3,43+n*2,x-2,26+n*7,x+3,40+n*2,x+10-n*3,30+n*8,x+13-n*3,50)
        d.line(p[3],x-27*s,38,x-18*s,21,x+12*s,1)
        for k in range(18):
            u=x+R(-25,23)*s
            v=R(-6,9)
            d.egg(u,v,6,6,p[3])
            d.egg(u,v-2,6,5,['b92432','d32b26','ff6a18'][k%3])
        for j in range(4):
            u=x+28*s+s*j*6
            d.box(u,82-j*4,56,3,p[2])


def plate(i):
    d=Sheet(192,102)
    p=SKY[i].split()
    for y in range(0,102,3): d.box(0,y,192,3,mix(p[0],p[1],min(1,y/72)))
    [festival,snow,arch,studio,harvest,shrine][i](d,p)
    return dais(d,PODIUM[i].split())
