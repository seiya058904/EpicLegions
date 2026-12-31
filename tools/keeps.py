"""Regional strongholds. Native pixel geometry, same 80 x 184 anchors as landscape.py."""
from argparse import ArgumentParser
from math import sin, cos, tau
from PIL import Image
import landscape as art
from landscape import Sheet, rock, rng, R, mix

# Outlines stay dark even against the eclipse, gold identifies the moving parts.
INK, DEEP, ROSE, FLAME, SUN, CREAM = '201832', '3b2444', 'bb304a', 'ff6739', 'ffbd49', 'fff1ab'
WOOD = '361e30 57283a 863d35 b9653b e89854 ffd283'.split()
IRON = '211933 362644 4f4562 68688a 9badbc dfede6'.split()
SNOW = '312648 534470 7265a2 a9b9ec d9f4ff fffeff'.split()
RUBY = '321932 621e41 952143 d42948 ff6965 ffc093'.split()
JADE = '1d2443 254364 266b82 38a49e 7ad7c2 daffd9'.split()
NIGHT = '19142f 312146 51345e 714679 b47092 f3ac92'.split()
BRASS = '442137 853732 bc612d ec9137 ffd465 fffac3'.split()
ICE = '242343 374675 2863a6 1b92d6 4bc9f3 dfffff'.split()
CLEAR = (0, 0, 0, 0)
STONE = [art.FORT[1].split()[:6], WOOD, ['301934','572032','8b2736','bd3734','ed6742','ffe695'],
         IRON, WOOD, ['211836','342256','60407e','8857a2','c898cd','ffebc6'], NIGHT, NIGHT]


def prism(d, x, y, w, h, p, rim=1):
    d.box(x, y, w, h, p[0])
    d.box(x+rim, y+rim, w-rim*2, h-rim*2, p[2])
    d.box(x+rim, y+rim, w-rim*2-2, h-rim*2-1, p[3])
    d.box(x+rim, y+rim, w-rim*2-3, 1, p[5])
    d.box(x+rim, y+rim+1, 2, h-2*rim-2, p[4])


