"""The second company and its acorn companion. Original native pixel poses."""
from argparse import ArgumentParser
from math import sin, cos, tau, radians
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw
from livery import costume
from units import Pixels, ART, FRAMES, MITT, BOOT, IRON, eyes, STEEL, HORN, WING

# The owl and the winter magic keep a cold hue on both teams.
COLD={'1':'243575','2':'377add','3':'4fcffa','4':'c7ffff','5':'fcfffe',
      '6':'436536','7':'80ae39','8':'cbe960','9':'f6ffa5','0':'193d3b'}
EXTRA=[{k:ImageColor.getrgb('#'+v) for k,v in COLD.items()},
       {k:ImageColor.getrgb('#'+v) for k,v in (COLD|{'6':'942b3d','7':'de4c36','8':'ff9749'}).items()}]


class Pose(Pixels):
    def __init__(self,side,kind):
        super().__init__(side,kind,size=(64,52,48))
        self.colors=self.colors|EXTRA[side]

    def arc(self,x,y,angle,r):
        return x+round(cos(radians(angle))*r),y+round(sin(radians(angle))*r)

    def path(self,x,y,points,col,width=0,flip=1):
        for (x1,y1),(x2,y2) in zip(points,points[1:]):
            self.line(x+x1*flip,y+y1,x+x2*flip,y+y2,col,width)


def stance(state,i):
    mood='open'
    if state in ('walk','charge'):
        return 1,(0,-1,-2,-1,0,-1,-2,-1)[i],mood
    if state=='attack':
        return (-1,-2,-3,-3,-2,3,4,3,2,1,0,0)[i], (0,1,1,0,-1,-2,-1,0,1,1,0,0)[i], 'strike' if 3<=i<=7 else mood
    if state=='hit': return -3+i,-2+i,'pain'
    if state=='block': return -1,1-i%2,'strike'
    if state=='death': return -i-1,(-2,0,1,2,3)[i],'pain' if i<2 else 'sleep'
    if state=='victory': return i//2,(0,-5,-2)[i],'happy'
    return 0,(0,-1,-1,0,0,0)[i],'sleep' if i==5 else mood


def boot(a,x,y,state,i):
    if state in ('walk','charge'):
        for z in [0,4]:
            n=(i+z)%8
            u=(4,3,2,0,-2,-4,-2,1)[n]
            v=(0,0,0,0,0,-2,-3,-2)[n]
            a.line(x,y-4,u,v-2,'B',1)
            a.stamp(u-2,v-3,BOOT,dict(P='M'))
    else:
        z=min(y,0) if state in ('victory','hit','death') else 0
        spread=2 if state=='attack' and 3<=i<9 else 0
        for u in (-3+min(x,0)-spread,2+max(x,0)+spread):
            a.line(u,z-2,x,y-4,'#',1)
            a.stamp(u-1,z-3,BOOT,dict(P='M'))


def pennon(a,x,y,wave,length,col='b'):
    for k in range(2):
        for i in range(length):
            v=y+round(sin(i*.48+wave)*1.25)+int(i*.35)-int(i>length-4)
            if k==0: a.line(x-i,v,x-i,v+3,'#',1)
            else:
                a.line(x-i,v,x-i,v+3,col)
                a.p(x-i,v,'c')
                a.p(x-i,v+3,'d')


def halberd(a,x,y,theta):
    dx,dy=a.arc(x,y,theta,17)
    bx,by=a.arc(x,y,theta,-12)
    a.line(bx,by,dx,dy,'#',1)
    a.line(bx,by,dx,dy,'p')
    for k in (-11,10,12):
        u,v=a.arc(x,y,theta,k)
        a.p(u,v,'g')
    a.stamp(bx-1,by-1,'.#. #g# .#.')
    # Broad blade travels around the same pole, including the hook at the heel.
    def pt(length,width):
        u,v=a.arc(x,y,theta,length)
        return a.arc(u,v,theta+90,width)
    a.line(*pt(13,-1),*pt(20,0),'#',1)
    a.line(*pt(13,1),*pt(18,0),'#',1)
    a.line(*pt(13,0),*pt(20,0),'W')
    a.line(*pt(13,1),*pt(17,0),'M')
    a.line(*pt(11,2),*pt(9,6),'#',2)
    a.line(*pt(14,2),*pt(11,5),'#',1)
    a.line(*pt(11,2),*pt(9,6),'M',1)
    a.line(*pt(14,2),*pt(11,5),'L')
    a.line(*pt(13,4),*pt(9,6),'W')
    a.line(*pt(11,0),*pt(11,3),'g')
    a.p(*pt(11,-1),'y')


