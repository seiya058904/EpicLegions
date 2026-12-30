"""Shared ornaments, command book and native-pixel world map. No raster inputs."""
from argparse import ArgumentParser
from math import sin, cos, tau, hypot
from pathlib import Path
from PIL import Image
import landscape as l
import keeps
from landscape import Sheet, mix, R, rng, rgb

PATH=Path(__file__).resolve().parents[1]/'art'/'heraldry.png'
INK='251934'
LINE='42243b'
NAVY='28345c'
BLUE='2259a2'
SKY='4cbbde'
TURQ='43e6dc'
GOLD='ffbc41'
GILT='ffd564'
LIT='fff5ac'
BRONZE='ad562f'
CREAM='fff3ce'
PAPER='ffe9ad'
TEA='d48e56'
COPPER='ac633c'
BROWN='69303b'
ROUTE=[(36,100),(91,137),(146,96),(203,134),(260,98),(318,137),(375,98),(437,130)]
BIOMES=[
 '214952 3e8863 82ba49 c2e968 fff690','713d48 b66639 df9934 f7c95e fff6ac',
 '612f47 9c3644 da4e27 ff8a38 ffce51','23364c 286481 339f94 68d09c eaf5bd',
 '374375 5965a1 9fbbec def5ff ffffff','242054 353c84 455eae 78dbce abffe4',
 '361e3e 592841 7d344f d35635 ffaf44','241732 482046 6b3657 b03552 ff7952',
]


def slab(d,x,y,w,h,r,c):
    d.box(x+r,y,w-2*r,h,c)
    d.box(x,y+r,w,h-2*r,c)
    for i in range(1,r):
        d.box(x+i,y+r-i,w-i*2,h-(r-i)*2,c)


def ruby(d,x,y,r=4,colors=None):
    palette=colors or [INK,BRONZE,GOLD,LIT,'fffefa']
    for i in range(r+1):
        n=r-i
        d.poly(palette[min(i,len(palette)-1)],x,y-n,x+n,y,x,y+n,x-n,y)


def feather(d,x,y,s,n):
    # Continuous trailing edge with staggered, overlapping primaries.
    for i in range(n):
        j=x+s*i*2
        k=y-i*4
        w=15+i*3
        height=6+i
        for inset,col in [(0,INK),(2,'73638c'),(3,'c5c8e0'),(4,'fff4d7')]:
            end=j+s*(w-inset)
            bottom=k-inset+6
            d.poly(col,j-7*s,k+3-inset,j-6*s,k-7+inset,
                   j+s*9,k-7+inset,end,k-height+inset,end-s*2,k-height+5,
                   j+s*(w-6),k-1,j+s*(w-12),bottom)
        d.line('fffce8',j-2*s,k-4,j+9*s,k-4,j+s*(w-4),k-height+3)
        if i%2==0: d.line('c58a62',j+5*s,k+3,j+s*(w-9),k+1)

