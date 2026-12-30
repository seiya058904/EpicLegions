"""Native siege sprites. One row per destination plus two rows of shared masonry."""
from argparse import ArgumentParser
from math import tau, cos, sin
from PIL import Image
import landscape as art
from landscape import Sheet
from keeps import (INK, BRASS, WOOD, ICE, RUBY, JADE, IRON, SNOW, CREAM, SUN,
                   ROSE, NIGHT, FLAME, prism, peak, star, gem, CLEAR)
from island_roofs import AQUA, CHALK, LEAF, MOON, SAND, blossom, anchor

N=32
STEPS=16


def rim(d,x,y,r,*colors):
    for j,c in enumerate(colors):
        d.egg(x,y,r-j,r-j,c)


def rail_relic(d,i,team):
    from stations import PEACH,INDIGO
    from railway import lotus,envelope,butterfly
    if not team:
        d.box(14,6,3,19,INK)
        d.box(15,8,1,14,CREAM)
        d.poly(INK,15,8,25,6,23,10,25,13,15,12)
        d.poly(ICE[3],16,9,23,8,21,10,23,12,16,11)
        rim(d,15,6,2,INK,SUN,CREAM)
    key=i+8*team
    if key==0:
        peak(d,15,22,10,9,ICE)
        d.box(11,22,9,4,INK)
        d.box(13,22,5,2,CREAM)
    elif key==1:
        d.egg(16,19,7,7,INK)
        d.egg(16,18,6,6,BRASS[3])
        prism(d,8,20,17,5,BRASS)
    elif key==2: butterfly(d,16,19,9,(INK,AQUA[3],SUN,CREAM))
    elif key==3:
        prism(d,7,14,18,5,RUBY)
        for x in (9,19): prism(d,x,18,4,8,WOOD)
        d.box(10,20,12,2,SUN)
    elif key==4:
        d.egg(16,18,11,6,INK)
        d.egg(16,18,10,5,SNOW[5])
        for x in (10,15,20): d.box(x,14,2,9,AQUA[3])
        d.box(12,23,8,3,WOOD[2])
    elif key==5:
        d.line(INK,9,24,21,11)
        d.line(WOOD[4],10,24,21,12)
        d.poly(INK,13,12,24,14,22,21,10,17)
        d.poly(SUN,14,13,23,15,21,19,12,16)
    elif key==6:
        d.egg(16,20,11,6,INK)
        d.egg(16,20,10,5,SUN)
        for x in (10,16,22): rim(d,x,20,2,INK,AQUA[3])
    elif key==7:
        rim(d,15,19,8,INK,SUN,MOON[2])
        d.poly(INK,14,16,23,11,26,16,16,21)
        d.line(SUN,15,18,24,13)
        d.line(BRASS[2],15,19,24,14)
    elif key==8:
        prism(d,5,13,20,9,LEAF)
        prism(d,15,8,9,10,LEAF)
        d.box(17,10,5,4,CREAM)
        d.box(9,8,3,7,INK)
        for x in (10,20): rim(d,x,22,3,INK,BRASS[2],SUN)
    elif key==9: lotus(d,16,22,9)
    elif key==10: butterfly(d,16,16,11,(INK,PEACH[3],SUN,CREAM))
    elif key==11:
        rim(d,16,16,10,INK,WOOD[2],CHALK[4])
        for x in (11,20):
            rim(d,x,15,4,WOOD[1])
            d.line(CREAM,x-2,15,x,14,x+2,15)
        d.dot(16,17,INK)
        prism(d,11,20,11,6,JADE)
    elif key==12: envelope(d,16,16,9,INK)
    elif key==13:
        d.poly(INK,6,7,12,11,20,11,26,7,26,19,19,24,11,24,6,19)
        for x in (10,20): d.box(x,14,3,4,SUN)
        d.box(15,19,3,1,ROSE)
    elif key==14:
        for k in [-7,0,7]:
            rim(d,16+k,16,5,INK,PEACH[3],PEACH[4])
        rim(d,16,14,7,INK,PEACH[5],SNOW[4])
        d.box(12,11,4,3,CREAM)
        d.poly(PEACH[3],6,17,16,21,27,17,21,25,12,25)
    else:
        star(d,16,16,12,BRASS[2])
        star(d,16,16,9,SUN)
        rim(d,16,16,5,INK,INDIGO[2],CREAM)