def pike(a,state,i):
    x,y,m=stance(state,i)
    t=(0,1,2,1,0,-1,-1,0)[i%8]
    drive=state=='attack' and 5<=i<=8
    boot(a,x,y,state,i)
    pennon(a,x-3,y-10,i*.63,15 if drive else 10+t)
    a.stamp(x-5,y-8,".########. #MLLLWLM# #SMLMLLM# #ShgggSh# #MSbbcSM# #LSbbcSL# .##ggg##. ...###...")
    lean=x+(2 if drive else 0)
    h=y-6
    # Teal horsehair crest, with a two frame lag behind the head.
    a.stamp(lean-11,h-17,"....#######. ..##aUUUUT#. .#aUUUTTTTH# #UUTTHHHHHT# #UTH##..#HH# #TH#....#gh# .##......##.")
    a.stamp(lean-12+t,h-14,"..## .#U# #UT# #TH# .##.")
    a.stamp(lean-4,h-13,".###. #ygg# #hhg#")
    a.stamp(lean-7,h-11,IRON if a.enemy else STEEL)
    a.stamp(lean-7,h-6,".##. #yg# #gh# .##.")
    a.stamp(lean-4,h,".########## #cbbbbbbbd# .#########.")
    eyes(a,lean+1,h-3,m,4)
    if a.enemy: a.stamp(lean-9,h-10,HORN)
    theta=-28+t*2
    grip=3
    if state=='attack':
        theta=(-34,-29,-22,-13,-6,0,2,1,0,-8,-18,-24)[i]
        grip=(-1,-1,-2,-3,0,7,6,5,2,1,1,2)[i]
    if state=='victory': theta=-75+i*3
    if state=='block': theta=-3
    if state=='death': theta=1
    q=-5 if drive else -6
    v=min(-11 if state=='victory' else -6,y+q)
    halberd(a,x+grip,v,theta)
    for k in [-7,1]:
        u,w=a.arc(x+grip,v,theta,k)
        a.stamp(u-2,w-1,'.##. #LL# #SM# .##.')


OWL="""
#............#
#W#..####..#W#
#WW##WWWW##WW#
.#WLWWWLWWWL#.
.#LWWMLLLMWW#.
#bLW##WWW##WL#
#bW#NN#W#NN#W#
#dW#NNNNNNN#W#
.#L#NNNgNNN#L#
.#bW#NNhNN#W#.
..#bW#####W#..
...##LWWW##...
.....####.....
"""
ICE="""
...#...
..#4#..
.#453#.
#45332#
#44322#
.#432#.
.#432#.
..#3#..
...#...
"""


def owl(a,state,i):
    x,y,m=stance(state,i)
    wave=(0,1,1,0,-1,-1)[i%6]
    if state=='attack': y=(1,1,0,-2,-4,-3,-2,-1,1,0,0,0)[i]
    boot(a,x,y,state,i)
    pennon(a,x-1,y-10,i*.68,11+wave)
    a.stamp(x-11+wave,y-8,"...####### ..#WWWWLbb #WWLLLbbbd .##LLbdddd ..##WWLLdd .#WWLL###. ..####....")
    a.stamp(x-5,y-8,".########. #gbbgaabg# #bbgWigbd# #bgWWWWgd# .#WWLLWL#. ..######..")
    hx=x+1
    a.stamp(hx-7,y-17,OWL)
    eyes(a,hx-2,y-10,m,4)
    if a.enemy: a.stamp(hx-11,y-16,HORN)
    a.stamp(x-1,y-6,".##. #gU# #yg# .##.")
    angle=-80+wave
    if state=='attack':
        angle=(-68,-78,-90,-100,-98,-32,-22,-31,-52,-65,-73,-76)[i]
    if state=='death': angle=-10
    if state=='victory': angle=-103+3*i
    px,py=x+7,y-8
    q,r=a.arc(px,py,angle,10)
    u,v=a.arc(px,py,angle,-5)
    a.line(q,r,u,v,'#',1)
    a.line(q,r,u,v,'M')
    a.stamp(q-3,r-5,ICE)
    a.stamp(q-3,r+2,"#.....# #y#.#y# .#ggg#. ..###..")
    if state=='attack' and 2<=i<=4:
        for k in [-1,1]:
            a.stamp(q+6*k-1,r-3+wave,".#. #4# #3# .#.")
        a.line(q-1,r-2,q+2,r-2,'i')
    a.stamp(px-1,py-1,MITT,dict(P='W'))


