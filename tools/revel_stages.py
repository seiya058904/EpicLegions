"""The Hundred Acts, from bamboo valley to the midnight parade."""
from math import sin,cos,tau,pi
from landscape import Sheet, R, mix
from stations import disc, blossom
from cloud_stages import star, cloud
from heraldry import INK

BONE='fffae4'
EGG='ffdb62'
RED='d52b4e'
WOOD='672f46'
RUST='9f3a34'
NIGHT='241649'
PEARL='ffedb5'
PALE='f8debb'
SKY=[
    '94d3bc f9f9c3 90c9a2 5dac8f 4e9483 347973',
    '3695d7 d1efff 739dd7 557db9 31599a 26447e',
    'ff9e8e ffe8bc ed9d9d cb7383 8d5d80 504e83',
    'ffa74c ffe7a6 ffa448 984624 4d2a38 2d1a32',
    '345a9f a2ebe4 739dd2 52679d 524278 392c61',
    '100e34 49286b 462c72 33215f 29184a 23143f']


def roof(d,x,y,r,top,shade):
    d.poly(shade,x-r,y-4,x-r+2,y-2,x-4,y-4,x,y-9,x+4,y-4,x+r-2,y-2,x+r,y-4,x+r,y-1,
           x+r-2,y+1,x-r+2,y+1,x-r,y-1)
    d.poly(top,x-r,y-4,x-r+2,y-2,x-3,y-5,x,y-9,x+3,y-5,x+r-2,y-2,x+r,y-4,x+r-2,y,x-r+2,y)
    d.box(x-1,y-10,3,3,top)


def hall(d,x,y,r,n,p,lantern=False):
    for j in range(n):
        w=r-j
        b=y-j*10
        d.box(x-w+3,b-8,2*w-5,9,p[4])
        d.box(x-w+3,b-8,w-2,9,p[3])
        for t in (-1,0,1):
            d.box(x+(w-4)*t-1,b-6,2,4,EGG if lantern else p[5])
        roof(d,x,b-8,w+2,p[4],p[5])


def lantern(d,x,y):
    d.line(WOOD,x,y-4,x,y+7)
    disc(d,x,y,4,WOOD,RED,'fd5d37')
    d.box(x-2,y-3,5,1,EGG)
    d.box(x-2,y+3,5,1,'ef8c31')
    d.box(x-1,y-2,2,4,'ffa145')
    d.box(x,y+4,1,3,EGG)
    d.dot(x-1,y-1,PEARL)


def wood(d,red=False):
    colors=(INK,'822045','ce2f38','fc9043','ffe98f') if red else (INK,'773346','b45537','fd984c','ffdc89')
    d.box(0,80,192,22,colors[0])
    for j in range(0,192,13):
        d.box(j,89,12,14,colors[1])
        d.box(j+1,90,3,11,colors[2])
        d.box(j+6,90,3,11,colors[0])
        d.dot(j+3,92,colors[3])
    for j in range(14):
        w=66+min(19,round(j*1.45))
        d.box(96-w,79+j,w*2,1,colors[[0,3,4,4,4,4,4,4,4,3,3,2,1,0][j]])
        if j in (3,5,7):
            d.box(99-w,79+j,14+j,1,PEARL)
            d.box(72+w,79+j,11+j,1,colors[3])


def bamboo(d,x,y,lean,silhouette=False):
    ink,dark,core,lit=['301b2d']*4 if silhouette else ['1f4149','24615b','80b946','c5df69']
    for v in range(89):
        u=x+(v-30)*lean//9
        d.box(u,v,5,1,dark)
        d.box(u+1,v,2,1,core)
        d.dot(u+4,v,ink)
        if (v+y)%19==0:
            d.box(u-1,v,7,1,lit)
            d.box(u-1,v+1,7,1,ink)
    s=1 if x<96 else -1
    for b in (y,y+27):
        u=x+(b-30)*lean//9
        d.line(dark,u+1,b,u+10*s,b-9,u+24*s,b-11)
        for j in range(6):
            tx=u+s*(j*3+7)
            ty=b-9-j//2
            f=(1 if j%2 else -1)
            d.poly(core if j%3==0 else dark,tx,ty,tx+5*s,ty+4*f,tx+(5+j%3)*s,ty+(8+j%2*4)*f,tx+2*s,ty+5*f)


