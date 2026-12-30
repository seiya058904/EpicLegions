"""Two commanders watching a sparring match. All shapes are native pixel poses."""
from argparse import ArgumentParser
from math import cos, sin, tau
from pathlib import Path
from PIL import Image
from landscape import Sheet, mix, rng
from auxiliaries import Pose
from units import Pixels

OUT=Path(__file__).resolve().parents[1]/'art'/'overture.png'
IRON="""
......######......
....##LLLWWW##....
...#MLLWWWiWWW#...
..#MLLWWiiiWWWW#..
.#MMLWWWWWWLMWW#..
.#MLLWWWWWWLMWWW#.
#SMLLLWWWWLM#MWW#.
#MMMLLLLLLWM#LWW#.
#SMMMLLLLMMLMMMWW#
#SSMMMLLLLMMSSS###
#SSSMMMMMMMS##NeN#
.#SSSSSMMMS#NNNgN#
..#BBBBBSSS#NNyN#.
...###########NN#.
......##########..
"""
SALLET="""
.......######.....
....###ccccc##....
...#MS#accbbbM#...
..#MMS#ccbbbbMM#..
.#LMM#cccbbb#LLM#.
.#MMS#ccbbb#LMMMS#
#MMM#bbbbb#MMMMSS#
#SSM#bbbbd#MMSSSS#
#SSS#bbbd#MSSSBBB#
#BBB#ddd#BBS######
.#BBBBBBBBB#NNyN#.
..##BBBBBB#NNNgN#.
...#######NNNNNN#.
......##########..
"""
HORN="""
.....###.
....#yy#.
...#yW#..
..#yWy#..
.#yyWy#..
.#yyygg#.
#gggygg#.
#ggghhhh#
.#hhhr##.
..####...
"""
SHOE="""
..####..
.#dcbg#.
.#bbdd#.
#ygyygh#
#bbbbhh#
########
"""
HAND="""
.####..
#WiiW#.
#LWWWL#
#MLLMS#
.#BSS#.
..###..
"""
AXE="""
...####........
..#LWW##.###...
.#LWWLLM#MW#...
#LWWLMM#MMWW#..
#WLMMSS#MMMWW#.
#LMMSSS#LSMWW#.
#MMS#SS#M#MWW#.
.#S###g##.#ML#.
..#..#g#...##..
"""
BUTTON='..###.. .#yWy#. #yWyyg# #yyggh# .#ggh#. ..###..'
# The last key returns to the first without a duplicated hold.
RAISE=(0,0,0,0,0,0,-1,-2,-2,-1,0,3,7,10,11,10,
       9,9,10,10,10,10,9,9,8,7,5,3,2,1,0,0)


def cape(a,y,t,lift):
    # Fabric follows the shoulder. Heavy gold trim catches up a few frames later.
    length=21+round(1.4*sin(t-.75))+(1 if lift>.3 else 0)
    for i in range(length,-1,-1):
        u=i/length
        x=4-i
        gust=u*u*(1+1.8*sin(t*2.-3.8*u)+2.8*lift)
        top=y-11+round(5.8*u-gust-1.8*sin(2.2*u))
        end=y-4-round(u*(-5.4+6.5*u)+gust)
        end=max(end,top+1)
        if u<.93:
            a.line(x,top-1,x,end+1,'#')
            a.line(x,top,x,end,'g' if u<.55 else 'h')
            if end>top: a.line(x,top,x,end-1,'y' if u<.35 else 'g')
        else:
            a.line(x,top-1,x,end,'#')
            if i!=length: a.line(x,top,x,end-1,'g')
        if end-top<2 or i<2 or u>.88: continue
        for j in range(top,end-1):
            f=(j-top)/max(1,end-top)
            v=(i-f*3)+sin(t+u*1.4)
            if v<.4 or v>13: col='d'
            elif v<3.6: col='c'
            elif v<7: col='b'
            elif v<10: col='b'
            else: col='b'
            if f<.11: col='d'
            a.p(x,j,col)
        if i==3: a.p(x,end-1,'W')


def feather(a,x,y,t,lift):
    pts=[]
    for j in range(17):
        f=j/16
        u=x-round((1.-(1.-f)**1.35)*14)-round(f*sin(t))
        v=y-round(2+4.1*sin(f*3.85)-f*f*2.6+f*f*1.7*sin(2*t-1)+f*lift)
        pts.append((u,v))
    for c,r in [('#',3),('d',2),('b',1)]:
        for j,(u,v) in enumerate(pts):
            size=r+1 if 1<j<12 else max(0,r-int(j>=15))
            a.line(u,v,u,v+1,c,size)
    for i in range(2,15):
        u,v=pts[i]
        a.p(u,v-1,'c')
        if 5<=i<=11:
            a.p(u,v-2,'c')
            if i in (6,7,8): a.p(u,v-2,'a')
    a.stamp(x-3,y-2,'.#####. #ygygg# #hhghh# .#####.')


