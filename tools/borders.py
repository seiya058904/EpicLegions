"""Foreground miniatures, light masks and siege details on the native pixel grid."""
from argparse import ArgumentParser
from random import Random
from math import sin, cos, pi
from PIL import Image
from landscape import Sheet, OUT, mix

# Each dialect has a foreground ink, a metal/leaves ramp and a glint.
PALETTES = [
    "192940 245356 41826a 91bf54 ffe99c", "342337 684044 bd7537 f5bd4a fff39b",
    "321a36 631f3b a63936 f0673b ffd85a", "172036 2c3a54 3c646a 60948a b1e6dd",
    "221e43 40366a 756f9c b1b0e0 ffe9f4", "11162e 172857 25557e 37a49f 92ffde",
    "211329 3a2039 753045 db4434 ff9941", "160e26 361534 612342 ab3842 ff8c4d",
    "142842 2a4c65 a96341 f5ad59 fff9b9", "281d47 49305e ae445e f28b9a fff5b5",
    "172944 225450 509746 bed458 ffe365", "2d1831 763043 b8562d ed9636 fff686",
    "13113a 2d2367 4751af 37b7cf bbffff", "1d102d 461e43 912944 ec553e ffd368",
    "14203a 2b3b61 307bb0 52cade dbffff", "231136 4c204f b44853 f89553 ffe598",
    "191e3e 37405e 777389 d49b65 fff4ad", "25203e 36514b 628445 a9cb57 fff188",
    "28203b 2f6267 429a7b 73ddb2 fffcc6", "331d3c 5c2333 b64a2b fa8f3b fff08a",
    "1c2546 2a427b 7e8bb0 b9e1ff ffffff", "1c1028 45172e 913134 e95724 ffc435",
    "12183c 203064 166388 2aafb0 9cffd7", "180e35 342355 63408a c88edb ffe7a7",
    "152641 284672 448394 d48b50 fff6bf", "3c2446 713440 b96736 f1bd54 fff499",
    "221931 412554 695083 b9a2ce fff5ca", "311636 702448 b54362 fb94a2 fff1bd",
    "231036 4e1546 ab2b54 f57849 ffdf79", "100f2d 171e42 2d4168 57739a ffce74",
    "240f26 4a102d 9d2438 fc5e22 ffeb51", "231c50 463f79 7167ae ecaa62 fff7c1",
]
# Sight-line anchors. A road has two sides and a different story at each end.
TRIMS = [
    'fence bloom','grain fence','reed maple','reed pier','pine crystal','crystal reed','slag chain','chain slag',
    'pier shell','petal pier','honey fence','urn palm','crystal spore','lamp pier','pier crystal','chain urn',
    'signal fence','reed signal','rose bloom','maple wheel','pine signal','wheel slag','shell spore','signal crystal',
    'pier chain','grain wheel','pawn chain','petal rose','lamp lamp','lamp chain','slag urn','rose crown',
]