def valley(d,p):
    for level in range(2):
        for x in range(-3,201,13):
            y=R(21,46)+level*17
            r=R(4,11)
            d.egg(x,y,r,7,p[2+level])
            d.poly(p[2+level],x-r,y,x+r,y,x+r+6,80,x-r-4,80)
            d.box(x-r+1,y,2,13,mix(p[1],p[2+level],.72))
    for j in range(10):
        x,y,r=R(4,185),R(42,72),R(12,32)
        mist=mix('e3f5b8',p[3],.28+(j%3)*.09)
        d.egg(x,y,r,1,mist)
        d.egg(x-r//3,y-1,r//3,2,mist)
        d.egg(x+4,y-1,r//4,1,mist)
        d.box(x-r-6,y,4,1,mist)
        d.box(x-r//2,y+3,r//2,1,mist)
    for x in (0,8,24,162,174,190): bamboo(d,x,R(9,33),R(-2,2))
    for x in (17,174):
        d.box(x-12,41,25,4,INK)
        for t in (-10,10):
            d.box(x+t-2,45,4,40,INK)
            d.box(x+t-1,45,2,36,'6ea479')
            d.box(x+t-1,66,1,15,'bcd84f')
            d.box(x+t-3,76,7,7,INK)
            d.box(x+t-2,77,5,5,'90859a')
        roof(d,x,42,16,'277096',INK)
        d.line(PEARL,x-15,40,x-10,41,x,38,x+10,41,x+15,40)
        d.line(INK,x,44,x,60)
        disc(d,x,59,8,INK,RUST,'ec862c','ffc352','ffba3a','d77327','903d34')
        d.box(x-4,54,4,2,BONE)
    wood(d)
    for x in (1,11,180,188):
        d.egg(x,85,9,7,'215254')
        d.egg(x,83,7,4,'448254')
        d.box(x-3,79,5,1,'ddd960')


def bunting(d,left,right,y,bright):
    for x in range(left,right+1):
        h=round(y+10*sin((x-left)*pi/(right-left)))
        d.dot(x,h,WOOD)
        if (x-left)%10==4:
            col=(RED,bright)[((x-left)//10)%2]
            d.poly(col,x-4,h+1,x+4,h+1,x+1,h+8)
            d.box(x-2,h+2,4,1,'ffbf7b')


def porcelain(d,p):
    for x in (1,27,134,181): cloud(d,x,R(4,28),R(6,13),['97bce2','cfe9ff',BONE])
    for x,n in ((30,2),(60,1),(124,1),(163,3)): hall(d,x,85,13,n,p)
    for x in (36,156):
        d.box(x-1,4,3,76,WOOD)
        d.box(x,6,1,75,'c36344')
        disc(d,x,6,3,INK,'eb9447',PEARL)
        u=x+(-12 if x<100 else 3)
        d.poly(RED,u,10,u+10,10,u+10,29,u+6,25,u,30)
        d.box(u+1,11,2,14,'f85654')
    bunting(d,36,156,9,BONE)
    for x in (16,176):
        d.box(x-15,71,31,10,WOOD)
        d.box(x-15,72,31,2,'faa94e')
        d.box(x-9,68,19,4,INK)
        disc(d,x,55,14,INK,'7880b2','c0d6ea')
        d.egg(x+1,54,11,11,BONE)
        d.box(x-11,41,23,5,INK)
        d.box(x-10,42,21,2,'3563be')
        d.box(x-8,42,12,1,BONE)
        disc(d,x,39,3,INK,'555ca4',BONE)
        for j in range(5):
            d.egg(x+round(4*cos(j*tau/5)),55+round(4*sin(j*tau/5)),2,2,'345fb9')
        d.egg(x,55,1,1,'74c8ef')
        d.box(x-10,63,21,1,'386ec4')
    wood(d)
    for x in (0,191):
        d.poly(BONE,x,77,x-24,102,x+24,102)
        for j in (-14,0,14): d.poly(RED,x,78,x+j-5,102,x+j+5,102)


def water(d,p):
    for row in range(27):
        d.box(0,75+row,192,1,mix('4288ad','222c6c',(row//3)*.1))
        for _ in range(2):
            d.box(R(1,185),75+row,R(3,14),1,R(0,1) and '65b1c5' or '899fd4')


def streamer(d,x,y,body,shade,h):
    for j in range(26):
        b=y+round(1.5*sin(j*.27))
        size=h if j<10 else (h-1 if j<19 else h-2+(j-19)//3)
        d.box(x+j,b-size,1,2*size+1,WOOD)
        d.box(x+j,b-size+1,1,2*size-1,body)
        if j<20: d.dot(x+j,b+size-1,shade)
        if j in (1,2): d.box(x+j,b-size+1,1,2*size-1,EGG)
        if j in (11,14,17): d.box(x+j,b-1,1,2,PALE)
        if j>21: d.box(x+j,b,1,1,'ffca9f')
    d.egg(x+6,y+1,2,2,BONE)
    d.egg(x+7,y+1,1,1,INK)


def river(d,p):
    # A clear sky for the flight of the open umbrella. Low details read
    # through the legs, the fish streamers balance the high right-hand kick.
    d.egg(152,43,6,6,'fb7b69')
    for x in range(-16,210,11):
        y=66-round((.35+.65*sin(x*.15)**2)*17*abs(x-96)/96)
        d.egg(x,y,16,5,p[2])
        d.box(x-14,y,28,20,p[2])
    for x in (13,177):
        d.egg(x,69,43,10,'b06f8d')
    for j,c in enumerate(('f39583','ffba94','f3a797','d88284','a26587')):
        d.box(0,67+3*j,192,3,c)
        for n in range(5):
            d.box(R(3,185),R(0,2)+67+3*j,R(4,16),1,'ffdaad' if j<3 else 'ed948a')
        d.box(143-j*3,67+3*j,17+j,1,'fff3b6')
    d.poly(p[5],129,65,157,65,161,63,156,69,135,69)
    d.box(145,60,10,5,p[4])
    d.box(152,62,2,3,p[5])
    d.poly(p[5],142,61,144,59,151,58,156,59,158,61)
    d.box(147,62,2,3,PEARL)
    d.line(p[5],139,64,139,60,136,60,132,56,129,57,125,63)
    d.box(137,59,4,5,p[5])
    d.box(138,56,3,3,p[5])
    d.box(136,56,7,1,p[5])
    d.box(139,55,2,1,p[5])
    for j in range(35):
        h=round(68+((j-17)*.16)**2)
        d.box(5+j,h-7,1,10 if j%6==0 else 2,WOOD)
        d.box(5+j,h-6,1,8 if j%6==0 else 1,RED)
        d.box(5+j,h,1,3,WOOD)
        d.dot(5+j,h,'ff5444')
    d.box(7,0,2,76,WOOD)
    streamer(d,9,31,'ec514d','ac2143',4)
    streamer(d,9,44,'459fe5','36529e',4)
    d.box(178,0,2,43,WOOD)
    for h in (7,20,33): lantern(d,179,h)
    d.line(WOOD,0,7,19,3,28,6,47,2,61,0)
    d.line(WOOD,0,8,19,4,28,7,47,3,61,1)
    for n in range(11):
        x=4+5*n
        y=round(2+sin(n/3.)*4)
        d.egg(x,y,7,4,'584568')
        d.egg(x,y-2,6,4,'57756c')
        for j in range(R(2,6)):
            blossom(d,x+R(-2,2),y+j*3+4,('934993','c561a9','f39cbe','ffe3be')[min(3,(j+1)//2)])
    wood(d,True)
    for n in range(24):
        x=R(0,19)+(n%2)*173
        blossom(d,x,R(80,89),('ff7c90','ffd3bc')[n%2])


def puppet(d,p):
    # The lit screen shares no dark silhouettes with the playing area.
    d.egg(53,26,7,7,'c02536')
    for x in (36,152):
        d.poly(p[5],x-28,88,x-6,68,x-3,70,x+1,56,x+10,74,x+13,69,x+32,88)
        d.line(p[1],x-9,74,x-6,72,x-4,75,x,66,x,77,x+3,64,x+8,81)
    bamboo(d,18,35,-1,True)
    bamboo(d,179,71,1,True)
    d.box(0,85,192,18,INK)
    d.box(0,85,192,1,EGG)
    d.box(0,87,192,2,'a84f39')
    for x in range(0,192,16):
        d.line('955145',x,98,x,91,x+12,91,x+12,98,x+4,98,x+4,94,x+9,94)
    for x in range(192):
        gap=min(x,191-x)
        v=round(5+9*sin(x*pi/192))
        for z,c in enumerate((INK,'ffb842',PEARL,'af3638','831534',RED)):
            d.box(x,0,1,v-z,c)
        end=round(10+10*(1.-gap/26.)) if gap<26 else 0
        if gap<25:
            for j,c in enumerate((INK,WOOD,RED)):
                d.box(x,0,1,end-j*2,c)
    for y in range(102):
        width=round(15+(1.-min(1,y/59))**2*12+max(0,(y-59)*.13))
        for x in (0,192-width):
            for off,col in enumerate((INK,'841633','b12438',RED)):
                d.box(x+off,y,width-2*off,1,col)
            for j in range(x+5,x+width-3,6): d.dot(j,y,'ff5b42' if y<59 else '851632')
    for x in (0,176):
        d.box(x,58,16,7,INK)
        d.box(x,59,16,4,EGG)
        d.box(x,59,16,1,PEARL)
        for y in (11,24,37): star(d,x+9 if not x else x+5,y,3,EGG)


def pond(d,p):
    d.egg(144,16,10,10,PEARL)
    for x,n in ((16,2),(57,1),(156,1),(183,2)): hall(d,x,80,10,n,p,True)
    for x in range(192):
        h=round(47+32*((x-96)/100)**2)
        d.box(x,h,1,37,p[4])
        d.box(x,h,1,2,p[2])
        d.dot(x,h-6,p[5])
        if x%13==0: d.box(x-1,h-9,3,9,p[5])
    d.egg(96,86,44,33,p[3])
    d.egg(96,86,42,31,'78bdd5')
    for x in (37,57,136,156):
        y=round(47+32*((x-96)/100)**2)
        d.box(x-1,y-23,3,23,INK)
        s=1 if x<96 else -1
        d.line(WOOD,x,y-23,x+s*9,y-23,x+s*9,y-20)
        lantern(d,x+s*9,y-17)
    water(d,p)
    for j in range(14):
        x=R(0,38)+152*(j%2)
        y=R(77,101)
        d.egg(x,y+1,9,2,'185270')
        d.egg(x,y,8,2,'66b697')
        d.box(x-6,y-1,7,1,'adf0aa')
    for j in range(2):
        for i,x in enumerate(range(40+j*8,162,16)):
            b=84+j*8+round(4*cos((x-99)*.042))+(-1,0,1,0)[i%4]
            tip=x+round((x-96)*.16)+(-2,2,-1)[i%3]
            h=b-(10-j*2)+(0,3,1)[i%3]
            for n,c in enumerate(('98285d','e04872','ff8a91','ffd3ad')):
                left=x-13+n*2
                right=x+13-n*2
                v=b+n
                z=h+n
                d.poly(c,left,v,left+3,z+4,tip,z,right-3,z+4,right,v,x+6,b+7,x-5,b+7)
            d.line('ffeff0',tip,h+2,tip+1,h+4,x+4,b+2)
            d.line('ff9190',x-1,b+4,x,b+2,tip-3,h+5)
        if not j:
            d.egg(96,86,49,9,'f89391')
            d.egg(96,85,49,7,PEARL)
    for x in (8,180):
        d.line(INK,x,2,x+1,47)
        for j in range(12):
            u=x+R(-11,17)
            v=R(0,18)
            d.line('367985',x,1,u,v)
            for m in range(0,R(12,28),3):
                d.box(u+round(m*.09),v+m,2,2,('5fc29f','8addae')[j%2])


def parade(d,p):
    for i in range(21):
        d.dot(R(0,191),R(3,70),PEARL)
    for x,y,r,c in ((24,21,14,'ffab43'),(164,18,13,'72e6ef')):
        for i in range(12):
            t=tau*i/12
            d.line(c,x+round(cos(t)*(r-3)),y+round(sin(t)*(r-3)),x+round(cos(t)*r),y+round(sin(t)*r))
            d.dot(x+round(cos(t)*(r+3)),y+round(sin(t)*(r+3)),PEARL)
            d.dot(x+round(cos(t)*6),y+round(sin(t)*6),RED)
    for x,h in ((18,2),(43,1),(85,1),(111,1),(150,1),(175,2)):
        hall(d,x,91,14,h,p,False)
    for x in (5,189):
        d.box(x-2,48,5,42,WOOD)
        d.box(x,48,2,42,RED)
        roof(d,x,50,18,EGG,RED)
        roof(d,x,48,18,'6854a7','a23b48')
        s=1 if x==5 else -1
        d.line(WOOD,x,48,x+43*s,69)
        for j in range(4):
            lantern(d,x+s*(9+11*j),58+j*5)
    wood(d,True)
    for x in (9,164):
        d.line(EGG,x,98,x+18,98,x+18,86,x+6,86,x+6,93,x+13,93)
        d.line(EGG,x+1,99,x+19,99,x+19,86)


def plate(i):
    d=Sheet(192,102)
    p=SKY[i].split()
    for j in range(0,102,5):
        d.box(0,j,192,5,mix(p[0],p[1],min(1.,j/60)))
    [valley,porcelain,river,puppet,pond,parade][i](d,p)
    return d