def weapon(a,x,y,energy,t):
    side=a.enemy
    theta=-27-energy*37+3*sin(t) if side==0 else -33-energy*19+4*sin(t)
    length=12 if side==0 else 9
    end=a.arc(x,y,theta,length)
    tail=a.arc(x,y,theta,-4)
    a.line(*tail,*end,'#',2)
    a.line(*tail,*end,'t',1)
    a.line(*tail,*end,'g')
    if side==1:
        a.stamp(end[0]-6,end[1]-6,AXE,{'W':'i','L':'L','M':'L','S':'M'})
        a.p(*a.arc(x,y,theta,5),'W')
    else:
        for i in range(3,13):
            u,v=a.arc(x,y,theta,i)
            a.line(u,v,u,v,'#',max(1,3-max(i-10,0)))
        for i in range(4,13):
            u,v=a.arc(x,y,theta,i)
            a.line(u,v,u,v,'M',max(0,2-max(i-10,0)))
        for i in range(4,13):
            u,v=a.arc(x,y,theta,i)
            a.line(u,v,u,v,'W',int(i<=10))
            if i<11: a.p(*a.arc(u,v,theta+90,1),'L')
        u,v=a.arc(x,y,theta,3)
        a.line(*a.arc(u,v,theta-90,4),*a.arc(u,v,theta+90,4),'#',1)
        a.line(*a.arc(u,v,theta-90,4),*a.arc(u,v,theta+90,4),'g')
        a.p(*a.arc(u,v,theta-90,3),'y')
        a.p(u,v,'i')
        if energy>.94:
            px,py=a.arc(x,y,theta,14)
            a.stamp(px-1,py-2,'.y. yWy .y.')
    a.stamp(x-3,y-2,HAND)


def officer(side,i):
    a=Pose(side,0)
    pulse=i*tau/32
    lift=RAISE[i]*.1
    lean=round(lift)
    y=round(.56*sin(2*pulse)+.17*sin(5*pulse)-1.72*lift)
    for j in (-1,1):
        x=j*5+1
        a.line(x, -3,x+lean,y-8,'#',3)
        a.line(x, -3,x+lean,y-8,'B',2)
        a.stamp(x-3,-5,SHOE)
    a.line(-3,y-8,4+lean,y-8,'#',5)
    a.line(-3,y-8,4+lean,y-8,'b',4)
    a.line(-4,y-6,4+lean,y-6,'d',1)
    a.line(1,y-5,6+lean,y-5,'L')
    hand_x=(13 if side else 10)+round(3*sin(lift*2.))
    hand_y=y-8-round(lift*6)
    a.line(3,y-9,hand_x,hand_y,'#',4)
    a.line(3,y-9,hand_x,hand_y,'d',3)
    a.line(4,y-10,hand_x,hand_y,'c',2)
    a.stamp(3+lean,y-12,'.#####. #LLLWW# #MMLLL# #BBMMS# .#####.')
    if side==1: a.stamp(4+lean,y-28,HORN,mirror=True)
    if side==0:
        feather(a,-1+lean,y-24,pulse,lift)
        a.stamp(-9+lean,y-24,IRON)
    else:
        a.stamp(-9+lean,y-24,SALLET)
        a.stamp(-12+lean,y-28,HORN)
    cape(a,y,pulse,lift)
    a.stamp(-7+lean,y-12,'.#############. #yyyyyyyyyyyyg# #ggggggggggggg# .#hhhhhhhhhhr#. ..###########..')
    a.stamp(3+lean,y-12,BUTTON)
    weapon(a,hand_x,hand_y,lift,pulse)
    assert not a.overflow,(side,i,sorted(a.overflow))
    return a.im

# Stone, leaves and flowers are deliberately larger than the battlefield grain.
# The same palette follows both corners of the title.
FOOTINGS=[
    '3a2944 524766 776388 967f95 d7b6ae fbe4bc',
    '361e3c 633044 924643 c36e46 ffd08a ffef9a',
    '2e2449 524568 73648a a293bc c1deff fffced',
    '17152f 261b44 392755 5c4a7f 9379aa d5acd0',
    '31213a 5f3c63 88526f ad6f8b f6bdad ffe7bf',
    '1d2149 494069 655284 8977a5 dabfd9 fff2c0',
    '190e28 2c142d 451e37 613043 8e433a da503e',
    '121b3c 113259 135375 1f8598 32b4bd 8affd8',
    '201533 433149 67515b 906565 de8f56 ffda91']
