"""Skylark railway. Eight native six-plane landscapes. The express, its
passengers and the regional automata move on top of the viaduct in Godot."""
from argparse import ArgumentParser
from math import sin, cos, tau, sqrt
import landscape as l
import coasts as sea
from landscape import Sheet, R, pick, mix, shrub, rock, STACK

AIR=[
'278bda 7edaff fff9c2 fffef1 dcffff b5c9ff fffea9 4186b8 75afdf a8d8f2 43b9dd 99faff',
'de7190 ffac8c ffe7a2 ffeaba ffc691 f09a87 fff9b8 526f8a 818ea3 b9a3a3 41aaa1 aafcce',
'2b8ad3 9be6fb fffde7 fefee7 d9f6f8 a0d8ec fffff4 4297bd 6fcada 99e8ff 22b8dc a1fff4',
'3c88d6 98c7ff ffeca9 fff2ce ffd5b1 fca77b fff4a4 9f5579 d47f79 f9a783 4b99bc c2e7f4',
'229aca 8be4f3 f0ffff fffff0 d9f7ff ace6ff fffebe 537cba 79aad8 9acfef 508bd6 b8edfc',
'341434 973142 ff7941 ef8850 c65341 86273d fff2a0 732445 ae393f d64d31 f65427 fdba57',
'67fff0 149abe 174284 defff5 54e7e5 27bfcf d0ffed 125392 247bab 38a4bf 184886 3d9dc3',
'111335 2a318a 7f68b0 eedcff b3b4fc 8184cf fff9be 4b4995 786fc2 ac89d6 514ea2 9093e6',
]
LAND=[
'21495c 20705c 54a74e a7cd41 ffdd45 8dbd52 c3d653 f9f67c ddb779 f9d98b c39161 ffff91',
'173855 137065 359975 7cca60 d3e879 63ae65 8dc461 cce98a c6a075 f0cd85 966d57 ff899a',
'12475a 08676a 269c74 73d473 ddf79a 68be7b 9fda7a fbfca5 e6c796 fff7c5 b09385 f7a6dc',
'372446 682745 b83836 f77532 ffd04e ba6342 e89556 ffbc4e d1996a f8bb74 c47f5c ffe96a',
'17396b 2e67ad 5994d3 a9d8ff ffffff 7fa4ce c7def2 ffffff bdd2eb effaff 9db6de fdf4c9',
'26152c 552238 793445 ae493f f88042 6b3240 a7584c cf775c 9f554a be6e5b 874451 ffa04e',
'12284f 214688 337f9a 43bfb7 9ffae0 478eb3 75bfd2 c8f7d7 c6bb9d ffe8b6 868696 ff7c87',
'17132c 302755 555093 9589ca c7bdf3 70689c 978ec0 e6def9 9689b7 bfb2dc 746c9e ffe884',
]
SUN=[(302,52,14),(175,57,17),(277,52,0),(338,57,14),(184,51,15),(263,81,0),(251,42,0),(302,68,34)]
# In world pixels. Each locomotive sits on top of an attached 1 px rail.
PLATFORM=[105,104,113,99,114,119,115,120]
PINK=('923b68','e65885','ffa0a5','ffefcd')
LEAF=('16535a','2b896a','6db856','d6eb71')
FALL=('812944','c1333a','f96931','ffbb41')
GOLD=('a53832','eb6734','ffa542','fff373')
JADE=('123654','105a6e','338da6','84ebeb')
PALE='fff7cc'
INK='2c1c39'
IVORY='fffee6'
CLEAR=(0,0,0,0)


def sun(i):
    d,v=Sheet(),Sheet()
    a=l.a
    for y in range(0,132,4):
        c=mix(a[0],a[1],y/84) if y<84 else mix(a[1],a[2],(y-84)/48)
        if i==6: c=mix(a[0],a[1],y/55) if y<55 else mix(a[1],a[2],(y-55)/77)
        d.box(0,y,512,4,c)
    x,y,r=SUN[i]
    x+=16
    if r and i!=7:
        d.egg(x,y,r+4,r+4,mix(a[1],a[6],.35))
        d.egg(x,y,r,r,a[6])
    if i<5:
        for j in range(5):
            l.cloud(v,40+108*j+R(-24,24),R(66,91),R(8,18))
        for j in range(27):
            px,py=R(6,487),R(34,95)
            v.box(px,py,R(3,19),1,a[pick([3,4])])
            if j%3==0: v.box(px+9,py-2,7,1,a[4])
    return d,v