def relic(stage,team):
    d=Sheet(N,N)
    if stage>=24:
        import cloud_keeps
        cloud_keeps.relic(d,stage-24,team)
        return d
    if stage>=16:
        rail_relic(d,stage-16,team)
        return d
    if not team:
        # Blue turret finial and the snapped length of pennant still on its staff.
        p=[ICE,BRASS,JADE,IRON,SNOW,MOON,ICE,BRASS,ICE,JADE,LEAF,SAND,AQUA,WOOD,MOON,BRASS][stage]
        d.poly(INK,15,9,27,7,25,10,27,13,15,13)
        d.poly(ICE[3],16,10,25,8,23,10,25,12,16,12)
        d.box(14,6,3,15,INK)
        d.box(15,7,1,10,SUN)
        rim(d,15,6,2,INK,SUN,CREAM)
        if stage==1:
            for s in [-1,1]:
                d.line(INK,8,18+s*7,22,18-s*7)
                d.line(WOOD[4],8,18+s*7+1,22,18-s*7+1)
                d.line(INK,8,18+s*7+2,22,18-s*7+2)
            rim(d,15,18,3,INK,SUN,BRASS[3],INK)
        elif stage==2:
            d.poly(INK,4,13,7,18,15,14,23,18,26,13,27,20,20,24,10,24,3,20)
            d.poly(ICE[3],5,17,7,20,15,15,22,20,25,17,24,20,19,22,10,22,6,20)
            d.line(SUN,4,13,6,18,11,17,15,13,19,17,23,18,26,13)
        elif stage==3:
            peak(d,15,17,9,5,JADE)
            for x in (7,20): prism(d,x,18,4,9,IRON)
            d.egg(15,20,3,4,SUN)
            d.box(11,23,9,2,BRASS[2])
            d.dot(15,25,CREAM)
        elif stage==4:
            prism(d,9,16,14,10,WOOD)
            peak(d,15,21,10,8,SNOW)
            d.line('ffffff',6,20,15,13,24,20)
            d.box(13,20,5,5,SUN)
            d.box(15,20,1,5,WOOD[2])
        elif stage==5:
            rim(d,15,18,9,INK,BRASS[2],SUN,MOON[1])
            star(d,15,18,4,CREAM)
            d.line(SUN,5,14,19,21,25,20)
        elif stage==6:
            prism(d,7,12,7,11,WOOD)
            prism(d,6,11,9,5,WOOD)
            prism(d,8,18,17,9,IRON)
            rim(d,16,24,5,INK,FLAME,SUN)
            d.box(8,25,17,3,IRON[1])
        elif stage==7:
            peak(d,15,18,9,6,p)
            prism(d,8,19,15,8,IRON)
            for x in [11,17]: d.box(x,20,3,6,ICE[4])
            star(d,15,16,2,CREAM)
        elif stage==8:
            d.poly(INK,15,8,6,13,4,24,15,21)
            d.poly(CHALK[5],14,10,7,14,5,22,14,20)
            d.line(ICE[3],14,12,11,15,9,21)
            prism(d,6,23,19,4,WOOD)
        elif stage==9:
            d.line(INK,14,10,8,24,17,20,22,16)
            d.line(WOOD[4],15,11,9,25,18,21,23,17)
            blossom(d,9,16)
            blossom(d,20,19)
        elif stage==10:
            d.box(9,16,5,10,WOOD[2])
            d.box(12,17,12,8,WOOD[0])
            d.box(13,18,10,6,WOOD[3])
            d.box(16,19,4,4,SUN)
            for x,y in ((11,13),(8,17),(14,14)):
                rim(d,x,y,5,INK,LEAF[2],LEAF[3])
        elif stage==11:
            d.line(INK,5,13,6,24,13,14,23,20,25,25)
            d.poly(INK,5,12,15,14,25,11,20,21,9,20)
            d.poly(CHALK[5],6,14,16,15,23,13,20,19,10,19)
            d.poly(ICE[3],12,15,16,15,20,14,17,19,14,19)
            prism(d,6,22,7,4,SAND)
        elif stage==12:
            gem(d,10,18,5,7,AQUA)
            gem(d,19,20,4,6,JADE)
        elif stage==13:
            anchor(d,13,18)
            d.line(SUN,10,12,7,16,7,21)
        elif stage==14:
            d.poly(INK,14,13,5,19,8,24,15,21,21,25,24,17)
            d.poly(CHALK[5],14,14,6,19,9,23,15,20,20,23,22,18)
            d.line(AQUA[4],6,19,8,24,10,20,13,23)
            d.box(17,22,2,5,AQUA[4])
        elif stage==15:
            rim(d,14,18,9,INK,WOOD[3],SUN,CHALK[5])
            d.line(INK,14,13,14,18,18,20)
            d.box(14,17,2,2,ROSE)
        else:
            peak(d,15,23,9,10,p)
            prism(d,8,24,15,3,p)
            star(d,15,20,2,CREAM)
        return d
    if stage==0:
        gem(d,16,15,7,10,RUBY)
        prism(d,8,21,17,5,BRASS)
    elif stage==1:
        for s in [-1,1]:
            x=16+s*5
            d.poly(INK,x-s*7,24,x-s*12,21,x+s*1,7,x+s*4,6,x+s*4,10)
            d.line(WOOD[4],x-s*9,21,x+s*2,8)
            d.line(WOOD[2],x-s*8,22,x+s*3,9)
        rim(d,16,15,4,INK,BRASS[3],SUN,BRASS[2],CREAM)
    elif stage==2:
        prism(d,10,11,13,14,RUBY)
        d.box(12,15,9,7,CREAM)
        d.box(16,15,1,7,WOOD[2])
        peak(d,16,14,10,7,IRON)
        gem(d,16,7,2,3,BRASS)
    elif stage==3:
        rim(d,16,8,3,INK,SUN,INK)
        rim(d,16,22,3,INK,BRASS[3],SUN)
        rim(d,16,15,7,INK,BRASS[2],BRASS[3],BRASS[4])
        d.box(9,15,15,5,INK)
        d.box(10,15,13,5,BRASS[3])
        d.box(12,12,2,6,CREAM)
        prism(d,7,19,19,4,BRASS)
    elif stage==4:
        peak(d,16,22,10,12,WOOD)
        d.poly(INK,5,19,16,6,26,16,26,21,16,15,8,23)
        d.poly(SNOW[5],6,19,16,7,25,16,25,19,16,13,8,22)
        d.line(SNOW[3],7,20,16,12,25,18)
        prism(d,11,18,11,7,WOOD)
    elif stage==5:
        rim(d,16,16,8,INK,SUN,BRASS[2],MOON[1])
        d.g.ellipse((4,13,28,20),outline=art.rgb(SUN))
        star(d,16,13,4,CREAM)
    elif stage==6:
        for s in [-1,1]:
            d.poly(INK,16+s*3,14,16+s*8,12,16+s*9,6,16+s*11,12,16+s*9,19,16+s*3,21)
            d.line(RUBY[4],16+s*4,16,16+s*8,14,16+s*9,9)
        gem(d,16,17,6,8,BRASS)
    elif stage==7:
        rim(d,16,16,10,INK,ROSE,FLAME,SUN,NIGHT[0])
        d.egg(12,14,8,8,CLEAR)
        for x,y in ((10,7),(5,13),(8,21)):
            d.box(x,y,2,2,BRASS[4])
        star(d,14,14,3,CREAM)
    elif stage==8:
        prism(d,9,10,15,14,IRON)
        d.box(11,12,11,10,SUN)
        d.box(11,12,6,10,CREAM)
        for x in [14,18]: d.box(x,12,1,10,INK)
        peak(d,16,10,9,5,RUBY)
        prism(d,7,22,19,4,RUBY)
    elif stage==9:
        peak(d,15,21,10,11,JADE)
        prism(d,6,21,19,4,BRASS)
        blossom(d,21,15)
        blossom(d,11,19)
    elif stage==10:
        rim(d,16,16,10,INK,WOOD[4],WOOD[2],INK)
        d.egg(16,16,6,6,CLEAR)
        for i in range(8):
            a=tau*i/8
            d.line(WOOD[4],16,16,16+round(8*cos(a)),16+round(8*sin(a)))
        rim(d,16,16,3,INK,SUN,WOOD[2])
    elif stage==11:
        rim(d,16,16,10,INK,SAND[2],SUN,SAND[5])
        for x in [8,20]:
            d.poly(INK,x,14,x,5,x+5,10,x+3,14)
            d.line(SUN,x+1,8,x+3,11)
            d.box(x+1,16,4,1,INK)
        d.poly(ROSE,14,17,18,17,16,19)
        d.line(INK,13,20,16,19,18,20)
    elif stage==12:
        prism(d,12,12,8,13,MOON)
        d.egg(16,14,11,7,INK)
        d.egg(16,14,10,6,AQUA[2])
        d.egg(16,12,8,4,AQUA[3])
        for x,y in [(10,13),(15,10),(19,12),(22,14)]: d.egg(x,y,1,1,AQUA[5])
        d.box(9,17,14,2,AQUA[4])
    elif stage==13:
        anchor(d,16,16)
    elif stage==14:
        gem(d,10,19,4,6,ICE)
        gem(d,22,17,4,8,MOON)
        gem(d,16,15,5,11,AQUA)
        star(d,15,12,3,CHALK[5])
    else:
        rim(d,16,16,10,INK,SUN,BRASS[2],INK,MOON[1])
        for s in (-1,1):
            d.box(15,16+s*6,3,1,SUN)
            d.box(16+s*6,15,1,3,SUN)
        d.line(CREAM,12,12,16,16,20,14)
        rim(d,16,16,1,BRASS[3],CREAM)
    return d