THICKETS=[
    '162739 134344 27734c 76b938 c7e644',
    '32122e 6f1536 cb2d2e ff6833 ffcd3a',
    '25234d 374f7f 779dca b6dbff fffdea',
    '170e2d 151733 213454 2c687e 55ad9c',
    '391733 872347 ca4260 ff828c ffc9c7',
    '132342 0e3e58 166863 83b951 bfeb61',
    '1b0e27 411028 b72625 f8461c f39c2c',
    '07173b 083c5f 007895 06c3c8 97fff5',
    '321c3a 682c38 b1532c f49c35 ffd969']
INK='211c33'


def branch(d,x,y,x1,y1):
    for dx,dy,c in [(1,0,INK),(-1,0,INK),(0,1,INK),(0,-1,INK),(0,0,'774347')]:
        d.line(c,x+dx,y+dy,x1+dx,y1+dy)


def tuft(d,x,y,h,p):
    for m in (-1,0,1):
        u=x+m*round(h*.6)
        v=y-h+abs(m)*rng.randint(-1,4)
        d.poly(p[0],x-3,y,x-2,v+4,u-2,v-1,u+1,v-1,x+2,v+4,x+3,y)
        d.poly(p[2],x-2,y,x-1,v+5,u-1,v,u,v,x+2,y)
        d.line(p[3],u,v,x,v+5)
        d.dot(u,v,p[4])


def daisy(d,x,y,k):
    p=['765169','c2c3d4','fff7de','ffb638']
    if k==4: p=['933259','eb4b6e','ff98a6','ffd666']
    if k==5: p=['543b83','8777dd','e9cdff','ffb637']
    if k==7: p=['733867','cb5086','fe9986','fff69b']
    d.egg(x,y,4,4,INK)
    for u,v in [(0,-2),(2,0),(1,2),(-2,2),(-2,0)]:
        d.box(x+u-1,y+v-1,3,3,p[1])
        d.box(x+u-1,y+v-1,2,2,p[2])
    d.box(x-1,y-1,3,3,p[0])
    d.box(x-1,y-1,3,2,p[3])
    d.dot(x-1,y-1,'ffffd5')