def corner(k,side):
    p=PALETTES[k].split()
    ink,shade,mid,hi,tip=p
    name=TRIMS[k].split()[side]
    r=Random(8793+k*31+side)
    n=r.randint
    d=Sheet(148,32)
    for x in range(0,130,3):
        y=21+int(x*.069)+n(-1,1)
        d.egg(x,y,5,n(2,4),ink)
        d.box(x,y-n(0,2),n(3,9),3,shade)
        d.box(x,y-2,n(1,5),1,mid)
        if n(0,3)==0: d.box(x,y-3,n(1,3),1,hi)
    if name in ('fence','pier','chain','lamp','signal','wheel','pawn','crown'):
        for y in [11,15]:
            if name=='fence':
                d.line(ink,4,y+1,49,y+3,90,y+6,90,y+9,6,y+5)
                d.line(mid,4,y+2,49,y+4,90,y+7)
            else:
                for x in range(18,100):
                    v=y+int(5*sin((x-18)*pi/41))+int((x-18)/20)
                    if (x-18)>41: v+=int(10*abs(sin((x-18)*pi/41)))
                    d.box(x,v,2,2,ink)
                    if x%3==0: d.dot(x,v,mid)
        for j,x in enumerate([18,59,100]):
            y=[6,10,13][j]
            d.box(x-4,y,9,27-y,ink)
            d.box(x-2,y+2,3,23-y,shade)
            d.box(x+1,y,2,23-y,mid)
            d.box(x-3,y+1,7,2,hi)
            d.box(x-4,y+5,9,3,ink)
            d.box(x-3,y+5,7,1,mid)
            d.dot(x+2,y+5,tip)
        if name in ('lamp','signal'):
            x=59 if name=='lamp' else 18
            y=2 if name=='lamp' else 0
            d.box(x-6,y+2,13,12,ink)
            d.box(x-4,y+3,9,8,hi)
            d.box(x-3,y+4,6,6,tip)
            d.box(x,y+3,1,9,shade)
            d.box(x-7,y+2,15,1,ink)
            d.box(x-4,y,9,2,shade)
            d.box(x-3,y,7,1,hi)
            light=Sheet(23,23)
            light.halo(11,11,11,tip,68)
            d.paste(light,x-11,y-4)
        if name=='wheel':
            for x,y,w in [(34,20,12),(82,21,7)]:
                for i in range(8):
                    t=i*pi/4
                    d.line(mid,x,y,x+round(w*cos(t)),y+round(w*sin(t)))
                d.g.ellipse((x-w,y-w,x+w,y+w),outline=(*bytes.fromhex(ink),255),width=3)
                d.g.arc((x-w+1,y-w+1,x+w-1,y+w-1),180,300,fill=(*bytes.fromhex(hi),255))
                d.egg(x,y,3,3,ink)
                d.dot(x,y,tip)
        if name in ('pawn','crown'):
            x=59
            d.poly(ink,x-7,16,x-4,11,x-4,6,x+4,6,x+4,11,x+7,16)
            d.box(x-6,13,13,2,hi)
            d.egg(x,6,5,5,ink)
            d.egg(x,6,4,4,mid)
            d.egg(x+2,4,1,1,tip)
            if name=='crown':
                for j in [-1,0,1]: d.line(hi,x+j*4,7,x+j*6,2)
    elif name in ('slag','shell','crystal','urn'):
        for i in range(12):
            x=n(7,111)
            y=n(21,25)
            h=n(5,15 if name!='crystal' else 21)
            w=n(4,8)
            d.poly(ink,x-w,y,x-w+2,y-h+4,x+2,y-h,x+w,y-h//2,x+w,y)
            d.poly(shade,x-w+2,y-1,x+2,y-h+2,x+1,y-2)
            d.poly(mid,x+3,y-h+3,x+w-1,y-h//2,x+3,y-1)
            d.line(hi,x-w+3,y-h+5,x+2,y-h+1,x+w-1,y-h//2)
            d.dot(x+2,y-h+1,tip)
        if name=='urn':
            d.egg(38,16,8,9,ink)
            d.egg(38,16,6,7,mid)
            for y in (7,13,19):
                d.box(31,y,15,3,ink)
                d.box(32,y,13,1,hi)
    else:
        for j in range(52):
            x=n(4,115)
            y=n(20,24)
            h=round(n(6,18)*(1-x/175))
            dx=n(-7,8)
            d.poly(ink,x-3,y,x+dx,y-h,x+2,y)
            d.line(shade if j%3 else mid,x+1,y,x+dx,y-h+2)
            d.line(hi if j%3==0 else mid,x+dx,y-h,x+dx//2+1,y-h//2)
        for j in range(12):
            x=n(9,111)
            y=n(9,17)+x//24
            d.line(ink,x-3,24,x,y)
            if name in ('reed','grain','pine','palm'):
                for a in range(5):
                    dx=1 if a%2 else -1
                    d.line(hi if a%2 else mid,x,y-a,x+dx*(2 if name!='palm' else 6),y-a-2)
                d.dot(x,y-7,tip)
            elif name in ('spore','honey'):
                d.egg(x,y,5,3,ink)
                d.egg(x,y-1,4,2,hi)
                d.box(x-2,y-2,2,1,tip)
            else:
                d.egg(x,y,3,2,mid)
                d.box(x-1,y-3,3,6,hi)
                d.box(x-3,y-1,7,2,hi)
                d.box(x,y-1,2,2,tip)
    # Break the bottom edge with a second, nearer plane of leaves.
    for i in range(39):
        x=n(6,138)
        y=n(20,26)+x//44
        d.egg(x,y,4,2,ink)
        d.box(x-2,y-2,4,1,mid if i%5 else hi)
    if side: d.im=d.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return d


def canopy(k,side):
    """Overhanging branches, sail rigging or station brackets above the gates."""
    d=Sheet(112,72)
    r=Random(443+71*k+side)
    n=r.randint
    ink,shade,mid,hi,tip=PALETTES[k].split()
    if k in [0,1,2,3,4,5,9,10,17,18,19,27]:
        d.poly(ink,0,57,14,35,58,20,74,0,0,0)
        d.poly(shade,0,53,14,34,57,18,41,18,12,27)
        d.line(mid,1,55,9,42,29,32,45,29,51,24)
        for x in range(6,105,6):
            y=n(3,19)+int(16*(1-x/103))
            u=n(8,15)
            for a,b,t in [(0,0,ink),(-1,-3,shade),(2,-7,mid)]:
                d.egg(x+a,y+b,u,n(5,10),t)
            for j in range(4):
                q=x+n(-5,7)
                v=y+n(-3,5)
                d.line(mid,q,v,q+2,v-2,q+5,v-2)
                d.box(q+2,v-2,n(1,3),1,hi if j%3 else tip)
        for i in range(8):
            x=n(9,76)
            y=n(18,30)
            d.line(ink,x,y,x+3,y+5,x+9,y+9)
            d.egg(x+6,y+7,2,3,shade)
            d.line(hi,x+8,y+6,x+8,y+8)
    else:
        for j in range(2):
            y=44 if j==0 else 20
            prev=(0,y)
            for x in range(4,109,4):
                v=y-round((x/99)**1.9*40)
                d.line(ink,*prev,x,v)
                d.line(shade,prev[0],prev[1]+1,x,v+1)
                if x%8==0: d.box(x,v,2,1,mid)
                prev=(x,v)
        if 16<=k<=23 or k in [6,7,28,29,30]:
            d.poly(ink,0,62,17,36,77,24,85,0,0,0)
            d.line(mid,2,55,15,34,66,25)
            d.line(hi,3,55,16,34,35,30)
            for x in range(7,68,7): d.dot(x,33-x//5,hi)
        else:
            d.poly(ink,0,39,14,36,43,0,0,0)
            d.poly(shade,0,36,10,34,28,0,0,0)
            for x in range(21,79,15):
                y=44-round((x/99)**1.9*40)
                d.poly(ink,x,y,x+12,y-3,x+4,y+10)
                d.poly(hi if x%2 else mid,x+2,y+1,x+9,y-1,x+5,y+7)
        if k in (7,12,13,15,20,21,22,23,26,28,29,30,31) or 16<=k<=19:
            x=35 if side else 34
            y=45+n(0,3)
            d.box(x-1,y-18,3,18,ink)
            d.box(x,y-16,1,16,mid)
            d.box(x-5,y-2,11,14,ink)
            d.box(x-4,y,9,9,'ee6c39')
            d.box(x-3,y+2,7,6,'ffd266')
            d.box(x-2,y+3,4,4,'fff6af')
            d.box(x,y,1,9,shade)
            d.box(x-6,y-2,13,2,ink)
            d.box(x-3,y+10,7,1,hi)
            d.box(x-1,y+12,3,2,ink)
            halo=Sheet(30,30)
            halo.halo(15,15,14,'ffad48',135)
            d.paste(halo,x-15,y-10)
    if side: d.im=d.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return d


def atlas():
    out=Sheet(1024,1200)
    for k in range(32):
        for side in range(2): out.paste(corner(k,side),side*148,k*32)
    # Neutral alpha masks take the tint of the hour at draw time.
    for i in range(128):
        out.box(300,i,480,1,('ffffff%02x'%round(192*(i/127)**1.6)))
    for j in range(2):
        for y in range(48):
            h=y/48
            w=round(60*(1-h)**1.1)
            for x in range(0,w,3):
                out.box(300+x+j*64,132+y,3,1,('ffffff%02x'%round(170*(1-h)*(1-x/w))))
    rng=Random(232)
    for i in range(6):
        x=300+i*116
        y=192
        for j in range(7):
            left=12*j+6
            right=left+4+int(9*sin(i+j))
            out.poly('ffffff16',x+left,y,x+left+6,y,x+right+12,y+96,x+right,y+96)
        for j in range(26):
            out.box(x+rng.randint(9,92),y+rng.randint(39,94),rng.randint(1,3),1,'ffffff55')
    for n in range(8):
        film=Sheet(110,44)
        for i in range(16):
            film.egg(47,23,45-i*2,17-i,'ffffff%02x'%(i*5))
        for i in range(9):
            x=25+i*5
            film.poly('ffffff68',x,20,x+3,20,x+3+(i-4)*2,35,x+(i-4)*2,35)
        for j in range(11):
            x=rng.randint(23,65)
            film.box(x,22+rng.randrange(11),rng.randint(2,6),1,'ffffff97')
        out.paste(film,300+110*(n%4),310+n//4*44)
    for k in range(32):
        for side in range(2): out.paste(canopy(k,side),300+(k%3)*224+side*112,400+(k//3)*72)
    return out


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    sheet=atlas()
    if parser.parse_args().check:
        with Image.open(OUT/'borders.png') as saved:
            assert saved.tobytes()==sheet.im.tobytes()
        assert len({corner(k,s).im.tobytes() for k in range(32) for s in range(2)})==64
        print("64 unique edges and light masks match")
    else: sheet.save("borders")