RIDER="""
....######..
..##WWWLLM#.
.#MWWWWWWWM#
#LWWggggggh#
#MMg#NNNNNN#
#Mg#NNNNNNN#
.#h#NNNNNNN#
..#bddddd##.
...#ccccb#..
....#####...
"""
HAWK="""
......########...
....##hhhhpppu#..
..##hpPPP##gyyh#.
.#hptPPWWNNeN###.
#rhhPWLLWWNN#ugg#
#rhPPWWWWWWW##gy#
.#rrMPPPWWL#..#h#
..###LLLL##....#.
.....####........
"""
TAIL="""
....#####..
..##pphhh##
##PPPprr###
.###hhr##..
...####....
"""


def feather(a,x,y,angle,far=False):
    # Four staggered tip arcs. Each feather has its own quill and underwing.
    for k in range(4):
        high=k*12
        t=angle-high
        length=17-k*2
        v,w=a.arc(x,y,t,length)
        p,q=a.arc(x,y,t,length-4)
        a.line(x,y,p,q,'#',3)
        a.line(p,q,v,w,'#',2)
        a.line(x,y,p,q,'t' if far else 'g',2)
        a.line(p,q,v,w,'r' if far else 'P',1)
        a.line(p,q,v,w,'t' if far else 'y')
        if not far: a.line(x,y,p,q,'y' if k%2==0 else 'P')
        a.p(v,w,'#')
    a.line(x,y,*a.arc(x,y,angle-22,6),'r',2)
    a.line(x,y-1,*a.arc(x,y-1,angle-22,5),'h',1)


def hawk(a,state,i):
    x,y,m=stance(state,i)
    flap=(212,236,215,181,160,149,166,199)[i%8]
    # Shift the bird's chest and feet forward when it spreads its talons.
    tuck=state=='attack' and 3<=i<=6
    if state=='attack':
        flap=(202,228,243,213,192,211,217,237,224,198,175,188)[i]
    if state=='idle':
        flap=(240,217,183,148,175,205)[i]
    if state=='death': flap=218-i*10
    if state in ('idle','walk','charge'):
        y+=round(1.8*sin(tau*i/(6 if state=='idle' else 8)))-1
    y=min(y,-3)
    x+=1
    v=y-8
    feather(a,x+3,v,-(flap-180),True)
    a.stamp(x-16,v-1 if not tuck else v-5,TAIL)
    # Rider with a streaming scarf, socketed into the saddle.
    pennon(a,x-4,v-6,i*.83,11 if tuck else 9)
    a.stamp(x-6+(2 if tuck else 0),v-13+(2 if tuck else 0),RIDER)
    eyes(a,x+(2 if tuck else 0),v-8+(2 if tuck else 0),m)
    if a.enemy: a.stamp(x-8,v-14,HORN)
    for k in [0,5]:
        u=x+k+(5 if tuck else -4)
        a.line(x+k,v+3,u,v+6,'#',1)
        a.line(x+k,v+3,u,v+6,'h')
        a.stamp(u-1,v+4,".##. #gg# .#y# ..#.")
    a.stamp(x-4,v-3+(2 if tuck else 0),HAWK)
    a.stamp(x-7,v-2,".######. #gggggg# #hbbgbh# #hbgygh# .#bbbh#. ..#gh#.. ...##...")
    feather(a,x-5,v,flap)
    if tuck:
        a.stamp(x+5,v+4,".....## .####g# #yggyh# .#h#y#. ..#.##.")


DRIVER="""
....######...
..##cbbbbd#..
.#bbbdgg#gg#.
#dbbbg4#gy3g#
#dhggg##g###.
.##PJNNNNNN#.
..#JNNNNNNN#.
..#thuuguhh#.
.#rhuurhuuhr#
..#rhrhhhh##.
...##hrrr#...
.....####....
"""
WHEEL="""
...###...
.##PPP##.
.#phthp#.
#PhtJthP#
#PtJgJtP#
#thtJtht#
.#trhrt#.
.##rrr##.
...###...
"""