def brick(index):
    d=Sheet(N,N)
    p=[IRON,WOOD,ICE,NIGHT,SNOW,BRASS][index]
    if index==1:
        prism(d,7,13,19,6,p)
        d.line(p[1],7,18,12,17,15,17)
        for x in (9,21): d.box(x,14,2,4,INK)
    elif index in (2,5):
        peak(d,16,20,7,9,p)
    else:
        prism(d,9,11,15,9,p)
        d.box(9,15,15,1,INK)
        d.box(16,11,1,4,INK)
        d.box(13,16,1,4,INK)
        d.box(10,16,3,1,p[5])
        d.box(14,16,8,1,p[4])
        d.box(10,19,12,1,FLAME)
    return d


def atlas():
    count=32
    out=Sheet(N*STEPS,N*(2*count+6))
    for row in range(2*count+6):
        item=relic(row%count,row//count) if row<2*count else brick(row-2*count)
        for step in range(STEPS):
            # Work only on our own digital maquettes. Preserve the native texel grid.
            angle=(step*tau)/STEPS
            co,si=cos(angle),sin(angle)
            tile=Sheet(N,N)
            for y in range(N):
                for x in range(N):
                    sx=16+round((x-16)*co+(y-16)*si)
                    sy=16+round((y-16)*co-(x-16)*si)
                    if 0<=sx<N and 0<=sy<N:
                        tile.im.putpixel((x,y),item.im.getpixel((sx,sy)))
            x0,y0,x1,y1=tile.im.getbbox()
            assert x0>0 and x1<N and y0>0 and y1<N,(row,step,x0,y0,x1,y1)
            out.paste(tile,step*N,row*N)
    return out


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    board=atlas()
    if args.check:
        with Image.open(art.OUT/'fragments.png') as im:
            assert im.size==board.im.size and im.tobytes()==board.im.tobytes()
        assert len({relic(i,j).im.tobytes() for j in range(2) for i in range(32)})==64
        print('64 crest rows, six materials, 1120 rotation cells verified.')
    else: board.save('fragments')
    if args.proof:
        proof=Sheet(8*N,10*N)
        proof.box(0,0,8*N,10*N,'5b638e')
        for i in range(64): proof.paste(relic(i%32,i//32),i%8*N,i//8*N)
        for i in range(6): proof.paste(brick(i),i*N,8*N)
        for i in range(8): proof.im.alpha_composite(board.im.crop((i*N,63*N,i*N+N,64*N)),(i*N,9*N))
        proof.im.resize((768,960),Image.Resampling.NEAREST).save(args.proof)