def drift(d,x,y,r,p):
    d.egg(x,y,r,r//2,p[0])
    d.egg(x,y-1,r-1,r//2-1,p[2])
    d.egg(x-1,y-2,r-2,r//2-2,p[4])
    d.box(x+1,y+1,3,2,p[3])
    d.box(x-3,y+1,2,3,p[3])


def ledge(k):
    d=Sheet(58,32)
    p=FOOTINGS[k].split()
    t=THICKETS[k].split()
    d.poly(INK,0,9,4,7,8,3,47,3,53,7,54,12,52,16,54,19,56,31,0,31)
    d.poly(p[0],0,10,16,5,47,5,52,8,53,11,49,18,52,20,54,31,0,31)
    for s in range(5):
        x=3+10*s
        v=18+rng.randint(0,8)
        d.poly(p[1],x-6,29,x-3,14,x,8,x+8,8,x+6,16,x+2,26)
        d.poly(p[2],x-5,20,x+1,8,x+6,8,x+2,15,x-1,16)
        d.line(p[3],x+6,10,x-2,v)
        d.line(p[0],x+8,11,x+2,19,x,23)
    d.poly(p[3],0,10,5,8,10,4,45,4,51,8,51,11,38,12,32,10,17,12,10,11,0,13)
    d.poly(p[4],0,9,5,8,10,4,45,4,51,8,48,10,36,11,29,10,20,10,9,11)
    d.line(p[5],9,4,45,4)
    d.line(p[5],0,9,6,9,11,10,19,10)
    d.line(p[5],33,10,45,10,49,9)
    for i in range(16): d.box(rng.randint(5,44),rng.randint(6,10),rng.randint(1,3),1,rng.choice(p[3:]))
    for x,y in [(19,10),(39,10)]: d.line(p[2],x,y,x-2,y+2,x-4,y+2)
    if k==2:
        drift(d,14,7,12,t)
        drift(d,33,8,10,t)
        drift(d,44,9,8,t)
        for x,y,r in [(5,27,11),(40,32,13),(49,28,8),(2,20,7)]: drift(d,x,y,r,t)
    elif k==6:
        for x,y in [(0,19),(17,26),(34,22),(3,32)]:
            d.line(t[3],x,y,x+6,y-1,x+7,y-4,x+11,y-4,x+14,y-9)
            d.line(t[2],x+10,y-3,x+7,y+5)
            d.box(x+4,y-1,2,1,t[4])
        for x,y in [(4,31),(39,34),(52,30)]: drift(d,x,y,7,t)
    elif k==8:
        for x in [1,44]:
            for j,c in enumerate((INK,t[1],t[3],t[4])):
                w=7-2*j
                d.box(x+j,11+j,w,22,c)
                d.box(x+j,11+j,11-2*j,w,c)
            for y in (19,28):
                d.box(x-1,y,9,4,INK)
                d.box(x,y,7,2,t[3])
        for x in (14,30): tuft(d,x,32,8,THICKETS[0].split())
    elif k==7:
        for x,y in [(0,19),(7,24),(13,29),(49,30),(43,21)]:
            d.box(x-2,y,5,23,t[1])
            d.box(x,y,2,21,t[2])
            for r,c in enumerate(t[::-1]): d.egg(x,y,5-r,3-r//2,c)
        daisy(d,27,27,7)
        daisy(d,34,24,7)
    else:
        for x in (1,9,18,22,40,46,53):
            tuft(d,x,32,rng.randint(6,15),t)
        if k==1:
            branch(d,1,20,5,2)
            for x,y in [(2,5),(7,8),(45,16),(39,25),(50,22)]:
                d.egg(x,y,4,3,t[1])
                d.poly(t[2],x,y+4,x-4,y-2,x-2,y-2,x-2,y-5,x+1,y-2,x+4,y-4,x+3,y+1)
                d.line(t[4],x-2,y-4,x,y+2)
                d.line(t[3],x-1,y,x+4,y-4)
        elif k==3:
            d.box(6,15,6,14,p[0])
            d.box(8,15,2,14,p[3])
            d.egg(9,14,8,4,INK)
            d.egg(9,13,7,3,p[3])
            d.box(3,15,13,1,'d98451')
            d.egg(9,12,7,2,INK)
            d.box(4,12,11,1,'eb6434')
        else:
            for x,y in [(5,17),(12,25),(45,21),(51,28)]: daisy(d,x,y,k)
            if k==4:
                branch(d,1,25,3,9)
                branch(d,3,9,12,3)
                for x,y in [(3,9),(6,3),(12,4)]: daisy(d,x,y,k)
            if k==5:
                for x,y in [(2,12),(6,16),(46,16),(45,12)]: daisy(d,x,y,k)
    return d

def bough(k):
    d=Sheet(64,32)
    p=THICKETS[k].split()
    d.poly(INK,0,33,0,0,43,0,29,7,20,12,8,18,4,22)
    d.poly('522c3a',0,29,0,0,39,0,28,6,19,11,7,16,3,22)
    d.poly('95504a',0,22,1,11,17,8,8,12,4,15)
    d.line('c47755',1,21,4,15,15,10)
    for x,y in [(1,10),(13,6),(24,8),(32,4),(41,3),(51,-3),(58,-5)]:
        r=rng.randint(5,9)
        d.egg(x,y,r,r-2,INK)
        d.egg(x,y-1,r-1,r-3,p[1])
        d.egg(x+1,y-3,r-2,r-4,p[2])
        if k==2:
            drift(d,x,y-2,r,p)
        else:
            for j in range(6):
                u=x+rng.randint(-r+2,r-2)
                v=y+rng.randint(-r+2,-1)
                d.box(u,v,3,2,p[3])
                d.box(u+2,v-1,2,2,p[4] if j%3==0 else p[3])
            if k==4 and x<40: daisy(d,x+3,y-2,4)
    return d


def bake():
    rng.seed(198908)
    atlas=Sheet(512,416+32*9)
    for side in range(2):
        slots=set()
        for i in range(32):
            a=officer(side,i)
            slots.add(a.tobytes())
            atlas.im.paste(a,(i%8*64,side*208+i//8*52))
        assert len(slots)>=24,len(slots)
    for k in range(9):
        for side in range(2):
            atlas.paste(ledge(k),side*64,416+k*32)
            atlas.paste(bough(k),128+side*64,416+k*32)
    return atlas.im


def contact(path,atlas):
    p=Image.new('RGB',(260,288),'#4bacde')
    for k in range(9):
        y=416+k*32
        a=atlas.crop((0,y,256,y+32))
        p.paste(a,(2,32*k),a)
    p.resize((780,864),Image.Resampling.NEAREST).save(path)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    atlas=bake()
    if args.check:
        with Image.open(OUT) as f:
            assert f.size==atlas.size and f.tobytes()==atlas.tobytes()
    else: atlas.save(OUT,optimize=True)
    if args.proof: contact(args.proof,atlas)
    print('64 command poses and nine sets of paired foreground art verified.')