def engine(a,state,i):
    x,y,m=stance(state,i)
    x=0
    y=0 if state!='death' else min(i,2)
    wave=i%2 if state in ('walk','charge') else 0
    tension=1
    recoil=0
    if state=='attack':
        tension=(1,3,5,7,8,0,0,0,0,0,0,1)[i]
        x=(0,0,0,1,1,-4,-5,-4,-2,0,1,0)[i]
        recoil=3 if 5<=i<=7 else 0
    if state=='hit': x=i-3
    if state=='death': x=-i
    # Two bound logs, wooden frame and a dwarf at the winch.
    for dy in [0,4]:
        a.stamp(x-16,y-14+dy,".#####. #pppht# #pJhth# #phhht# .#####.")
    up=round(1.3*sin(i*1.4)) if state=='idle' else wave
    if state=='victory': up=(1,-4,0)[i]
    u=x-6-tension//3-recoil
    v=y-23+up
    a.stamp(u-6,v,DRIVER)
    eyes(a,u,v+5,m)
    if a.enemy: a.stamp(u-8,v-3,HORN)
    a.stamp(x-12,y-12,".###########. #LLWW#dddbb# #LLWW#cccbc# .####hggggg#")
    a.line(x-13,y-8,x+13,y-8,'#',3)
    a.line(x-13,y-8,x+13,y-8,'t',2)
    a.line(x-12,y-10,x+13,y-10,'P')
    a.line(x-12,y-6,x+13,y-6,'J')
    for k in (-10,9):
        a.stamp(x+k-4,y-9,WHEEL)
        ang=45*i if state in ('walk','charge') else x*10
        for b in (0,180):
            a.line(x+k,y-5,*a.arc(x+k,y-5,ang+b,3),'J')
        a.p(x+k,y-5,'g')
    a.stamp(x-6,y-10,"######### #ggggggg# #hbbgbbh# #hbgygbh# .#bbgbh#. ..#bbh#.. ...#h#... ....#....")
    cx=x+13
    cy=y-13+wave
    if state=='death':
        cx-=i
        cy+=min(5,i*2)
    a.line(x-4,y-9,cx,cy,'#',2)
    a.line(x-4,y-9,cx,cy,'p',1)
    for s in [-1,1]:
        v=cy+s*(7-tension//4)
        t=cx-7
        tip=t-3-tension//3
        a.line(cx,cy,t,v,'#',2)
        a.line(cx,cy,t,v,'g' if s>0 else 't',1)
        a.line(t,v,tip,v,'#',1)
        a.line(t,v,tip,v,'P')
        a.line(tip,v,cx-4-tension,cy,'y')
    a.stamp(cx-2,cy-2,".###. #yyg# #ggh# #hhJ# .###.")
    if not (state=='attack' and 5<=i<=9):
        a.line(cx-13-tension,cy,cx+5-tension,cy,'#',1)
        a.line(cx-13-tension,cy,cx+5-tension,cy,'P')
        a.stamp(cx+3-tension,cy-2,"##... #W##. #LWW# #M##. ##...")
    a.stamp(x-2-tension//2,y-14+wave,".##. #pp# #Pt# .##.")


STAG="""
.....###.......
...##898##.....
..#8966677##...
.#876688998#...
#87668WWiWW8#..
#7668WWcWcWW8#.
#668WWWWbWWWW#.
#67W#NWWcWWN#..
#6g#NNNWWWNN#..
.#g#NNNNWNNN#..
..#b#NNNNNN#...
...#c######....
....######.....
"""
LEAF="""
.....##.
...##98#
..#9887#
.#88767#
#87667#.
#766##..
.###....
"""
LAMP="""
...##...
.##pp##.
#pttttr#
.######.
.#uggu#.
.#uyyg#.
..#eg#..
...##...
"""


def antler(a,x,y,s):
    for color,r in [('#',1),('P',0)]:
        a.path(x,y,[(0,0),(5,-3),(7,-6),(7,-9)],color,r,s)
        a.path(x,y,[(4,-2),(9,-3),(11,-6)],color,r,s)
        a.path(x,y,[(6,-5),(3,-7),(3,-9)],color,r,s)
    for dx,dy in [(7,-9),(11,-6),(3,-9),(6,-5)]: a.p(x+s*dx,y+dy,'W')


def stag(a,state,i):
    x,y,m=stance(state,i)
    wave=(0,1,2,1,0,-1)[i%6]
    if state=='attack':
        y=(1,2,1,-1,-3,-2,-2,-1,0,0,1,0)[i]
    boot(a,x,y,state,i)
    # Leaves turn a frame behind the wearer on each stride.
    for j in range(3):
        a.stamp(x-13+wave+j*2,y-10+j,LEAF)
    a.stamp(x-5,y-8,".#########. #jjdbbbb6# #76dgbbg7# #67dbgbb6# .#6dbbbg#. ..#######.")
    for s in [-1,1]:
        antler(a,x-1+s*4,y-13,s)
    a.stamp(x-7,y-18,STAG)
    eyes(a,x-2,y-10,m,5)
    a.stamp(x-10,y-14,LEAF)
    a.stamp(x-6,y-21,LEAF)
    a.stamp(x-2,y-7,".##. #gy# #gh# .##.")
    arc=-57+3*wave
    if state=='attack':
        arc=(-70,-86,-98,-101,-77,-35,-19,-21,-38,-47,-57,-57)[i]
    if state=='victory': arc=-82
    if state=='death': arc=-43
    hx,hy=x+5,y-7
    px,py=a.arc(hx,hy,arc,10)
    a.line(hx-4,hy+4,px,py,'#',1)
    a.line(hx-4,hy+4,px,py,'t')
    a.line(hx-1,hy+2,px,py,'p')
    a.stamp(hx-1,hy-1,MITT)
    swing=wave-1 if state!='attack' else (-1,0,2,3,3,2,-2,-3,-3,-1,0,1)[i]
    a.line(px,py,px+swing,py+3,'#')
    a.stamp(px-1,py-1,'.##. #PP# .##.')
    a.stamp(px-4+swing,py+2,LAMP,{'u':'8','g':'9','e':'i'} if state=='attack' and i in (3,4,5) else None)


ACORN="""
....####....
..##ppPp##..
.#pPtttpth#.
#Pttpttpthh#
#ttttttthhh#
.##########.
.#NNNNNNNN#.
..#NNNNNN#..
...######...
"""
BUD="""
.....##.
##..#98#
#8#.#87#
.#7#67#.
..#6##..
...#....
"""


def sprout(a,state,i):
    x,y,m=stance(state,i)
    arc=1 if state=='attack' and i in (4,5,6) else 0
    for s in [-1,1]:
        u=x+s*2
        if state in ('walk','charge'): u+=s*round(2*cos(i*tau/8))
        a.stamp(u-1,min(0,y)-3,'.##. #tt# .##.')
        a.stamp(x+s*3-3,y-8,LEAF,mirror=s>0)
    a.stamp(x-6,y-12,ACORN)
    eyes(a,x,y-6,m,3)
    a.stamp(x-4+i%2,y-17,BUD)
    if arc:
        a.line(x+3,y-5,x+9,y-6,'6',1)
        a.stamp(x+6,y-10,LEAF)


WYVERN="""
........########.....
......##yyyggggg#....
.....#gyyyyyyyggh#...
...##hgygghhggyggh#..
..#gghhghhhgghhgggh#.
..#gygghh##ggghgggg#.
.#hghhghhNN##gggggg##
#pWWggghNNeNN##gyyyg#
.#WLLhghNNeNN#ggyhyyh#
..##WWghhNNN#guuyNuyN#
.#WMLLhgggggguyyyyyyg#
.#W#MLhrhhhgggggghhh#.
..#.###rrrhhhhhh###...
......############....
"""
BODY="""
.........######.....
.......##ccaaac#....
......#gccaccTTc#...
....##ggUUTTTUUc#...
..##gghhHUUUUUTT#...
.#gggghghHHTTTUUc#..
#gxxxygggHUUUUUTT#..
#ghggyhhghHHHTTTU#..
#hghhhrhhgHUUUUTT#..
.h##ghhhrrhHHTTTT#..
.#hghhhhrrrhHUUT#...
..#hhhhrrrrrhHT#....
...#rrrrrrrrrr#.....
....##########......
""".replace("x","y")
LEG="""
..####..
.#yygg#.
.#gghh#.
.#hhhr#.
#hyWWgW#
########
"""
HORN_GOLD="""
.#.........
#y#........
#yg#.......
.#yg#....#.
.#hyy####g#
..#ggyyygg#
...#hhgggh#
....##hhh#.
......###..
"""
SUNSTONE="""
....#....
...#g#...
.##gyg##.
.#gyiig#.
#gyiiiyg#
.#giiyg#.
.##gyg##.
...#g#...
....#....
"""


def dragon_wing(a,x,y,t,small):
    # Flight muscles move the elbow. Three folding spars carry the membrane.
    u=round(4*cos(t))
    v=round(7*sin(t))
    elbow=(-6+u,-11+v)
    points=[(-19+u,-7+v),(-17+u,-2+v),(-13+u,1+v),(-9+u,3+v),(0,1)]
    if small: points=[(round(dx*.68),dy-3) for dx,dy in points]
    # Rasterize the membrane between rays, with inked outer facets.
    def line(f,g,col,r=0):
        a.line(x+f[0],y+f[1],x+g[0],y+g[1],col,r)
    for f,g in zip(points,points[1:]):
        line(f,g,'#',1)
        line(elbow,f,'#',1)
        for n in range(12):
            q=(round(f[0]+(g[0]-f[0])*n/11),round(f[1]+(g[1]-f[1])*n/11))
            line(elbow,q,'d' if small else 'b',1)
        line(f,g,'#')
    for end in points[:-1]:
        line(elbow,end,'h' if small else 'g')
    line((0,0),elbow,'#',2)
    line(elbow,points[0],'#',1)
    line((0,0),elbow,'h' if small else 'g',1)
    line(elbow,points[0],'y')
    line((0,-1),(elbow[0],elbow[1]-1),'y')


def dragon(a,state,i):
    x,y,m=stance(state,i)
    t=tau*i/(6 if state=='idle' else 8)
    if state in ('walk','idle','charge'):
        y-=round(1.5*sin(t))
    y=min(0,y)
    if state=='death': x,y=-min(i,3),min(2,i)
    palette={'y':'u','g':'C','h':'d','u':'b','r':'A','p':'r'} if a.enemy else {}
    attack=state=='attack'
    inhale=attack and 1<=i<=4
    heat=attack and 5<=i<=9
    if attack:
        x=(-1,-1,-2,-3,-2,3,3,2,2,2,1,0)[i]
        y=(0,-1,-2,-3,-4,-2,-1,-1,0,0,0,0)[i]
    # Tapering, segmented tail and its independent hot spade.
    tail=[(x-4,y-7),(x-13,y-4),(x-19,y-5),(x-23,y-10+round(3*sin(t-.7)))]
    for k in range(4):
        for j,(first,second) in enumerate(zip(tail,tail[1:])):
            w=4-j
            col=['#',palette.get('h','h'),palette.get('g','g'),'U'][k]
            if k==3:
                a.line(first[0],first[1]+w-1,second[0],second[1]+w-2,col)
            else: a.line(*first,*second,col,max(0,w-k))
    a.stamp(tail[-1][0]-3,tail[-1][1]-5,"..#... .#y#.. #ygy#. #hgyg# .#hg#. ..##..",palette)
    dragon_wing(a,x+6,y-18,t+.52,True)
    for j in [0,1]:
        u=x-9+14*j
        v=y-5
        if state in ('walk','charge'):
            u+=round(2*sin(t+3.14*j))
            v-=max(0,round(2*cos(t+3.14*j)))
        a.line(u+2,v+2,x+(-4 if j==0 else 4),y-9,'#',3)
        a.line(u+2,v+2,x+(-4 if j==0 else 4),y-9,'C' if a.enemy else 'h',2)
        a.stamp(u,v,LEG,palette)
    a.stamp(x-10,y-17,BODY,palette)
    a.stamp(x-10,y-8,LEG,palette)
    neck=(-6 if inhale else (3 if heat else 0))
    hx=x-1+(3 if heat else -2 if inhale else 0)
    hy=y-26+neck+(4 if m=='sleep' and state=='death' else 0)
    # Connect jaw and chest even at the peak of inhalation.
    a.line(x+4,y-13,hx+7,hy+11,'#',5)
    a.line(x+4,y-13,hx+7,hy+11,'g' if not a.enemy else 'C',4)
    a.line(x+7,y-13,hx+10,hy+11,'U',2)
    dragon_wing(a,x-4,y-16,t,False)
    a.stamp(hx+7,hy-6,HORN_GOLD,palette)
    if inhale or heat:
        a.stamp(hx+6,hy+10,".############ #gyyyyyyyyyyh# #hTTTTTTTTTTT# .#UUUUUUUUU##. ..#iVVVVVVV#.. ..#WyWWWWWyW#. ...#hhhggghh#. ....########..",palette)
    a.stamp(hx,hy,WYVERN,palette)
    if heat or inhale:
        a.line(hx+13,hy+12,hx+19,hy+12,'y' if heat else 'V',1)
        a.line(hx+12,hy+13,hx+19,hy+13,'i')
    if m in ('sleep','happy'):
        a.line(hx+10,hy+7,hx+10,hy+8,'N')
        a.line(hx+9,hy+8,hx+11,hy+8,'e')
    a.stamp(hx-4,hy-6,HORN_GOLD,palette)
    a.stamp(x-7,y-15,SUNSTONE,{'i':'i','g':'y'} if heat or inhale else {})


ARTISTS=[pike,owl,hawk,engine,stag,dragon,sprout]
CROPS=[(2,-11),(2,-11),(1,-13),(0,-13),(1,-13),(6,-20),(1,-9)]


def draw_frame(artist,k,side,state,i):
    a=Pose(side,k)
    costume(a,artist.__name__,state,i)
    artist(a,state,i)
    if a.overflow:
        raise ValueError((artist.__name__,side,state,i,len(a.overflow),sorted(a.overflow)[:4]))
    assert a.im.getbbox(),(k,state,i)
    return a


def build(artists,crops):
    # Each 312 px band contains two sets of 48 frames. Store silhouettes on the right.
    start=len(artists)*312
    atlas=Image.new('RGBA',(2048,start+20))
    unique=[]
    for k,artist in enumerate(artists):
        for side in range(2):
            frames=set()
            for j,(name,i) in enumerate(FRAMES):
                a=draw_frame(artist,k,side,name,i)
                frames.add(a.im.tobytes())
                x,y=j%16*64,312*k+side*156+j//16*52
                atlas.paste(a.im,(x,y))
                atlas.paste((255,255,255,255),(x+1024,y,x+1088,y+52),a.im)
                if j==0:
                    u,v=crops[k]
                    cx=32+u*(1 if not side else -1)
                    cy=48+v
                    head=a.im.crop((cx-13,cy-10,cx+13,cy+10))
                    atlas.paste(head,((k*2+side)*26,start))
            unique.append(len(frames))
    return atlas,unique


def proof(artists,atlas):
    image=Image.new('RGB',(64*len(artists),52*6+24),'#f7d9b9')
    for k,artist in enumerate(artists):
        for row,(side,j) in enumerate([(0,0),(1,0),(0,10),(0,26),(0,27),(0,47)]):
            x,y=j%16*64,312*k+side*156+j//16*52
            a=atlas.crop((x,y,x+64,y+52))
            ImageDraw.Draw(image).ellipse((k*64+21,row*52+47,k*64+43,row*52+50),fill='#b78081')
            image.paste(a,(k*64,row*52),a)
        x=k*52
        a=atlas.crop((x,atlas.height-20,x+52,atlas.height))
        image.paste(a,(k*64+6,314),a)
    return image.resize((image.width*3,image.height*3),Image.Resampling.NEAREST)


def render(name,artists,crops,decorate=None):
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof',type=Path)
    args=parser.parse_args()
    atlas,unique=build(artists,crops)
    if decorate: decorate(atlas)
    dest=ART/(name+'.png')
    if args.check:
        with Image.open(dest) as saved:
            assert saved.size==atlas.size and saved.tobytes()==atlas.tobytes()
    else: atlas.save(dest,optimize=True)
    if args.proof: proof(artists,atlas).save(args.proof)
    print(name,'slots',len(artists)*96,'unique',sum(unique),'per side',unique)


if __name__=='__main__': render('auxiliaries',ARTISTS,CROPS)