def arch_light(d, x, y, w, h, hot=FLAME):
    art.arch(d,x,y,w+2,y+h+1,INK)
    art.arch(d,x,y,w,y+h,hot)
    d.box(x-w+1,y-1,w, h+2,SUN)
    d.box(x-w+1,y,w,h//2,CREAM)


def peak(d, x, y, r, h, p):
    d.poly(p[0], x,y-h-2,x+r+1,y,x-r-1,y)
    d.poly(p[2], x,y-h+2,x+r-1,y-1,x-r+1,y-1)
    d.poly(p[3], x,y-h+2,x+2,y-1,x-r+1,y-1)
    d.line(p[4],x,y-h+2,x-r+1,y-1)
    d.line(p[5],x-1,y-h+5,x-r//2,y-h//2+2)
    d.box(x-r,y,2*r+1,2,INK)
    d.box(x-r+2,y,2*r-3,1,p[4])


def gem(d,x,y,r,h,p):
    d.poly(p[0],x,y-h-1,x+r+1,y-2,x+r,y+h,x-r,y+h,x-r-1,y-2)
    d.poly(p[2],x,y-h+1,x+r-1,y-2,x+r-1,y+h-1,x-r+1,y+h-1,x-r+1,y-2)
    d.poly(p[3],x,y-h+1,x,y+h-1,x-r+1,y+h-1,x-r+1,y-2)
    d.poly(p[4],x,y-h+1,x-r+1,y-2,x,y)
    d.line(p[5],x-r+1,y-2,x,y-h+1,x,y+1)
    d.line(p[1],x,y,x+r-1,y-2)


def crest(d,x,y,side,points,p):
    path=[]
    for u,v in points:
        path.extend([x+side*u, y+v])
    d.poly(p,*path)


def jewel_keep(d,p):
    prism(d,12,84,54,43,p)
    for x in [26,39,52]:
        arch_light(d,x,100,2,9)
    for x in [19,59]: gem(d,x,77,5,9,RUBY)
    gem(d,39,65,10,15,RUBY)
    art.horn(d,21,86,-1)
    art.horn(d,56,86,1)
    art.merlons(d,12,79,5,False)
    gem(d,38,86,4,6,BRASS)
    for x in [2,56]:
        prism(d,x+3,108,15,26,p)
        gem(d,x+10,101,5,10,RUBY)
        art.merlons(d,x,108,2,False)


def longhouse(d,p):
    prism(d,11,92,55,49,WOOD,2)
    for x in [14,28,44,57]:
        prism(d,x,92,6,39,WOOD)
    for x in [20,50]:
        prism(d,x,100,9,11,BRASS)
        d.box(x+4,100,1,11,WOOD[0])
        d.box(x,105,9,1,WOOD[0])
    for x,s in [(17,1),(60,-1)]:
        crest(d,x,57,s,[(0,-2),(8,-4),(26,26),(13,26)],INK)
        crest(d,x,57,s,[(3,0),(7,-2),(23,25),(15,23)],WOOD[3])
        d.line(WOOD[5],x+s*5,57,x+s*12,67)
    d.poly(INK,1,96,17,79,18,75,30,67,49,67,67,82,76,96,70,94,67,99,51,96,21,96,5,100)
    for u in range(-35,36):
        x=38+u
        y=69+int(max(0,abs(u)-10)*.97)
        end=94+R(-2,2)
        d.box(x,y,1,end-y,WOOD[2])
        d.box(x,y,1,max(1,end-y-3),BRASS[3 if u>13 else 4])
        if abs(u)%6<2:
            d.box(x,y+2,1,max(1,end-y-6),BRASS[5 if u<7 else 3])
    prism(d,24,65,29,6,WOOD)
    prism(d,8,113,61,7,WOOD)
    # Bull crest under the straw ridge.
    for s in [-1,1]:
        crest(d,38,88,s,[(3,0),(10,-4),(12,-12),(14,-5),(11,2),(4,4)],INK)
        crest(d,38,88,s,[(3,1),(11,-4),(12,-8),(12,-3),(10,1),(4,3)],CREAM)
    d.poly(INK,30,87,46,87,44,97,41,100,41,105,35,105,35,100,32,97)
    d.poly('ffdcaa',32,88,44,88,43,96,40,98,40,103,36,103,36,98,33,96)
    for x in [33,40]: d.box(x,92,3,4,INK)
    for x in [1,9,60,68]:
        prism(d,x,131,9,43,WOOD)
        peak(d,x+4,131,4,11,WOOD)
        d.box(x+4,135,1,27,WOOD[2])
    for x in [0,59]:
        for y in [139,160]: prism(d,x,y,18,5,BRASS)


def eave(d,x,y,w,h,p):
    for s in [-1,1]:
        crest(d,x,y,s,[(0,-h),(w-9,-6),(w-2,-8),(w,-13),(w+2,-12),
                        (w+2,-5),(w-4,1),(w-10,3),(0,3)],INK)
        crest(d,x,y,s,[(0,-h+2),(w-10,-5),(w-2,-6),(w,-9),(w,-5),(w-5,-1),(0,1)],p[2])
        crest(d,x,y,s,[(0,-h+2),(w-10,-5),(w-3,-5),(w-6,-3),(0,-2)],p[3])
        for i in range(4,w-6,6):
            d.line(p[4],x+s*int(i*.66),y-h+4+int((h-6)*i/(w*1.5)),x+s*i,y-4)
        d.line(SUN,x,y,x+s*(w-10),y-1,x+s*(w-3),y-3,x+s*w,y-6,x+s*w,y-10)
        d.box(x+s*w-1,y-12,3,4,SUN)
        d.dot(x+s*w-1,y-11,CREAM)


def shrine(d,p):
    prism(d,19,71,39,32,p,2)
    prism(d,13,96,52,38,p,2)
    for y,w in [(78,13),(103,19)]:
        prism(d,38-w,y,2*w+1,12,BRASS)
        d.box(39-w,y+2,2*w-2,7,'fff4b0')
        d.box(39-w,y+5,2*w-2,1,WOOD[2])
        for x in range(38-w,40+w,6): d.box(x,y,2,12,p[1])
    prism(d,10,116,57,6,p)
    eave(d,38,97,35,13,IRON)
    eave(d,38,74,26,16,IRON)
    gem(d,38,55,3,7,BRASS)
    for x in [6,70]:
        d.box(x-1,94,3,12,INK)
        d.box(x,96,1,10,SUN)
        d.egg(x,110,6,7,INK)
        d.egg(x,110,5,6,RUBY[3])
        d.box(x-3,106,3,9,FLAME)
        d.box(x-2,106,1,8,CREAM)
        for y in [106,112]: d.box(x-4,y,9,1,SUN)
        d.box(x-1,117,2,4,SUN)
    for x in [9,17,57,65]: prism(d,x,120,6,27,p)


def belfry(d,p):
    for x,s in [(18,-1),(58,1)]:
        crest(d,x,117,s,[(0,-19),(8,-27),(20,-28),(14,-19),(18,-15),(13,-11),(16,-6),(0,5)],INK)
        crest(d,x,117,s,[(0,-15),(9,-25),(17,-26),(12,-18),(16,-15),(10,-11),(14,-7),(0,2)],JADE[3])
        for a,b in [(15,-24),(14,-15),(12,-7)]:
            d.line(JADE[5],x,117,x+s*a,117+b)
            d.line(JADE[1],x+s,118,x+s*a,118+b)
        prism(d,x-5,76,11,47,p,2)
        for y in [80,98,112]: prism(d,x-7,y,15,5,p)
    prism(d,9,107,59,17,p,2)
    prism(d,10,70,57,10,p,2)
    peak(d,38,70,24,17,JADE)
    # The bell, mouth and clapper are animated in the open arch.
    d.box(37,41,3,14,INK)
    for x in (31,38,45):
        d.box(x-1,43,3,9,INK)
        d.box(x,44,1,6,SUN)
        d.box(x-2,42,5,2,INK)
    d.box(31,50,15,3,INK)
    d.box(32,50,13,1,SUN)
    for x in [6,61]:
        prism(d,x,124,11,45,p)
        prism(d,x-2,120,15,8,p)
        for i in range(x-2,x+6): d.box(i,126,1,R(2,9),'639775')
    for i in range(-3,4):
        d.line('ffe7b2',38,117,38+i*3,106+abs(i)*2)
        d.line('e7957c',39,117,39+i*3,106+abs(i)*2)


def snowcap(d, x, y, w):
    d.box(x,y,w,3,SNOW[2])
    d.box(x,y-1,w,3,SNOW[4])
    d.box(x+2,y-2,w-5,3,SNOW[5])
    for j in range(x+2,x+w-2,5):
        h=R(2,7)
        d.box(j,y,2,h,SNOW[3])
        d.box(j,y,1,h-1,SNOW[5])


def lodge(d,p):
    prism(d,6,95,66,57,WOOD,2)
    for y in range(101,150,7):
        d.box(8,y,61,1,p[1])
        d.box(8,y+1,61,1,p[4])
    peak(d,38,100,31,33,WOOD)
    prism(d,29,90,19,21,BRASS)
    for y in (96,102): d.box(30,y,17,2,WOOD[1])
    for x in (34,41): d.box(x,91,2,19,WOOD[1])
    for s in [-1,1]:
        crest(d,38,64,s,[(0,-6),(11,-15),(20,-14),(23,-7),(13,-6),(-30,48),(-37,42)],INK)
        crest(d,38,64,s,[(0,-3),(11,-13),(18,-13),(20,-9),(12,-8),(-30,45),(-34,42)],WOOD[3])
        d.line(WOOD[5],38+s*18,52,38+s*12,52,38-s*33,105)
        d.box(37+s*14,53,2,2,INK)
        for n in range(2,35):
            v=64+round(n*1.19)
            x=38+s*n
            d.box(x,v-3,1,4+R(1,4),SNOW[3])
            d.box(x,v-4,1,5,SNOW[5])
        x=38+s*26
        prism(d,x-7,117,14,40,p)
        for r,col in [(10,INK),(9,'f4d795'),(8,RUBY[2]),(6,RUBY[3])]: d.egg(x,133,r,r,col)
        d.box(x-1,125,3,16,CREAM)
        d.box(x-8,132,17,3,CREAM)
        d.egg(x,133,4,4,INK)
        d.egg(x,133,3,3,BRASS[3])
        snowcap(d,x-10,116,20)
    prism(d,5,110,67,5,WOOD)


def star(d,x,y,r,col):
    d.box(x-r,y,2*r+1,1,col)
    d.box(x,y-r-1,1,2*r+3,col)
    for t in range(1,r):
        k=(r-t)//2
        d.box(x-k,y-t,2*k+1,t*2+1,col)


def orrery(d,p):
    prism(d,13,91,51,37,p)
    for x in [15,25,48,58]: prism(d,x,97,5,24,p)
    for r,col in [(26,INK),(24,'41235e'),(22,'68348c'),(19,'8c55bb')]:
        d.egg(38,90,r,r,col)
    for i in range(25):
        x,y=R(19,54),R(69,89)
        if (x-38)**2+(y-90)**2<395:
            d.dot(x,y,CREAM)
    for x,y in [(30,76),(44,84),(21,83)]: star(d,x,y,2,CREAM)
    for x in (12,64):
        d.egg(x,114,8,8,INK)
        d.egg(x,114,7,7,SUN)
        d.egg(x+2,111,6,6,INK)
        prism(d,x-9,118,19,29,p)
        prism(d,x-10,116,21,6,BRASS)
        star(d,x,131,4,SUN)
    prism(d,7,91,63,7,BRASS)
    # An inclined track and a separate moving satellite, drawn at runtime.
    for yoff,col in [(1,INK),(-1,INK),(0,SUN)]:
        path=[]
        for i in range(65):
            a=i*tau/64
            path.extend([38+round(34*cos(a)),75+round(8*sin(a)-11*cos(a))+yoff])
        d.line(col,*path)
    for radius,col in [(12,INK),(10,BRASS[3]),(9,CREAM),(7,'ffe277')]:
        d.egg(48,61,radius,radius,col)
    for x,y,r in [(51,64,2),(46,59,1),(52,60,1)]: d.egg(x,y,r,r,'f8ba53')
    d.egg(38,107,10,10,INK)
    star(d,38,107,7,SUN)
    star(d,38,107,3,CREAM)
    prism(d,15,116,47,5,p)


def furnace(d,p):
    prism(d,7,80,63,49,p,2)
    prism(d,12,91,53,27,RUBY,2)
    for x in range(14,65):
        h=R(4,13)
        d.box(x,115-h,1,h,FLAME)
        d.box(x,115-h//2,1,h,SUN)
    for s in [-1,1]:
        crest(d,38,73,s,[(0,-13),(16,-11),(23,-2),(26,-9),(19,-24),(29,-18),(37,-6),(37,7),
                           (28,13),(33,22),(17,18),(8,20),(0,27)],INK)
        crest(d,38,73,s,[(0,-10),(16,-9),(24,0),(28,-8),(23,-19),(29,-15),(35,-4),
                           (35,5),(25,10),(29,19),(15,14),(8,17),(0,24)],p[2])
        crest(d,38,73,s,[(20,3),(30,1),(29,-10),(25,-17),(31,-11),(34,-2),(34,5),(24,8)],p[4])
        crest(d,38,73,s,[(0,-9),(14,-6),(23,1),(7,3),(0,11)],p[3])
        crest(d,38,73,s,[(7,2),(22,-2),(25,9),(17,11),(8,9)],INK)
        crest(d,38,73,s,[(10,4),(20,1),(22,7),(16,8)],FLAME)
        crest(d,38,73,s,[(12,5),(19,3),(20,6),(16,7)],CREAM)
        crest(d,38,73,s,[(0,-4),(6,5),(8,15),(0,23)],p[4])
        crest(d,38,73,s,[(2,15),(3,10),(6,12)],INK)
        for i in (10,21):
            x=38+s*i
            d.poly(INK,x-5,91,x+5,91,x,102)
            d.poly(SUN,x-3,91,x+3,91,x,99)
            d.line(CREAM,x-2,91,x,97)
        x=38+s*28
        prism(d,x-8,113,16,48,p,2)
        for y in (118,137,158):
            prism(d,x-10,y-4,21,6,p)
        for off,co in [(3,ROSE),(1,FLAME),(0,SUN)]:
            path=[x-6*s,114,x,120,x,137,x+4*s,141,x+4*s,160,x,164,x,175]
            d.g.line(path,fill=art.rgb(co),width=2*off+1)
    art.merlons(d,18,114,4,False)


def spire(d,x,y,r,h,p):
    prism(d,x-r,y,r*2+1,36,p,1)
    peak(d,x,y,r+1,h,p)
    d.box(x-2,y+4,5,18,INK)
    d.box(x-1,y+5,3,16,ROSE)
    d.box(x,y+6,1,11,'ff8a4d')


def cathedral(d,p):
    # Empty center leaves the red corona silhouetted against the actual sky.
    for r,col in [(17,INK),(16,ROSE),(14,FLAME),(13,CREAM),(12,'2b142d')]:
        d.egg(38,55,r,r,col)
    for x,s in [(38,-1),(38,1)]:
        crest(d,x,55,s,[(13,-2),(23,0),(13,1)],SUN)
    d.box(38,32,1,13,SUN)
    prism(d,21,82,35,44,p)
    peak(d,38,92,19,33,p)
    for s in [-1,1]:
        spire(d,38+s*20,97,5,27,p)
        spire(d,38+s*30,117,5,22,p)
        spire(d,38+s*34,141,3,13,p)
    for r,col in [(15,INK),(13,p[4]),(12,INK),(10,RUBY[2])]:
        d.egg(38,99,r,r,col)
    for i in range(8):
        a=tau*i/8
        x,y=38+round(8*cos(a)),99+round(8*sin(a))
        d.egg(x,y,3,3,INK)
        d.egg(x,y,2,2,FLAME)
        d.box(x,y-1,1,2,CREAM)
    star(d,38,99,5,CREAM)
    prism(d,20,114,37,5,p)


ROOFS = [jewel_keep, longhouse, shrine, belfry, lodge, orrery, furnace, cathedral]


def ally(d,stage):
    p=art.c
    if stage in [0,1]:
        art.dome(d,False,0)
        for x in (9,67):
            prism(d,x-6,102,13,20,p)
            peak(d,x,100,8,15,ICE)
        if stage==1:
            for x in (9,67):
                prism(d,x-6,123,12,23,WOOD)
                d.line(BRASS[4],x-5,125,x+4,140,x+4,124,x-5,141)
                peak(d,x,98,9,14,BRASS)
    elif stage==2:
        prism(d,14,99,50,23,p)
        prism(d,21,85,36,20,p)
        for x in (28,38,48): arch_light(d,x,91,2,6)
        eave(d,38,104,34,12,ICE)
        eave(d,38,84,23,13,ICE)
    elif stage==3:
        prism(d,7,94,63,30,p)
        prism(d,17,87,43,15,p)
        for x in (25,38,51): arch_light(d,x,92,2,7)
        peak(d,38,88,25,18,JADE)
        for x in [8,68]: peak(d,x,104,8,19,ICE)
    elif stage==4:
        prism(d,10,100,57,23,p)
        peak(d,38,105,34,35,ICE)
        for i in range(-31,32):
            y=71+abs(i)
            d.box(i+38,y-2,1,R(3,7),SNOW[3])
            d.box(i+38,y-3,1,4,SNOW[5])
        arch_light(d,38,94,4,7)
        d.box(37,90,2,12,INK)
    elif stage==5:
        art.dome(d,False,0)
        for x,y in [(37,82),(52,94),(24,96)]: star(d,x,y,3,CREAM)
        for x in (12,64):
            prism(d,x-6,102,13,24,p)
            gem(d,x,95,5,11,JADE)
    elif stage==6:
        prism(d,6,101,65,31,IRON)
        for x in [16,38,60]:
            prism(d,x-10,88,21,30,p)
            peak(d,x,88,12,18 if x==38 else 12,ICE)
            arch_light(d,x,96,2,6)
    elif stage==7:
        prism(d,16,94,45,28,p)
        peak(d,38,99,25,28,ICE)
        for x in (10,66): spire(d,x,93,7,28,ICE)
        star(d,38,89,5,CREAM)
    art.merlons(d,1,109,7,False)
    prism(d,7,118,63,5,p)
    if stage==4: snowcap(d,3,108,72)
    d.box(37,60,3,15,INK)
    d.box(38,60,1,14,SUN)
    d.egg(38,60,3,3,INK)
    d.egg(38,60,1,1,SUN)
    prism(d,34,70,9,5,BRASS)


def regional(stage, side, damage):
    rng.seed(8200+stage+side*93)
    p=art.FORT[side].split()
    if stage>=8:
        if stage>=24: import cloud_keeps as route
        elif stage>=16: import stations as route
        else: import island_roofs as route
        if side: p[:6]=route.STONE[stage%8]
    elif side:
        p[:6]=STONE[stage]
    art.c=p
    if damage==3:
        d=art.rubble(side)
        if side and stage>0:
            rock(d,15,167,14,p[:4],2)
            if stage==4: snowcap(d,5,166,20)
            elif stage==7: peak(d,14,162,9,21,NIGHT)
            elif stage==6: gem(d,16,151,6,12,BRASS)
            elif stage==5: star(d,14,157,6,CREAM)
            elif stage in [1,2]: prism(d,12,142,6,27,WOOD)
        # Fallen lengths of the faction standard, half buried.
        cloth=['163066','2259ac','32c6e4'] if not side else ['601936','bf243a','ff7254']
        d.line(INK,12,170,36,157,38,158,13,172)
        d.line(BRASS[3],13,170,36,158)
        d.poly(INK,30,162,41,158,53,166,46,164,42,169,34,166,29,167)
        d.poly(cloth[1],32,162,41,159,47,164,44,163,41,167,35,165,31,166)
        d.line(cloth[2],32,162,40,159,45,162)
        d.line(cloth[0],34,164,40,162,44,165)
        d.egg(36,158,2,2,INK)
        d.dot(36,157,CREAM)
        return d
    d=Sheet(80,184)
    art.wall(d,side)
    if side:
        d.box(0,0,80,125,CLEAR)
        d.box(12,117,54,14,p[3])
        if stage>=8: route.ROOFS[stage%8](d,p)
        else: ROOFS[stage](d,p)
    elif stage>=8:
        route.deck(d,stage%8)
    else:
        ally(d,stage)
    # A staggered stone bond with a lit arris and a cool recess. Keep away
    # from the outer contours, where a tower can be several pixels narrower.
    for y in range(132,176,7):
        for x in range(8+(y//7%2)*6,72,12):
            if 24<=x<64: continue
            shadow=mix(p[3],p[0],.26)
            d.box(x,y,6,1,shadow)
            d.box(x,y,1,5,shadow)
            d.box(x+1,y+1,4,1,mix(p[3],p[5],.40))
    art.gate(d,side)
    # Open portcullis, lantern niches and four receding steps. The aperture
    # is kept dark at centre for the silhouette of emerging soldiers.
    for x in [37,55]:
        d.box(x,155,3,22,WOOD[0])
        d.box(x+1,158,1,17,WOOD[2])
        d.box(x+1,164,1,8,FLAME)
        d.box(x+1,166,1,4,CREAM)
        d.box(x,171,3,2,WOOD[3])
    for i in range(4):
        d.box(40-i,173+2*i,15+2*i,2,WOOD[0])
        d.box(40-i,173+2*i,15+2*i,1,BRASS[5-i])
    for x in [32,61]:
        d.box(x,159,2,8,p[2])
        d.box(x,160,1,6,p[5])
        d.dot(x+1,158,CREAM)
    for x in range(39,57,4):
        d.dot(x,153,SUN)
        d.dot(x,157,BRASS[4])
    art.standard(d,38,120 if side else 118,side,damage==2)
    if side:
        # Gold tines read at native size even against warm roofs.
        d.box(33,124,11,12,p[12])
        d.line(CREAM,34,124,34,128,36,130,40,130,42,128,42,124)
        d.box(37,124,3,7,SUN)
        d.box(38,123,1,13,CREAM)
        d.box(37,133,3,1,SUN)
    for x in [6,13,20]:
        if stage in [0,1,2] and (not side or stage!=0):
            foliage=[['283e4e','559159','bdd64d'],['724338','d8883f','ffdd6f'],['702642','c13c39','ff8635']][stage]
            art.shrub(d,x,176,R(4,7),foliage)
        else:
            rock(d,x,178,R(4,7),p[1:5],1)
    if stage==4:
        snowcap(d,3,170,20)
        snowcap(d,61,171,14)
    if stage>=8: route.verge(d,stage%8,side)
    if damage:
        art.fault(d,69,127,63,133,65,140,60,142,61,145,56,149)
        art.fault(d,65,140,70,142)
        art.fault(d,15,120,23,126,20,131,23,136)
        for x in [58,65,71,75]: rock(d,x,179,R(3,6),p[1:5],1)
        # The first breach bites into the forward parapet.
        d.poly(INK,70,114,65,116,67,119,61,116,59,122,65,126,71,126)
        d.line(p[2],69,115,66,123,62,122)
        d.line(p[4],62,123,66,125,69,125)
    if damage==2:
        # Splintered beams under a broken right slope and a darkened core.
        d.poly(CLEAR,42,24,80,24,80,118,59,119,45,111,49,101,41,95,47,85,42,79,46,73)
        # Trace only exposed pixels. A path down a narrow roof would draw in midair.
        for y in range(25,118):
            for x in range(40,56):
                if d.im.getpixel((x,y))[3] and not d.im.getpixel((x+1,y))[3]:
                    d.dot(x,y,INK)
        d.poly(INK,41,100,49,91,55,96,52,102,56,108,65,100,69,104,63,111,64,121,54,117,45,113)
        d.poly(WOOD[2],43,100,49,94,52,96,48,101,54,114,48,111)
        d.line(WOOD[4],49,95,44,101,49,111)
        d.line(WOOD[3],65,103,57,111,60,116)
        art.fault(d,5,141,11,145,9,147,14,153,16,162,24,169)
        art.fault(d,14,153,10,157)
        for x in (4,11,24,30): rock(d,x,178,R(4,7),p[:4])
    if side and stage==24 and damage: route.airwreck(d,damage)
    return d


def atlas():
    out=Sheet(1920,2208)
    for stage in range(32):
        for side in range(2):
            for damage in range(4):
                d=regional(stage,side,damage)
                if side: d.im=d.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                out.paste(d,(stage//12)*640+side*320+damage*80,(stage%12)*184)
    return out


def verify(out):
    with Image.open(art.OUT/'keeps.png') as saved:
        assert saved.size==out.im.size and saved.tobytes()==out.im.tobytes()
    for side in range(2):
        silhouettes=set()
        for stage in range(32):
            a=[regional(stage,side,i).im for i in range(4)]
            assert len({im.tobytes() for im in a})==4
            assert all(im.getpixel((47,160))==a[0].getpixel((47,160)) for im in a[1:3])
            assert a[3].getbbox()[1]>100
            silhouettes.add(a[0].crop((0,0,80,120)).getchannel('A').tobytes())
        assert len(silhouettes)==32, 'Repeated roof outline'
    print('64 silhouettes, 256 stronghold frames, gate alignment and atlas match.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    board=atlas()
    if args.check: verify(board)
    else: board.save('keeps')