def ribbon(d,x,y,w,h,colors):
    # Hollow tails and a small folded return under either end.
    low,mid,lit=colors
    for s in (-1,1):
        u=x+((w-1) if s==1 else 0)
        d.poly(INK,u-8*s,y+4,u+19*s,y+6,u+11*s,y+h//2+5,u+18*s,y+h+6,u-9*s,y+h+4)
        d.poly(low,u-6*s,y+7,u+14*s,y+8,u+8*s,y+h//2+5,u+14*s,y+h+4,u-7*s,y+h+2)
        d.line(GOLD,u,y+7,u+15*s,y+7)
        d.line(GOLD,u,y+h+1,u+13*s,y+h+3)
        d.poly(INK,u,y+h-1,u-9*s,y+h+4,u-9*s,y+h-5)
    slab(d,x,y,w,h,3,INK)
    slab(d,x+2,y+1,w-4,h-3,2,mid)
    d.box(x+3,y+2,w-6,1,lit)
    d.box(x+3,y+h-4,w-6,2,low)
    d.box(x+4,y+h-3,w-8,1,GOLD)
    for u in [x+7,x+w-8]: ruby(d,u,y+h//2,3)


def shield(d,x,y,red):
    colors=['6e1e42','d33243','ff7950'] if red else ['183776','176fc3','46deed']
    for i,col in enumerate([INK,GOLD,BRONZE,INK,*colors[:2]]):
        w=12-i
        h=10-i
        d.poly(col,x-w,y-h,x,y-h-3,x+w,y-h,x+w-1,y+3,x,y+h+4,x-w+1,y+3)
    d.poly(colors[2],x-6,y-5,x,y-7,x,y+6,x-5,y+3)
    if red:
        d.line(LIT,x-4,y-4,x-3,y+1,x+3,y+1,x+4,y-4)
        d.box(x,y-4,1,10,CREAM)
    else:
        d.poly(LIT,x,y-6,x+2,y-1,x+5,y,x+2,y+1,x,y+6,x-2,y+1,x-5,y,x-2,y-1)
        d.box(x,y-2,1,4,CREAM)
    d.dot(x-8,y-9,CREAM)


def hill(d,x,y,r,h,p,snow=False):
    for i in range(-r,r+1):
        k=1-abs(i/r)
        top=y-int(h*k)-R(0,2)
        d.box(x+i,top,1,y-top,p[1] if i>0 else p[2])
        if i<0:
            d.box(x+i,top,1,R(2,5),p[3])
            if i%6==1: d.box(x+i,top+5,1,max(1,y-top-10),p[1])
        if snow and k>.62:
            d.box(x+i,top,1,round((k-.53)*h)+R(-1,1),p[4] if i<=1 else p[3])


def district(d,x,y,idx):
    pal=BIOMES[idx].split()
    rings=[(0,7,37,12),(-20,5,20,9),(22,7,17,8),(-8,-2,30,11),(4,-8,27,11)]
    for dy,tint in [(7,'194568'),(4,SKY),(3,'caf8e0'),(2,pal[0]),(0,pal[1]),(-3,pal[2])]:
        for j,k,w,h in rings:
            d.egg(x+j,y+k+dy,w,h,tint)
    for u in range(-33,34):
        h=round(10*(1-(abs(u)/36)**2))
        edge=y+6+h
        if u%5<2: d.box(x+u,edge,2,R(1,4),pal[1])
        if R(0,3): d.box(x+u,edge-R(4,7),R(2,4),1,pal[3])
    if idx in (4,6):
        hill(d,x+7,y-8,26,40,pal,idx==4)
        hill(d,x-20,y-6,14,29,pal,idx==4)
    for j in range(36):
        u=R(-32,30)
        v=R(-10,9)
        if abs(u)<13: continue
        if j%6==0:
            if idx<=2: l.shrub(d,x+u,y+v-3,R(4,6),pal[1:4])
            elif idx in (3,4,5): l.pine(d,x+u,y+v,R(11,25),pal[0],pal[1],pal[4] if idx==4 else None)
            else: l.rock(d,x+u,y+v,R(3,6),pal[:4],R(1,3))
        else:
            d.box(x+u,y+v,R(1,4),1,rng.choice(pal[1:]))
    if idx==0:
        l.mill(d,x-19,y-14)
    if idx==2:
        for j in (17,24,29):
            d.box(x+j,y-13,1,12,pal[0])
            l.shrub(d,x+j,y-14,R(5,8),pal[1:4])
    if idx==6:
        for i in range(10):
            d.box(x+R(-12,11),y-R(47,61),R(1,2),R(1,3),rng.choice([GOLD,'ff6331']))


def globe():
    d=Sheet(480,188)
    l.a=l.AIR[0].split()
    l.p=l.EARTH[0].split()
    l.stage=0
    # A single continuous dawn-to-eclipse horizon.
    for y in range(0,188,2):
        for x in range(0,480,3):
            if y<75:
                a=mix('4f9fe1','ffedb5',y/75)
                b=mix('483571','e78376',y/75)
            else:
                a=mix('79dfe3','2486ba',(y-75)/113)
                b=mix('935897','433b7b',(y-75)/113)
            d.box(x,y,3,2,mix(a,b,(x/480)**1.6))
    for x in [13,99,179,251,384,447]:
        l.a=l.AIR[min(7,x//60)].split()
        l.cloud(d,x,R(49,66),R(9,15))
    for i in range(30):
        x=R(0,480)
        pal=[mix('488ac1','663b74',x/480),mix('679fcb','a25d87',x/480),
             mix('94c5df','d98891',x/480),mix('d0eaf2','f5ad91',x/480),'fff9e7']
        hill(d,x,75+R(-2,2),R(9,32),R(8,29),pal,x<340)
    for i in range(270):
        x,y=R(0,479),R(76,186)
        d.box(x,y,R(2,14),1,mix('bff4de','cb7ba3',x/480))
    for i,(x,y) in enumerate(ROUTE):
        l.a=l.AIR[i].split()
        l.p=l.EARTH[i].split()
        l.stage=i
        district(d,x,y,i)
    # Restore the route over headlands with larger, warm beads.
    for i in range(7):
        x,y=ROUTE[i]
        u,v=ROUTE[i+1]
        for n in range(12):
            t=n/11
            a=round(x+(u-x)*t)
            b=round(y+(v-y)*t-6*sin(t*tau))
            d.egg(a,b+1,2,2,'523443')
            d.egg(a,b,2,2,'924639')
            d.box(a-1,b-1,3,3,GOLD)
            d.box(a-1,b-1,2,2,LIT)
    return d


def fortress_mark(idx):
    # Render the same native architectural definition at map scale.
    d=Sheet(54,56)
    original=keeps.regional(idx,1,0).im
    resized=original.crop((0,32,80,182)).resize((24,42),Image.Resampling.NEAREST)
    d.egg(27,46,18,5,'413050')
    d.egg(27,44,16,5,'ae6748')
    d.egg(27,43,16,4,'ffd377')
    d.im.alpha_composite(resized,(15,3))
    # Sharpen the arch and give it an individual pennon at this scale.
    d.box(21,39,6,6,INK)
    d.egg(24,39,2,3,INK)
    d.box(23,42,2,3,'ff8338')
    d.box(25,28,5,5,'d03744')
    d.box(27,29,1,3,GILT)
    if idx==3:
        d.box(26,16,4,6,INK)
        d.box(27,17,2,4,GOLD)
    return d


def preview_ground(kind):
    # Miniature stage for the two-page guide. Ground anchor is row 85.
    d=Sheet(192,102)
    sky,low,light,far,near,rim,grass,dirt=[
        '4577b6 94dae3 fff6bf 5397ad 305783 bfe862 509761 78424f',
        '3a295e cd7980 fdd770 785186 422e60 ffa74a de5432 602641',
        '435c9b c4def0 ffeeb1 7184b5 544b8a f2fffe 82a9ce 585385',
        '251d4c 6873b6 b5ffe1 3c4a8c 262354 a7f995 328a97 433164',
    ][kind].split()
    for y in range(0,102,3): d.box(0,y,192,3,mix(sky,low,y/102))
    glow=Sheet(192,102)
    glow.halo(144,24,27,light,145)
    d.paste(glow)
    d.egg(144,24,10,10,light)
    for i in range(20):
        x,y=R(0,191),R(0,60)
        if kind in (1,3):
            d.dot(x,y,light)
            if i%4==0: keeps.star(d,x,y,1,light)
        else: d.box(x,y,R(4,21),1,mix(low,light,.34))
    for i in range(12):
        x=R(0,192)
        hill(d,x,77,R(11,35),R(12,37),[low,far,mix(far,low,.35),low,light],kind==2)
    for x in [9,44,166,178,191]:
        h=R(17,36)
        l.tower(d,x,79,7,h,near,far,near,light)
    for y in range(76,102,2): d.box(0,y,192,2,mix(far,near,(y-76)/26))
    for i in range(30):
        x=R(0,189)
        d.box(x,R(76,93),R(1,8),1,far if i%3 else low)
    for x in [4,15,184,190,33,154]:
        l.pine(d,x,96,R(18,42),near,far,rim if kind==2 else None)
    for x in [8,19,177,148,181,42]:
        l.shrub(d,x,88,R(6,14),[near,grass,rim])
    for y,w,h,col in [(94,76,14,INK),(91,73,11,dirt),(86,74,9,grass),(84,70,7,rim),(84,67,6,'d9ad75')]:
        d.egg(96,y,w,h,col)
    for i in range(40):
        x=R(30,157)
        d.box(x,R(89,96),R(1,3),1,rng.choice([dirt,grass,rim]))
    return d


def open_book():
    d=Sheet(456,248)
    slab(d,0,6,456,240,8,INK)
    slab(d,2,8,452,236,6,'6c3437')
    slab(d,4,9,448,231,5,'943f31')
    slab(d,5,10,446,228,4,BROWN)
    slab(d,206,3,44,245,4,INK)
    slab(d,208,5,40,241,3,BRONZE)
    for x in [213,225,238]:
        d.box(x,8,2,236,LINE)
        d.box(x+2,8,1,236,GOLD)
    for s in [-1,1]:
        # A cross section of the curled page block, including the gutter shadow.
        for i in range(0,220):
            u=228+i if s>0 else 227-i
            bend=round(6*(max(0,(30-i)/30)**2)+7*(max(0,(i-158)/61)**2))
            depth=7+round(i/70)
            c=mix(PAPER,CREAM,.75)
            if i<17: c=mix('b05b3c',c,(i/17)**.47)
            if i>206: c=mix(c,TEA,min(.75,(i-206)/20))
            d.box(u,bend+1,1,231+depth//2,INK)
            d.box(u,bend+2,1,229+depth//2,BROWN)
            d.box(u,bend+3,1,227+depth//2,TEA)
            d.box(u,bend+5,1,220,c)
            for j,col in [(4,LIT),(225,COPPER),(227,PAPER),(230,PAPER),(233,BRONZE)]:
                d.dot(u,bend+j,col)
            if 12<i<205:
                d.dot(u,bend+10,'da9c68')
                d.dot(u,bend+11,'fffcde')
                d.dot(u,bend+219,'da9c68')
                d.dot(u,bend+220,'fffcde')
        u=228 if s>0 else 227
        for j in [13,210]:
            d.box(u+j*s,19,1,198,'dd9e68')
            d.box(u+j*s+1,19,1,198,'fffcde')
        for x in [21,199]:
            for y in [17,215]: ruby(d,u+x*s,y,3,[TEA,GOLD,LIT,CREAM])
        for y,t in [(6,1),(244,-1)]:
            u=0 if s==1 else 455
            for i,col in enumerate([INK,BRONZE,GOLD,LIT,GOLD]):
                w=34-i*4
                j=u+s*i
                k=y+t*i
                d.poly(col,j+s*3,k,j+s*w,k,j+s*3,k+t*(w-3),j,k+t*w,j,k+t*4)
            ruby(d,u+s*8,y+t*8,5,[INK,BRONZE,LIT,'1a468e','3db9e6',CREAM])
    for y in [47,88,134,177,209]:
        for x in [222,233]:
            d.egg(x,y,3,4,'d69463')
            d.egg(x,y,2,3,LINE)
        slab(d,220,y-3,16,7,2,INK)
        slab(d,221,y-3,14,5,2,BRONZE)
        d.box(222,y-2,12,2,GOLD)
        d.box(223,y-2,7,1,LIT)
    return d


def crest():
    # Keep the blue sky visible. Two short wings and two plain cloth tails.
    d=Sheet(384,112)
    for s in [-1,1]:
        u=192+104*s
        for j in range(4):
            x=u+4*s*j
            y=63-j*6
            d.poly(INK,u-8*s,y+7,x+8*s,y+5,x+17*s,y-4,x+18*s,y-9,u-9*s,y-2)
            d.poly('8287b6',u-6*s,y+5,x+8*s,y+3,x+16*s,y-5,x+16*s,y-7,u-8*s,y)
            d.poly('fff5d9',u-7*s,y+2,x+6*s,y,x+16*s,y-7,u-5*s,y)
            d.line('dae2f8',u,y+2,x+9*s,y,x+12*s,y-2)
    ribbon(d,94,77,196,22,['201a40','363463','7686b4'])
    return d

def star_medal(d,x,y,lit):
    palette=[INK,BRONZE,GOLD,GILT,LIT] if lit else [INK,'513557','7d5b6f','976d72','b79280']
    for i,rad in enumerate([12,10,9,8]):
        edges=[]
        for j in range(10):
            r=rad if j%2==0 else rad*.55
            edges.extend([x+round(r*sin(tau*j/10)),y-round(r*cos(tau*j/10))])
        d.poly(palette[i],*edges)
    d.poly(palette[4],x,y-8,x+1,y-1,x-6,y-2,x-2,y-3)
    d.poly(palette[2],x,y+1,x+3,y,x+5,y+6,x,y+4)
    d.line(palette[4],x-5,y+5,x-4,y+1,x-2,y)
    if lit: d.box(x-2,y-2,2,2,'fffbea')


def action(d,x,y,kind):
    # A 25-pixel cap pair sized to a 9-slice rectangle.
    top,face,shade,base=[
        'ffffe8 fff2c8 f0bf78 b06c4a','fffccb ffda50 ffad29 cd531d',
        'deffda 80e4c7 3bb5ad 226090','fff2bb ff9678 d95752 922e48',
        'e6c2a2 bda59a 966e6c 64405a','579adc 29396e 242b56 1f193d',
    ][kind].split()
    slab(d,x,y,28,28,6,INK)
    slab(d,x+1,y+1,26,25,5,base)
    slab(d,x+2,y+1,24,23,5,top)
    slab(d,x+2,y+3,24,21,4,shade)
    slab(d,x+3,y+3,22,18,4,face)
    d.box(x+5,y+18,18,3,mix(face,shade,.46))
    d.box(x+7,y+2,14,2,top)
    d.box(x+7,y+23,14,1,base)
    d.box(x+4,y+6,1,3,top)
    d.box(x+5,y+5,2,2,top)
    d.dot(x+22,y+19,top)
    d.dot(x+23,y+18,top)


def panels(d):
    # Banner for labels and the result screen.
    ribbon(d,20,822,216,22,['212050','273a78','69c3f5'])
    ribbon(d,20,855,216,22,['531c41','9a3046','ff9970'])
    for i in [0,1]:
        shield(d,15+i*32,907,i)
        star_medal(d,84+i*30,907,i==0)
    for i in range(6): action(d,i*30,926,i)
    # Waxed dark timber under the combat cards. Reusable in other panels.
    base=956
    for y,col in enumerate([INK,BRONZE,GOLD,LIT,BRONZE,INK]):
        d.box(0,base+y,480,1,col)
    for j in range(4):
        y=base+6+15*j
        d.box(0,y,480,15,'492641')
        d.box(0,y,480,11,'633644')
        d.box(0,y,480,1,'955044')
        d.box(0,y+13,480,2,'2a1b33')
        for x in range(0,480,16):
            d.box(x+R(0,8),y+R(2,9),R(4,19),1,rng.choice(['532b40','824243']))
    for x in [3,478]:
        for y in [961,1016]: ruby(d,x,y,4)
    # Icon-sized leaf flourishes for the primary action.
    for s in [1,-1]:
        u=225 if s==1 else 244
        d.line(BRONZE,u,946,u+s*6,942,u+s*8,937)
        for i in range(3):
            x=u+s*(2+i*3)
            y=943-i*3
            d.poly(BRONZE,x,y,x+s,y-3,x+s*2,y-5,x+s*2,y-2)
            d.poly(BRONZE,x+s,y+1,x+s*4,y+1,x+s*6,y-1,x+s*4,y-1)
    for s in [-1,1]:
        feather(d,320+s*18,924,s,5)
    # Small golden turned corner.
    for i,col in enumerate([INK,BRONZE,GOLD,LIT]):
        d.poly(col,408+i,826+i,422-i,826+i,408+i,840-i)
    d.dot(411,829,CREAM)


def bake():
    rng.seed(71412)
    d=Sheet(512,1024)
    d.paste(globe())
    for i in range(8): d.paste(fortress_mark(i),i*54,192)
    rng.seed(5132)
    d.paste(open_book(),0,250)
    for i in range(4): d.paste(preview_ground(i),i%2*192,500+i//2*102)
    d.paste(crest(),0,710)
    panels(d)
    return d.im


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    canvas=bake()
    if args.check:
        with Image.open(PATH) as original:
            assert canvas.size==original.size and canvas.tobytes()==original.tobytes()
        assert canvas.crop((0,0,480,188)).getchannel('A').getextrema()==(255,255)
        assert canvas.crop((0,500,384,704)).getchannel('A').getextrema()==(255,255)
        print("8 landmarks, 4 miniature scenes, ornaments and command book match.")
    else:
        canvas.save(PATH,optimize=True)