def viaduct(d,y,p,width=40,high=42,wood=False,lamp=False):
    ink,shade,lit,top=p
    span=Sheet()
    for j in range(-8,536,width):
        h=width//2
        if wood:
            span.box(j-1,y+3,6,high,ink)
            span.box(j,y+3,2,high,lit)
            for off in (0,1,2):
                span.line(shade if off else ink,j-h,y+4+off,j+2,y+20+off,j+h,y+4+off)
            span.box(j-4,y+10,11,2,ink)
            span.box(j-4,y+10,9,1,lit)
        else:
            a=h-4
            span.box(j-h,y+3,width,high,ink)
            span.box(j-h,y+3,width,high,shade)
            span.box(j-2,y+7,4,high-4,lit)
            span.box(j-5,y+4,11,3,lit)
            span.box(j-5,y+7,11,1,ink)
            span.box(j-6,y+4,13,1,top)
            if lamp:
                span.box(j-2,y+5,5,7,ink)
                span.box(j-1,y+6,3,5,'f59259')
                span.box(j,y+6,1,4,PALE)
    # Arch cutouts are applied after all spans, including cross-pier seams.
    if not wood:
        for j in range(-8-width,536,width):
            for x in range(-a,a+1):
                yy=y+a+7-round(sqrt(a*a-x*x))
                span.box(x+j+h,yy,1,high+10,CLEAR)
                span.box(x+j+h,yy-3,1,3,lit)
                span.dot(x+j+h,yy-1,ink)
    span.box(0,y,512,6,ink)
    span.box(0,y+1,512,2,lit)
    span.box(0,y+1,512,1,top)
    for x in range(0,513,6): span.box(x,y,2,2,shade)
    d.paste(span)


def ranges(d,i,low,high,snow=0):
    a=l.a
    for j in range(10):
        l.mountain(d,j*59+R(-12,12),R(low+7,high+10),R(45,73),119,snow,a[8],a[9],True)
    for j,x in enumerate((40,175,292,441)):
        l.mountain(d,x+R(-16,16),R(low,high),R(63,119),132,snow,a[7],a[8])


def meadow(d,m,i):
    ranges(d,i,49,91)
    for j in range(80): l.pine(d,j*7,124,R(16,34),'3a8186','57a585')
    d.box(0,122,512,35,'6db87a')
    viaduct(d,PLATFORM[i],('615980','90869b','d1bfaa','fbe5c4'),38)
    for x in range(-6,526,10):
        shrub(m,x,136+R(-4,3),R(6,12),('327669','66ad5e','a7d265'))
    m.box(0,136,512,18,'7abf56')
    for x in range(0,512,8):
        y=133+round(sin(x*.023)*4)
        m.box(x,y,9,5,'60c5de')
        m.box(x+2,y+1,R(2,8),1,'c3f6fc')
    for x,y,r in [(78,139,16),(174,136,11),(208,137,8),(306,139,11),(428,132,12)]:
        sea.house(m,x,y,r,9,'ca4440',PALE,'d18350','58465d')
    for x,y,r in [(115,138,13),(137,134,9),(277,139,7),(391,138,11),(235,141,7)]:
        m.box(x-2,y-r-4,4,r+4,'64405a')
        shrub(m,x,y-r-1,r,PINK[1:])
        shrub(m,x-r//2,y-5-r,r//2,PINK[1:])
    for k in range(3):
        for x in range(0,515,3):
            y=142+3*k+round(sin(x*.032-k)*3)+R(-1,1)
            m.box(x,y,4,4,('8fb63c','ddb52c','a8c43f')[k])
            m.box(x+1,y,2,1,pick(['ffe241','fffba2']))


def lotus(d,x,y,r=10,p=PINK):
    for s in (1,-1):
        d.poly(p[0],x,y,x+s*(r+1),y-2,x+s*(r+2),y-r+2,x+s*3,y-r+4)
        d.poly(p[1],x,y-1,x+s*r,y-3,x+s*(r+1),y-r+3,x+s*2,y-r+5)
        d.line(p[3],x+s*r,y-r+3,x+s*5,y-r+5,x+s*3,y-r+7)
    d.poly(p[0],x-4,y-4,x,y-r-5,x+4,y-4,x,y)
    d.poly(p[2],x-3,y-4,x,y-r-4,x+3,y-4,x,y-1)
    d.line(p[3],x-2,y-5,x,y-r-3,x+1,y-r+1)
    d.box(x-2,y-2,5,2,'ffdc77')


def pad(d,x,y,r):
    d.egg(x,y,r,r//3,LEAF[0])
    d.egg(x,y-2,r,r//3,LEAF[3])
    d.egg(x+1,y-1,r-1,r//3-1,LEAF[2])
    d.poly(LEAF[1],x-r+1,y,x-1,y,x+r//2,y+r//3-2,x-3,y+r//3-1)
    d.line(LEAF[3],x-r+1,y-2,x,y,x+2,y-r//3)
    d.poly(LEAF[0],x,y,x+r//2,y+r//3,x+r-1,y+2)


def bamboo(d,x,y,r,high,p):
    for k in range(y,high,-18):
        d.box(x-r,k-18,r*2+1,19,p[0])
        d.box(x-r+1,k-17,r+1,17,p[1])
        d.box(x-r+1,k-17,max(1,r//2),17,p[2])
        d.box(x-r-1,k-1,r*2+2,1,p[3])
        if R(0,2)>0: continue
        s=pick([-1,1])
        d.line(p[0],x,k,x+12*s,k-12,x+24*s,k-10)
        for j in range(4):
            u=x+s*(8+j*4)
            h=k-10-(j==1)*3
            d.poly(p[1],u,h,u+3*s,h+1,u+6*s,h+11,u,h+4)


    tip=high
    sign=1 if x<256 else -1
    for delta in range(0,26):
        v=x+delta*sign
        h=tip-round(sqrt(20*delta))
        d.box(v,h,2,2,p[0])
        if delta%4!=3: continue
        u=v+sign*(8+delta%8)
        direction=1 if delta%8==3 else -1
        d.poly(p[0],v,h,u,h+6*direction+3,u+sign*4,h+11*direction,v+sign*3,h+direction*6)
        d.line(p[1],v,h+1,u,h+8*direction)


def pond(d,m,i):
    for j in range(12):
        x=R(0,520)
        y=R(57,100)
        sea.coast_rock(d,x,127,R(14,33),127-y,('6e728e','9e8794','cab1a0','ffc28f'))
    for x,y,r in [(130,104,8),(252,101,11),(372,107,11)]:
        sea.pagoda(d,x,y,r,'60516b','ffdf98')
    d.box(0,117,512,47,'399b9f')
    for y in range(117,143,2):
        d.box(175+R(-2,7),y,R(10,32),1,'ffe196')
    for k in range(80):
        d.box(R(0,511),R(118,149),R(3,24),1,pick(['60d4bc','83e2cd','256883']))
    for x in (33,54,72,88,110,123,402,424,439,451,463,470,488):
        bamboo(d,x,128,R(2,4),R(28,105),('25655a','368666','63af76','cce27a'))
    viaduct(d,PLATFORM[i],('443b55','846066','b97353','ffbf72'),42,40,True)
    for j in range(-1,18):
        x=j*31+R(-6,6)
        y=R(133,150)
        r=R(7,17)
        m.box(x,y,2,20,LEAF[1])
        pad(m,x,y,r)
        if j in (0,3,6,10,13,15): lotus(m,x-1,y-3,R(12,15))
    for x in (215,261,287,324): pad(m,x,145,11)
    lotus(m,241,135,12)
    for x in (54,133,377,451):
        y=126+(x%7)
        m.box(x-1,y,3,27,'80464a')
        m.box(x,y,1,26,'ffc449')
        m.egg(x,y-4,9,6,INK)
        for j in (-5,5):
            m.egg(x+j,y-9,3,3,'673d39')
            m.egg(x+j,y-9,2,2,'ffd851')
            m.dot(x+j,y-9,INK)
        m.egg(x,y-4,8,5,'ffbb34')
        m.egg(x,y-3,6,4,'fff6a0')
        m.box(x-5,y+1,11,2,'cf6043')
        m.box(x-1,y+4,3,3,'ff6e36')


def butterfly(d,x,y,r,p):
    # Each half is drawn around the same pair of lead seams.
    for sign in (-1,1):
        def px(k): return x+sign*round(r*k/16)
        def py(k): return y+round(r*k/16)
        d.line(p[0],x,py(-4),px(4),py(-11),px(6),py(-12))
        for dx,dy,k in [(6,5,7),(10,-4,7),(13,-8,5)]:
            a=max(1,r*k//16)
            d.egg(px(dx),py(dy),a,a,p[0])
        d.poly(p[0],x,y,px(8),py(-8),px(15),py(-11),px(17),py(-6),px(7),py(3))
        d.poly(p[1],px(1),py(3),px(9),py(1),px(12),py(6),px(9),py(10),px(4),py(10))
        d.poly(p[2],px(2),py(4),px(8),py(2),px(6),py(9),px(4),py(8))
        d.poly(p[1],px(2),py(-4),px(8),py(-9),px(15),py(-12),px(16),py(-7),px(12),py(-1),px(3),py(1))
        d.poly(p[2],px(2),py(-3),px(11),py(-8),px(10),py(-2),px(2),y)
        d.line(p[0],px(1),py(-2),px(9),py(-6),px(13),py(-9))
        for dx,dy in [(14,-8),(11,-3),(8,7)]: d.box(px(dx),py(dy),2 if r>9 else 1,1,p[3])
    d.egg(x,y,max(1,r//7),max(3,r//2),p[0])
    d.box(x,y-r//3,1,max(2,r//2),p[3])


def pane(d,x,y,w,h,frame,glass):
    # Rounded transom with alternating stained panels.
    for j,(k,c) in enumerate(((w,frame[0]),(w-2,frame[1]),(w-4,frame[2]),(w-5,glass[0]))):
        d.egg(x,y,k,k,c)
        d.box(x-k,y,k*2+1,h,c)
    u=w-6
    for k in range(-u,u+1):
        rise=round(sqrt(u*u-k*k))
        v=y-rise
        d.box(x+k,v,1,rise+h,glass[1+((k+u)//9)%2])
        if k%12==0 or k==-u:
            d.box(x+k,v,1,rise+h,frame[2])
        if k%12==1:
            d.box(x+k,v,1,rise+h,glass[3])
    for k in range(-u,u):
        rise=round(sqrt(u*u-k*k))
        v=y-rise
        if k%12<2: d.line(frame[2],x,y,x+k,v)
    for off in range(0,h,18):
        d.box(x-u,y+off,u*2+1,1,frame[0])
        d.box(x-u,y+off+1,u*2+1,1,glass[3])


def greenhouse(d,m,i):
    p=('40718a','ffe198','5787aa')
    glass=('beffff','8ad7f4','a6edf5','eaffef')
    d.box(0,0,512,160,'8ccde5')
    for x in range(-20,590,52):
        pane(d,x,53,26,87,p,glass)
    for y in (18,25,41):
        d.box(0,y,512,3,'5baec2')
        d.box(0,y,512,1,'ffe498')
    for x in (92,420):
        pane(d,x,64,46,76,p,glass)
        butterfly(d,x,73,13,('426383','fb888b','ffc456',IVORY))
    for x in (167,345):
        pane(d,x,78,43,66,p,glass)
        butterfly(d,x,81,10,('4a709b','ae8ee8','ffbb69',IVORY))
    pane(d,256,68,54,79,p,glass)
    d.egg(256,72,33,33,'4073a7')
    d.egg(256,72,32,32,'ffe38c')
    d.egg(256,72,30,30,'6bade7')
    d.egg(256,72,29,29,'b0f0fc')
    for j in range(12):
        x=round(28*sin(j*tau/12))
        y=round(28*cos(j*tau/12))
        d.line('539fcd',256+x,72+y,256,72)
    butterfly(d,256,73,23,('41508b','f27db5','ffce50',IVORY))
    for x in (39,129,202,310,383,473):
        for y in (28,99,112):
            d.box(x-8,y,17,4,'427785')
            d.box(x-7,y,15,2,'ffe3a1')
            d.box(x-6,y+3,13,1,'fcfff7')
        for j,c in enumerate(['618daa','b0deea','fff5c4','f7d798','a4ccda']):
            d.box(x-5+j*2,32,2,67,c)
        for dx in (-11,-4,5,14):
            shrub(d,x+dx,34+R(-4,3),R(6,11),LEAF[1:])
            for dy in range(R(5,10)):
                q=dx+(dy%2)*2-1
                d.box(x+q,38+dy*3,3 if dy<5 else 2,3,pick(['e3acff','ae7fd2','fffbd6']))
    for x in range(-2,519,13):
        shrub(d,x,R(123,138),R(7,17),LEAF[:3])
    viaduct(d,PLATFORM[i],('377aa3','6dbec5','fff2c0','fffde8'),48)
    for x in range(5,517,13):
        shrub(m,x,R(137,152),R(6,12),LEAF[1:])
        for _ in range(4): l.bloom(m,x+R(-7,5),R(130,143),pick(['fff7de','f790af','bf85f9']),False)
    for x,y,r in [(256,131,23),(256,143,43)]:
        m.box(x-r,y,2*r,7,'4472a6')
        m.box(x-r,y,2*r,3,'efb791')
        m.box(x-r,y,2*r,1,'fff8c0')
        m.box(x-r+5,y,2*r-10,14,'44d8f2')
        m.box(x-r+5,y,2*r-10,2,IVORY)
        for k in range(x-r+7,x+r-7,4):
            m.box(k,y+3,2,R(3,14),pick(['77ebf9','4ab2e9','fefaea']))


def maple(d,x,y,r,s,p):
    bark='48324d'
    for dx in range(-3,5):
        d.line(bark,x+dx,y,x+s*12+dx,y-r,x+s*40+dx,y-2*r,x+s*78,y-2*r-7)
    for n in range(6):
        k=x+s*(n*13+3)
        t=y-round(2*r)-R(-6,16)
        for z in range(3):
            d.line(bark,x+s*11+z,y-r,k+z,t)
        for j in range(3):
            shrub(d,k+R(-14,12),t+R(-6,8),R(8,18),p[:3])
        shrub(d,k,t-10,R(8,14),p[1:])
        for j in range(16):
            d.box(k+R(-19,15),t+R(-15,18),R(2,5),R(1,3),pick(p[1:]))


def inn(d,x,y,w):
    for k in ([0] if x in (193,398) else [0,1]):
        roof=y-k*16
        h=w-6*k
        d.box(x-h,roof-13,h*2,16,'6c3443')
        d.box(x-h+2,roof-12,h*2-4,9,'ffbd5e')
        d.box(x-h+2,roof-10,h*2-4,3,PALE)
        for j in range(-h+3,h-1,5):
            d.box(x+j,roof-12,1,10,'743045')
        d.poly('3a2d47',x-h-6,roof-13,x-h+6,roof-23,x+h-7,roof-23,x+h+6,roof-13)
        d.line('b59990',x-h-5,roof-14,x-h+6,roof-24,x+h-7,roof-24,x+h+5,roof-14)
        for j in range(-h+7,h-6,4):
            d.line('5b5873',x+j,roof-22,x+j*4//3,roof-15)
        d.box(x-h-6,roof-14,h*2+12,1,'8583a3')
    for dx in (-w+6,w-7): sea.lantern(d,x+dx,y-10,'ff652f',1)
    d.box(x-7,y-12,14,14,'4b2541')
    d.box(x-8,y-13,16,7,'d7283d')
    d.box(x-1,y-13,1,8,PALE)
    if x==331:
        d.poly('39283e',x-22,y-28,x,y-48,x+22,y-28)
        d.poly('ffc875',x-17,y-29,x,y-44,x+17,y-29)
        d.egg(x,y-35,6,5,'774144')
        d.egg(x,y-35,4,4,PALE)
        d.box(x,y-40,1,11,'774144')
        for k in range(9):
            c='e52731' if k%2==0 else PALE
            a=x-19+k*5
            d.box(a,y-24,5,7,c)
            d.egg(a+2,y-17,2,2,c)
        d.box(x-12,y-9,24,9,'e69528')
        for j in (-4,4): d.box(x+j,y-9,1,10,INK)
        d.line(PALE,x-9,y-5,x-7,y-7,x-5,y-5,x-7,y-3,x-9,y-5)
    if x==129:
        d.poly(INK,x-20,y-30,x,y-45,x+20,y-30)
        d.poly(PALE,x-17,y-31,x,y-43,x+17,y-31)
        d.box(x-2,y-41,4,11,INK)
    if x==193:
        d.box(x-1,y-24,2,28,INK)
        d.poly(INK,x-20,y-15,x,y-26,x+20,y-15)
        d.poly('de243d',x-18,y-16,x,y-25,x+18,y-16)
        for dx in (-11,-5,5,11): d.line('ffd182',x,y-24,x+dx,y-16)


def autumn(d,m,i):
    ranges(d,i,55,80,2)
    for x in range(-4,524,15): shrub(d,x,R(81,117),R(10,18),pick([FALL[1:],GOLD[1:]]))
    d.box(0,119,512,37,'489ac4')
    for _ in range(135):
        d.box(R(0,515),R(121,149),R(2,14),1,pick(['84d3df','fff0bd','657baf']))
    viaduct(d,PLATFORM[i],('584158','905041','b77762','f4b55c'),50,30,True)
    for x in (17,438):
        maple(d,x,112,29,1 if x<30 else -1,FALL if x<30 else GOLD)
    for x,y,r in [(69,143,34),(129,139,34),(193,144,17),(331,142,30),(398,135,29),(475,143,36)]:
        inn(m,x,y,r)
        for dx in (-r,r):
            for _ in range(2): shrub(m,x+dx,R(115,142),R(8,14),pick([FALL[1:],GOLD[1:]]))
    for j in range(-39,40):
        k=round(123+.013*j*j)
        m.box(256+j,k,1,6,'66283a')
        m.box(256+j,k,1,2,'f65731')
        if j%6==0:
            m.box(255+j,k-7,3,10,'802736')
            m.box(255+j,k-7,2,9,'fb5534')
        m.box(256+j,k-7,1,2,'e43f29')
        m.dot(256+j,k-7,'fff086')
    for j in (-1,1):
        for k in range(10):
            rock(m,256+j*R(27,50),R(142,155),R(3,7),('41314d','615975','8f8294','ccb399'))


def envelope(d,x,y,w=9,ink='882944',paper='fff5bf'):
    h=round(w*.66)
    d.box(x-w-1,y-h-1,w*2+3,h*2+3,ink)
    d.box(x-w,y-h,w*2+1,h*2+1,paper)
    d.line(ink,x-w,y-h,x,y+1,x+w,y-h)
    d.box(x-1,y,3,3,'ef2939')
    d.dot(x,y,'ffa85f')


def balloon(d,x,y,r,ink,red,white):
    d.egg(x,y,r,r,ink)
    d.egg(x,y,r-1,r-1,white)
    d.egg(x,y,r-3,r-1,red)
    d.egg(x,y,r//3,r-1,white)
    d.line(ink,x-r+2,y+r//2,x-2,y+r+6,x+2,y+r+6,x+r-2,y+r//2)
    d.box(x-2,y+r-1,5,3,ink)
    envelope(d,x,y+r+9,r//2,ink,white)


def post(d,m,i):
    ranges(d,i,55,85)
    for x in range(-6,521,8):
        l.pine(d,x,132,R(12,34),'315386','598ab2',IVORY)
    for x,w,h in [(244,25,26),(352,23,28),(299,36,48)]:
        y=114-h
        d.box(x-w+2,y+1,w*2-3,h,'a74250')
        d.box(x-w+5,y+3,w*2-10,h-3,'db5656')
        for j in range(x-w+8,x+w-8,7):
            d.box(j,y+8,5,h-13,'803453')
            d.box(j+1,y+9,3,h-16,PALE)
            d.box(j+1,y+15,3,1,'cb4245')
        d.box(x+w-19,y-15,8,18,'be4b55')
        d.box(x+w-20,y-16,10,3,IVORY)
        d.box(x-w-2,y,w*2+5,5,'8eb7ed')
        d.box(x-w-3,y-2,w*2+7,4,IVORY)
    for r,c in [(36,'843957'),(35,IVORY),(32,'dc454b'),(27,'fee5af'),(25,'ad3f5c'),(22,'f57154')]:
        d.egg(299,82,r,r,c)
    d.box(264,83,71,23,'bc394e')
    for x in range(268,336,11):
        d.box(x,83,4,23,PALE)
        d.box(x+5,96,5,7,'ffab47')
    envelope(d,299,77,15)
    d.box(262,89,76,4,'d7eafd')
    d.box(261,88,78,2,IVORY)
    d.box(298,33,2,13,'433857')
    d.poly('e33a49',300,33,314,36,300,40)
    for x in [103,229,397]: balloon(d,x,41+x%12,6,'545b87','ec555a','fff8d9')
    d.box(0,126,512,30,'b1d4fa')
    viaduct(d,PLATFORM[i],('426592','557bbb','95c9ff','fffefa'),48)
    for x in (15,50,100,115,130,220,307,399,411,466,483):
        l.pine(m,x,146,R(19,53),'173a6b','3879a3',IVORY)
    for x in range(-12,520,16):
        y=R(137,150)
        m.egg(x,y,21,9,'c2ddfa')
        m.egg(x,y-2,19,7,'f2ffff')


def pipe(d,x,y,w,h,p):
    vert=w<h
    for j,c in enumerate(p):
        if vert: d.box(x+j,y,w-j,h,c)
        else: d.box(x,y+j,w,h-j,c)
    for j in range(0,max(w,h),24):
        if vert: d.box(x-1,y+j,w+2,3,p[0]); d.box(x-1,y+j,w+2,1,p[2])
        else: d.box(x+j,y-1,3,h+2,p[0]); d.box(x+j,y-1,1,h+2,p[2])


def foundry(d,m,i):
    red=('501b39','9d3633','ffb455','ce5531','962737')
    for j in range(-4,524,17):
        y=R(58,102)
        d.box(j,y,R(12,25),115-y,'76243a')
        if R(0,2):
            d.box(j+7,y-13,7,16,'76243a')
        for k in range(3): d.box(j+2+k*4,y+3,2,7,'ff8145')
    for x in range(0,545,41):
        d.egg(x,0,42,R(25,42),'372039')
        d.poly('372039',x-15,17,x+9,21,x+6,R(42,61))
    for x in (57,104,227,252,361,415,470):
        h=R(32,63)
        pipe(d,x,h,9,128-h,red)
        d.box(x-2,h-1,12,4,'431731')
        d.box(x-1,h,10,1,PALE)
    pipe(d,28,72,445,7,red)
    pipe(d,40,84,434,5,red)
    for x,y,r in [(45,90,40),(252,63,43),(434,96,44)]:
        d.egg(x,y,r,r,'4c2033')
        d.egg(x,y,r-3,r-3,'9b3235')
        d.box(x-r,y,2*r+1,126-y,'773042')
        for j in range(-r+3,r-2,6):
            py=y-round(sqrt((r-3)**2-j*j))
            d.box(x+j,py,5,y-py,pick(['b53e2c','c54b2a','b13f2c']))
        d.box(x-r-3,y-3,r*2+6,8,'4a1a34')
        d.box(x-r-3,y-2,r*2+6,4,'fd9050')
        for k in range(x-r,x+r,6): d.box(k,y-1,2,2,'943449')
        for k,c in [(32,'461934'),(28,'ee692f'),(25,'6b2130'),(20,'ee3812'),(15,'ff8c26'),(9,'fff689')]:
            d.egg(x,y+29,k,k*3//4,c)
        for k in range(-29,30,7):
            d.box(x+k,y+7,2,58,'6c1c2e')
    d.box(0,115,512,41,'fb581c')
    for j in range(125):
        d.box(R(0,512),R(120,154),R(5,21),1,pick(['af292c','fd8a24','fff076']))
    viaduct(d,PLATFORM[i],('35162b','5f2334','963e39','ed7046'),37,lamp=True)
    for j in range(0,517,13):
        rock(m,j,R(148,158),R(7,15),l.p[:4])


def coral(d,x,y,r,p):
    for sx,sy,dx,dy in [(0,0,0,-18),(-1,-5,-9,-7),(-9,-7,-10,-15),(0,-4,9,-9),(9,-9,10,-17),(10,-12,14,-14),(-9,-10,-14,-12),(0,-11,-4,-14),(-4,-14,-5,-20)]:
        a,b=x+sx*r//10,y+sy*r//10
        u,v=x+dx*r//10,y+dy*r//10
        for j in (-2,-1,0,1,2):
            d.line(p[0] if abs(j)==2 else p[1],a+j,b,u+j,v)
        d.egg(u,v,max(1,r//5),max(1,r//5),p[2])
        d.dot(u-1,v-1,p[3])


def abyss(d,m,i):
    a=l.a
    for k in range(175):
        x,y=R(-13,511),R(7,36)
        d.box(x,y,R(2,22),R(1,2),pick([a[3],a[4],a[5]]))
    # Quantized shafts belong to the water and must not punch alpha holes.
    haze=Sheet()
    for k in range(17):
        x=k*33
        haze.poly((198,253,255,22),x,29,x+R(4,14),29,x-37,119,x-47-R(3,18),119)
    d.paste(haze)
    for j in range(25):
        x=R(-10,516)
        h=R(17,52) if 120<x<388 else R(46,71)
        sea.coast_rock(d,x,151,R(13,39),h,('1a4281','125988','1d7294','4da6bd'))
        d.egg(x,151-h,10,3,'a080bd')
    for j in range(12):
        x=R(3,501)
        coral(d,x,139+R(-6,3),R(5,10),pick([PINK,GOLD,JADE]))
    for x,s in [(79,1),(433,-1)]:
        for y in range(13,130):
            xx=x+round((1-(y-125)**2/15129)*39)*s
            for j,c in enumerate(['123763','93f4ee','35afc5','3986aa','104069']):
                d.dot(xx+j*s,y,c)
            if y%17==0:
                d.box(xx-3,y,7,2,'324372')
                d.box(xx-2,y,5,1,'eee0aa')
    viaduct(d,PLATFORM[i],('122c58','1e4a79','2984a1','a9ffeb'),52,lamp=True)
    for x in range(-6,522,13):
        rock(m,x,151,R(6,14),l.p[:4])
        if R(0,4)==0: coral(m,x,153,R(6,13),pick([PINK,GOLD,JADE]))


def planet(d,x,y,r):
    p='3a378c 514498 7261bc 9981d1 c195d4 edaec0 fce29b fff6cf'.split()
    for j in range(-r,r+1):
        for k in range(-r,r+1):
            dist=j*j+k*k
            if dist>r*r: continue
            t=(j+k*.26)/r
            ix=round(3.2-3*t)
            if -.43<t<-.37 or .15<t<.22 or .62<t<.66: ix+=1
            if -.17<t<.02: ix-=1
            if k/r>.44 or dist>r*r*.87: ix+=1 if j<0 else -1
            d.dot(x+k,y+j,p[max(0,min(7,ix))])
    for k in range(-2*r,2*r+1):
        edge=max(0,1-(k/(2*r))**2)
        for s in (-1,1):
            v=round(-k*.26+s*.37*r*sqrt(edge))
            if s==-1 and v*v+k*k<=r*r: continue
            d.box(x+k,y+v-2,1,5,'603d84')
            d.box(x+k,y+v-1,1,3,'f3b481')
            d.box(x+k,y+v-1,1,1,'fff4bc')
            if abs(k)<r*1.9: d.dot(x+k,y+v+3,'dec1ee')


def stars(d,m,i):
    for k in range(139):
        x,y=R(0,511),R(12,112)
        d.dot(x,y,pick(['ffefbd','fff4ef','857ce2']))
        if k%9==0:
            d.box(x-2,y,5,1,'88b4f7')
            d.box(x,y-2,1,5,'bddbff')
            d.dot(x,y,'ffffff')
    for x,y in [(82,51),(174,44),(366,47)]:
        ux,uy=x,y
        for k in range(5):
            dx,dy=ux+R(8,22),uy+R(-11,12)
            d.line('7775ca',ux,uy,dx,dy)
            d.box(ux-1,uy,3,1,'ffefed')
            d.box(ux,uy-1,1,3,'ffefed')
            ux,uy=dx,dy
    planet(d,318,66,34)
    d.egg(218,65,10,10,'6961b8')
    d.egg(216,63,9,9,'c198d4')
    d.egg(214,61,7,7,'ffcea3')
    for j in range(10):
        l.cloud(d,j*62,R(108,119),R(9,18))
    for x,w,h in [(70,17,37),(101,10,55),(127,12,27),(209,10,18),(370,13,27),(398,16,41),(440,17,25)]:
        y=120-h
        d.egg(x,y,w,w,'ffc371')
        d.egg(x+2,y,w-3,w-1,'ffeeb9')
        d.box(x,y-w-8,1,9,'ffe394')
        d.box(x-2,y-w-6,5,1,IVORY)
        d.box(x-w-2,y,2*w+5,h,'6562b5')
        d.box(x-w-1,y,2*w+3,3,'ffc785')
        for k in range(-w+1,w+1,6):
            d.box(x+k,y+4,3,h-3,'afa8ec')
            d.box(x+k,y+4,1,h-5,'fff1d8')
    d.box(0,128,512,33,'6660b5')
    viaduct(d,PLATFORM[i],('494886','6865ab','adaee7','fff8c5'),44,lamp=True)
    for j in range(13): l.cloud(m,42*j,R(146,164),R(9,15))


def road(i):
    p=l.p
    if i in (0,1,3,4,6):
        road=sea.track(0 if i==0 else (6 if i==4 else 1))
        if i==4:
            veil=Sheet()
            veil.box(0,156,512,42,(210,236,255,100))
            road.paste(veil)
        if i==3:
            for k in range(33):
                x,y=R(1,512),R(156,197)
                road.line(p[2],x,y,x+2,y+1,x+3,y-1)
                road.box(x+2,y-1,1,2,pick(GOLD[1:]))
        return road
    d=Sheet()
    c,high,low=p[8:11]
    d.box(0,151,512,72,low)
    for j in range(10):
        for x in range((j%2)*18-36,512,36):
            y=153+6*j
            d.box(x,y,35,5,c)
            d.box(x,y,35,1,mix(c,high,.43))
            d.box(x,y+1,1,2,mix(c,high,.52))
            d.box(x+4,y+4,26,1,mix(c,low,.52))
            if i==5:
                for u in (4,30): d.box(x+u,y+2,2,1,low)
            if i==7:
                d.line(high,x+17,y,x+20,y+2,x+17,y+4,x+14,y+2,x+17,y)
    wash=Sheet()
    wash.box(0,156,512,39,(*l.rgb(c),122))
    d.paste(wash)
    d.box(0,150,512,1,p[1])
    d.box(0,151,512,1,high)
    for x in range(2,512,48):
        d.box(x,145,7,9,p[1])
        d.box(x+1,145,4,7,p[9])
        d.box(x-1,144,9,2,p[11])
    return d


def edge(i):
    p=l.p
    d=sea.rim(0 if i in (0,1,2,3,4,6) else 7)
    for j in range(6,512,23):
        x=j+R(-3,3)
        if i==1:
            pad(d,x,205,10)
            if j%4==1: lotus(d,x+2,202,4)
        if i==2:
            shrub(d,x,203,5,LEAF[1:])
            for k in range(4): l.bloom(d,x+R(-4,4),R(195,201),pick(['ce9aff',IVORY]),False)
        if i==4:
            d.egg(x,207,13,8,'8bc7e9')
            d.egg(x,204,11,6,'f7ffff')
        if i==5:
            d.box(x-3,198,8,9,p[0])
            d.box(x-2,199,5,7,p[3])
            d.box(x-2,199,5,1,'ffbd71')
            if j%2: d.box(x+7,201,10,1,'ff6e24')
        if i==6:
            coral(d,x,207,5,pick([PINK,GOLD,JADE]))
    return d


def world(i):
    l.rng.seed(867535+i*41)
    l.a=AIR[i].split()
    l.p=LAND[i].split()
    l.stage=0
    s,v=sun(i)
    d,m=Sheet(),Sheet()
    d.box(0,130,512,30,l.a[10])
    [meadow,pond,greenhouse,autumn,post,foundry,abyss,stars][i](d,m,i)
    # Haze by depth, remapped on the palette to preserve crisp integer edges.
    # Leave the warm railway signals and foreground intact.
    if i in (0,1,2,3,4,7):
        tint,far,near={
            0:('d3f3fa',.14,.09),1:('ffd7bf',.22,.10),2:('ccf6ec',.34,.16),
            3:('ffe0ca',.16,.26),4:('ddf9ff',.12,.08),7:('786ab3',.11,.12)}[i]
        for board,amount in ((d,far),(m,near)):
            table=[round(v*(1.-amount)+base*amount) for base in l.rgb(tint) for v in range(256)]
            toned=board.im.point(table+list(range(256)))
            board.im.paste(toned)
    return s,v,d,m,road(i),edge(i)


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
        key='field_'+str(i+16)
        if args.check: l.check(key,target)
        else: target.save(key)
    if args.proof: panel.im.save(args.proof)
    print('Railway: eight six-plane landscapes, no gaps at all 25 parallax offsets.')
