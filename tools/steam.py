"""The Star Railway company. Original 1:1 pixel clusters with 20-frame attack tracks."""
from math import cos, sin, tau, pi
from pathlib import Path
import sys
from auxiliaries import boot, pennon, stance, render, draw_frame, FRAMES
from tide import phase
from units import eyes, MITT

# Two steps between compression and release, extra poses follow through.
# Samples 0..11 are the existing twelve-key schedule. Charge stores the eight
# extra keys 1.5, 2.5, 3.5, 4.75, 5.5, 6.5, 7.5, 8.5 respectively.
BETWEEN=(1.5,2.5,3.5,4.75,5.5,6.5,7.5,8.5)


def motion(state,i):
    key=BETWEEN[i] if state=='charge' else i
    if state=='charge':
        state,i='attack',int(key)
    x,y,m=stance(state,i)
    if int(key)!=key:
        h,k,_=stance(state,i+1)
        x=round(x+(h-x)*(key-i))
        y=round(y+(k-y)*(key-i))
    return state,i,key,x,y,m


def pose(key,values):
    i=int(key)
    return round(values[i]+(values[i+1]-values[i])*(key-i)) if i<11 else values[-1]


CAP="""
....######...
..##aaaccb#..
.#caaccccbb#.
#bcaccc#gyg#.
#bbcbbbgiygh#
#dbbhyyyyyyg#
#dg#####ggghh#
#WWNNNNNNNN##
.#WNNNNNNNN#.
..#NNNNNNNN#.
...#NNNNNN#..
....######...
"""
JACKET="""
..#######.
.#caaccc#.
#bccbcbb#.
#bdbggbb#.
#bdbygbb#.
#dgggygg#.
.#dbbbb#..
..#####...
"""
GAUNTLET='.###. #WPP# #PPh# .###.'


def sleeper(a,x,y,angle):
    for j in range(22):
        k,t=a.arc(x,y,angle,j-11)
        colors='######' if j in (0,21) else ('#WLQM#' if j in (3,4,17,18) else '#PptJ#')
        for r,ch in enumerate(colors):
            a.p(*a.arc(k,t,angle+90,r-2),ch)


def layer(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=phase(state,i)
    atk=state=='attack'
    if atk: y=pose(k,[0,0,1,2,0,2,2,1,1,0,0,0])
    if state=='death': y=min(y,2)
    boot(a,x,y,state,i)
    px,py=x-4,y-19
    tilt=-16+round(4*sin(wave))
    if atk:
        px=pose(k,[-4,-4,-2,7,9,10,10,9,8,6,1,-3])
        py=pose(k,[-19,-18,-11,-4,-3,-3,-3,-3,-3,-3,-12,-19])
        tilt=pose(k,[-17,-25,-55,-7,0,0,0,0,0,0,-50,-21])
    if state=='death': tilt=10+i*8
    grounded=atk and 3<=i<10
    if not grounded: sleeper(a,px,py,tilt)
    a.stamp(x-5,y-10,JACKET)
    a.stamp(x-5,y-18,CAP)
    eyes(a,x+1,y-10,m,3)
    tx=x-4
    for j in range(11):
        v=y-8+round(sin(j*.5+wave)*1.1)
        a.line(tx-j,v-1,tx-j,v+2,'#')
        a.p(tx-j,v,'g')
        a.p(tx-j,v+1,'h')
    a.stamp(x-6,y-8,'############. #yyyyygggggh# .#ghhhhhhgh#. ..#########..')
    a.stamp(x-5,y-6,GAUNTLET)
    if grounded:
        sleeper(a,px,py,tilt)
        a.stamp(px+4,py-5,".###. #yyy# .#g#. .#h#.")
    # Low steel mallet goes over the worker's head in the windup.
    gx,gy,theta=x+7,y-6,-53+round(sin(wave)*12)
    if atk:
        gx=pose(k,[6,2,-2,-5,-4,10,10,8,6,5,5,5])
        gy=pose(k,[-7,-8,-10,-13,-14,-8,-8,-10,-9,-8,-7,-6])
        theta=pose(k,[-60,-93,-108,-128,-105,0,0,-35,-45,-42,-50,-62])
    if state=='victory': theta=-95;gy-=4
    tip=a.arc(gx,gy,theta,7)
    a.line(x+1,y-6,gx,gy,'#',2)
    a.line(x+1,y-6,gx,gy,'b',1)
    a.line(gx,gy,*tip,'#',1)
    a.line(gx,gy,*tip,'h')
    a.stamp(gx-2,gy-1,GAUNTLET)
    a.stamp(tip[0]-3,tip[1]-3,'.#####. #WLLLM# #LMMLM# #LMMLS# #SMSSS# .#####.')


RIDER="""
......#####..
.....#aaccb#.
...##accbgg#.
..#ccbbbhyy#.
.#bbgggggggg#
.##WWNNNNNN#.
..#WNNNNNNN#.
...#NNNNNNN#.
....##NNNN#..
....#bb###...
...#ccbg##...
...#cdbgb#...
...#bdbg###..
...##PPhMM#..
.....#####...
"""
BIRD="""
....................#####....
...................#WWWWW#...
..................#WWWWWMW#..
..................#WWWWNWW#..
..................#WWWWWWM#..
..................#WWWWLMM#..
.....#########...#WWWWW###...
....#WWWWWWWWW###WWWWLM#.....
...#WWWWWWWWWWWWWWWWWLM#.....
.##WLLLWWWWWWWWWWWWWLM#......
#WWWLMMWWWWWWWWWWWLLM#.......
.#LLMMLLWWWWWWWWLLLM#........
..######LLLLLLLLMM##.........
........##########...........
"""
BAG=""".########. #gyyygggh# #ptpppptJ# #WttWWtWJ# #WWWttWWJ# #WWWWWWWJ# #pppppptJ# .########."""


def feather(a,x,y,angle,n):
    # The outer feathers travel farther, sweep back and overlap the next tip.
    for s,col,size in [(0,'#',2),(0,'L',1),(-1,'W',1)]:
        for j in range(4):
            u,v=a.arc(x,y,angle-(15-j*6),n-j*2)
            a.line(x,y+s,u,v+s,col,size)
    a.p(x,y+1,'M')


def post(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=phase(state,i)
    attack=state=='attack'
    angle=round(199+47*sin(wave))
    if attack: angle=pose(k,[180,148,121,151,235,211,171,127,118,154,204,191])
    if state=='death': angle=196-i*5
    y=min(-8,y-7+round(1.2*sin(wave+.9)))
    if state=='death': y=-5
    for j in range(2):
        a.stamp(x-6+j*4,y-1+j,'..##. .#ug# #gyg# .###.')
    feather(a,x-6,y-8,angle+8,13)
    a.stamp(x-14,y-14,BIRD)
    mouth=0
    if attack: mouth=pose(k,[0,0,0,2,3,4,3,2,1,0,0,0])
    beak=x+10
    a.stamp(beak,y-11-mouth,'..####... .#yyyg##. #ggggggg# .########')
    a.stamp(beak,y-8,'######### #uyyyyyg# #ugggggh# .#ouuuh#. ..#hhh#.. ...###...')
    if mouth>0:
        a.line(beak,y-9-mouth,beak+2,y-8,'#')
        a.p(beak+1,y-9,'o')
    hx=x-3-(2 if attack and i in (3,4) else 0)
    hy=y-24+round(.8*sin(wave+1))
    pennon(a,hx-2,hy+9,wave,11)
    a.stamp(hx-6,hy,RIDER)
    eyes(a,hx,hy+6,m,3)
    a.stamp(hx-8,hy-2,'.####.. #WWWW## .#MMLLW# ..###MM# .....##.')
    a.stamp(hx+2,hy+10,GAUNTLET)
    feather(a,x-2,y-5,angle,14)
    a.stamp(x-15,y-11+round(sin(wave-.6)),BAG)
    for n in range(3):
        u,v=a.arc(x-13,y-10,193+19*n,8)
        a.line(x-13,y-10,u,v,'#',2)
        a.line(x-13,y-10,u,v,'W',1)
    if attack and k>=3 and k<5:
        a.stamp(x+11,y-15-round((k-3)*1.1),'######## #WLLWWL# #WW#RoW# #WLWWWW# ########')


GOWN="""
....#####...
...#cyyyc#..
...#bycyb#..
..#bbycyb#..
..#cbygyb#..
.#acbdgdb#..
.#ccbdddbc#.
#acbbghgbbg#
#yygg#.#gyy#
.####...###.
"""
HOOD="""
....######...
..##WWWLLM#..
.#WWWWWWLLM#.
#LWWW#######.
#LWW#NNNNNNN#
#MLWNNNNNNNN#
#ML#NNNNNNNN#
.##WNNNNNNNN#
.#WW#NNNNNN#.
..#WW######..
...##gggg#...
.....####....
"""
GLASS="""
...###...
..#yyy#..
.#g443g#.
.#g4i4h#.
#y34i43g#
#y3i432g#
.#g432h#.
..#gyg#..
...#g#...
...#h#...
....#....
"""


def mirage(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=phase(state,i)
    y+=round(sin(wave))
    if state=='death': y=0
    attack=state=='attack'
    for j in range(2):
        th=(210,159)[j]+round(sin(wave)*17)
        u,v=a.arc(x-4,y-10,th,13-j*2)
        a.line(x-4,y-10,u,v,'#',4)
        a.line(x-4,y-10,u,v,'4',3)
        a.line(x-5,y-10,u,v,'3')
        a.line(u,v,u+2,v-2,'3')
        a.line(u+3,v,u+4,v+2,'3')
    pennon(a,x-3,y-12,wave,13)
    a.stamp(x-6,y-10,GOWN)
    for j in (0,1):
        ax=x-2+5*j
        curl=[(0,-16),(0,-20),(-2+j*3,-23),(-5+j*5,-24)]
        a.path(ax,y,curl,'#',1)
        a.path(ax,y,curl,'g')
        a.stamp(ax-6+j*5,y-26,'.#. #y# .#.')
    a.stamp(x-6,y-20,HOOD)
    eyes(a,x+1,y-15,m,3)
    a.stamp(x-5,y-10,GAUNTLET)
    mx,my=x+9,y-10+round(sin(wave+.9))
    gx=mx
    if attack:
        gx=x+pose(k,[9,9,9,9,10,10,10,9,8,8,9,9])
        mx=gx+pose(k,[0,0,0,0,0,4,9,10,7,3,1,0])
        my=y+pose(k,[-10,-11,-12,-13,-14,-12,-11,-11,-12,-11,-10,-9])
    if state=='victory': my-=i
    a.line(x+3,y-9,gx,my+3,'#',2)
    a.line(x+3,y-9,gx,my+3,'W',1)
    a.stamp(gx-2,my+2,GAUNTLET)
    a.stamp(mx-4,my-5,GLASS)

MASK="""
.....######....
...##yyyyygg#..
..#yyWggggggh#.
.#yggh######gg#
#yygh#NNNNNN#h#
#ygg#NNNNNNNN#h#
#ghg#NNNNNNNN#h#
#ghg#NNNNNNNN#h#
#hgh#NNNNNNNN#h#
.#hgh#NNNNNN#h#
..#hhr######h#.
...##hhhhhhh#..
.....#######...
"""
VALVE="""
...######...
..#yygggg#..
.#gNggNygN#.
#gggggggggg#
.#hNghNghh#.
..#hhrhh##..
...######...
"""


def welder(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=phase(state,i)
    attack=state=='attack'
    hood=attack and 2<=i<=8
    boot(a,x,y,state,i)
    a.stamp(x-12,y-18,'.#####. #gyygg# .#LMS#. .#LMS#. #gyyyg# #hgggh# #cbbbd# #bdddd# #gyyyg# #hgggh# #ccbbd# #cbbdd# #dbhhd# .#####.')
    hose=[(-10,-14),(-11,-18),(-10,-21),(-7,-23),(-4,-23),(-2,-20)]
    a.path(x,y,hose,'#',1)
    a.path(x,y,hose,'g')
    a.stamp(x-6,y-11,'.##########. #accccccbbb# #cbLLMMbbbM# #bgghhggghb# #bgpppppphb# #dbpggpppbd# #dbbgghhbbd# .#dggggggd#. ..########..')
    a.stamp(x-14,y-10,'.##########. #gyyghgyyyg# #rppp#h#ppp# #rptp###ppt# #rptppppppt# #rhhhhhhhhh# .##########.')
    hy=y-21
    a.stamp(x-6,hy,MASK)
    eyes(a,x+2,hy+6,m,4)
    if hood:
        a.stamp(x-3,hy+1,'..#######.. .#ygygghg#. .#ggggghh#. ..#hrhhh#.. ...#####...')
    else:
        for j in [1,4,7]: a.line(x+j,hy+4,x+j,hy+9,'h' if j==1 else 'g')
        a.line(x,hy+6,x+8,hy+6,'g')
    gx=x+6
    gy=y-5+round(sin(wave))
    if attack:
        gx=x+pose(k,[6,6,6,7,8,9,8,9,8,7,6,6])
        gy=y+pose(k,[-5,-5,-6,-6,-8,-9,-8,-7,-8,-8,-6,-6])
    if state=='victory': gy-=5
    a.path(x,y,[(-6,-4),(-4,-2),(4,-3),(gx-x,gy-y)],'#',1)
    a.path(x,y,[(-6,-4),(-4,-2),(4,-3),(gx-x,gy-y)],'M')
    a.stamp(x-3,y-7,GAUNTLET)
    a.stamp(gx-2,gy-4,'.....####.. ..###gyyg#. .#hgygygh#. .#ggg####.. #hh##...... .##........')
    a.stamp(gx-2,gy-2,GAUNTLET)
    if hood and i in (5,6,7):
        a.stamp(gx+7,gy-6,'..3...4.. .3444443. 34i4iii43 .344443.. ...3.....')
    elif attack and i>=9:
        for j in range(2):
            a.stamp(x-10-j*3,y-22-j*4-i+9,'.MM.. MLWW. .LL..',{'M':'L'} if j==1 else {})


TAIL="""
.....#######..
...##WWWWWW#..
..#WWWWWWL#...
.#WWWWLLWL#...
#WWWWWLWgg#...
.#WWyWWgyyg#..
.#WgyWWgyyg#..
.#gygygyyuug#.
.#dygggguugh#.
..#hguuguhhg#.
...#ouugghh##.
....#oohh##...
.....####.....
"""
FOX="""
.#......#.....
#y#....#g#....
#Wy#..#gyg#...
#Wgy##gyyyg#..
#zygggggghg#..
.#ygW#######..
.#yg#NNNNNNN#.
..#WNNNNNNNN#.
..#WNNNNNNNN#.
...#NNNNNNNN#.
....########..
"""


def scope(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=phase(state,i)
    attack=state=='attack'
    recoil=attack and i in (5,6)
    if attack:
        x=pose(k,[0,1,1,2,2,-4,-3,-2,0,1,0,0])
        y=pose(k,[0,0,1,1,1,-3,-2,0,1,1,0,0])
    boot(a,x,y,state,i)
    a.stamp(x-17,y-13+round(sin(wave)*1.4),TAIL,{'z':'p'})
    a.stamp(x-8,y-11,'..#########. .#aacccccbc# .#cbbbbcbbd# #ccbbdbcbbd# #cbdddbgggd# #bbdd#dtttd# #gygh#dtttd# .####.#####.')
    hx=x-6
    hy=y-19
    a.stamp(hx,hy,FOX,{'z':'P'})
    a.stamp(hx+2,hy+2,'.###.###. #g4g#g4g# #h3h#h3h# .###.###.')
    eyes(a,hx+6,hy+7,m,3)
    if not attack:
        # Collapse the tripod onto a shoulder for travel.
        a.line(x-8,y-11,x+4,y-5,'#',2)
        a.line(x-8,y-11,x+4,y-5,'g',1)
        a.path(x,y,[(-8,-11),(-6,-10),(2,-6)],'y')
        angle=-26+round(sin(wave)*5)
        if state=='victory': angle=-61
        sx,sy=x+6,y-8
        length=11
    else:
        drop=pose(k,[7,4,0,0,0,2,3,1,0,0,2,6])
        sx,sy=x+4,y-11
        length=pose(k,[10,11,12,14,18,12,11,10,10,12,11,9])
        angle=pose(k,[-24,-14,-5,0,0,-29,-24,-11,-7,-6,-12,-24])
        ux=12+(-3 if recoil else 0)
        uy=-9-drop
        for d in [-1,0,1]:
            a.line(ux,uy,ux+(5-drop//2)*d,-1-drop,'#',1)
            a.line(ux,uy,ux+(5-drop//2)*d,-1-drop,'h' if d==0 else 'g')
        a.stamp(ux-2,uy-2,'.###. #ygy# #ghg# .###.')
    co,si=cos(angle*pi/180),sin(angle*pi/180)
    for dy in range(-20,7):
        for dx in range(-5,22):
            j,h=round(co*dx+si*dy),round(co*dy-si*dx)
            if j< -1 or j>length+1: continue
            r=1 if j<4 else (3 if j>=length-2 else 2)
            if abs(h)>r+1: continue
            col='d' if h==r else 'b'
            if j in (0,1,4,5,length-2,length-1): col='g'
            if j==length: col='N' if abs(h)<2 else 'h'
            if h==-r: col='y' if col=='g' else 'c'
            a.p(sx+dx,sy+dy,'#' if abs(h)>r or j<0 or j>length else col)
    a.stamp(sx-2,sy+1,GAUNTLET)
    if attack and 3<=k<=4.75:
        z,w=a.arc(sx,sy,angle,length)
        a.stamp(z-1,w-3,'..4.. .4i4. 4iii4 .4i4. ..4..')


TRUNK="""
......########.....
....##MLLLLLMM#....
...#MWWLLMMMMMM##..
..#MLLLMMMMMMMMMS#.
.#MLMMMMM#########.
#MLMMMMM#NNNNNNNN#.
#MMMMMM#NNNNNNNNNN#
#MMMMMM#NNNNNNNNNN#
#MMMMMS#NNNNNNNNNN#
#MMMMMS#NNNNNNNNNN#
#MMMMMSS#NNNNNNNN#.
#SSSSSSSS#MMMMMS#..
.#SSSSSSSMMSSSS#...
..#BBSSSSSSSSS#....
...#####BBB###.....
........####.......
"""
EAR="""
....#####....
..##yWLLM#...
.#hyLLLLLM#..
#gyLLMMMMMM#.
#gLMMMMMMMM#.
#LMMSMMMMMMS#
#LMSMMMMMMMS#
#LMSMMMMMMMS#
#SMMMLMMMMMS#
.#SLLLMMMMS#.
..##LLLMSMS#.
....#LSMSS#..
.....#SSS#...
......###....
"""
PRESS="""
.....#######......
...##yyyyyyg##....
..#yyggggggghg#...
.#yg#########hg#..
.#g#WWWWWWWWW#gh#.
#yg#WNNWNNWNNW#h#.
#g#WWNNWNNWNNW#h#.
#gh#WNNWNNWNNW#h#.
#gh#WNNWNNWNNW#h#.
#gh#WWWWWWWWWW#h#.
.#gh##########gh#.
..#ghggghgggghh#..
...##hhhhhhhh##...
.....########.....
"""


def foot(a,x,y,far):
    a.stamp(x-5,y-9,'..########. .#LLLMMSMS# #LLMMMMMMS# #gyyyyyygh# #ghhhhhhhr# #MLMMSSSSB# #MSMSMSMSB# #WL#WL#WL#B #ML#ML#ML#B ###########',{'M':'S','L':'M','g':'h','y':'g','W':'L'} if far else {})


def mammoth(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=phase(state,i)
    attack=state=='attack'
    if state=='death': y=i*2-2
    if attack:
        x=pose(k,[0,-1,-3,-3,-2,1,2,3,2,1,0,0])
        y=pose(k,[1,1,0,-1,-2,2,2,0,-1,0,0,0])
    for j in range(4):
        ox,oy=0,0
        if state=='walk':
            alpha=wave+j*tau/4
            ox=round(3*sin(alpha))
            oy=min(0,round(4*cos(alpha)))
        if attack and i<5 and j==3:
            ox=round(k)
            oy=-round(1.25*k)
        if state=='victory': oy=y
        px=x+(-13 if j%2==0 else 8)+4*(j<2)
        py=oy-2*(j<2)
        a.line(px,min(y-11,-7),px+ox,py-4,'#',5)
        a.line(px,min(y-11,-7),px+ox,py-4,'S',3)
        foot(a,px+ox,py,j<2)
    a.line(x-10,y-15,x+3,y-15,'#',10)
    a.line(x-10,y-15,x+3,y-15,'S',9)
    a.line(x-12,y-16,x+2,y-16,'b',7)
    a.stamp(x-21,y-23,'...#########. ..#yaaaacccg# .#ycccccbbbh# .#yccbbbbbbb# #ygbbbbbbbbb# #hgbbbddbbbb# #ghbbddddbbb# #hbbbbbddbbb# #bbbdddbbbbb# #bbbdddbbbbb# #hbbbbbddbbb# #ghbbddddbbb# #ggyyyyyyggg# .#hhhggghhh#. ..#########..')
    for j in (0,1):
        ex=x-14+j*13
        ey=y-31-j*2
        a.stamp(ex-4,ey,'.#######. #gyyyggg# #hgggghh# .#######. ..#LMS#.. ..#LMS#.. ..#LMS#.. ..#LMS#.. .#yyyyg#. #hhggghh# #bbbbddb# #########')
        for z in range(3):
            h=(z*3+round(wave*1.5)+j)%10
            wy=max(-47,ey-3-h)
            a.stamp(ex-1-h,wy,'.LL.. LWWW. .LWL.' if h<6 else '.M. ML. ...')
    a.gauge=x-13,y-15
    a.stamp(x-18,y-23,PRESS)
    hx=x+7
    hy=y-22+(2 if attack and 4<i<8 else 0)
    if state=='death': hy+=i//2
    a.stamp(hx-5,hy,TRUNK)
    eyes(a,hx+4,hy+6,m,4)
    a.stamp(hx-10,hy+1+round(sin(wave)),EAR)
    bend=4+round(3*sin(wave))
    if attack: bend=pose(k,[4,3,6,9,11,-7,-6,-4,0,3,5,4])
    if state=='death': bend=-6
    bend=min(9,bend)
    if state=='victory': bend=10
    nozzle_x=min(26,hx+17+(1 if bend<0 else 0))
    nozzle_y=hy+6-bend
    path=[(hx+11,hy+11),(hx+12,hy+12),
          (nozzle_x-3,hy+13),(nozzle_x+1,hy+9),(nozzle_x+1,min(nozzle_y+2,hy+8)),(nozzle_x-1,nozzle_y)]
    for color,w in [('#',4),('S',3),('M',2)]:
        a.path(0,0,path,color,w)
    for p,q in path[1:-1]:
        a.line(p-1,q+1,p,q-1,'L')
    a.stamp(nozzle_x-4,nozzle_y-3,'.#####. #gyygg# #yWWyg# #yWWyg# #gghhh# .#####.')
    a.stamp(hx+1,hy+10,'..#####....... .#WLLL#....##. .#WWLL#...#W#. ..#WLLL###WL#. ..#WWWWWWWWL#. ...#WWWWLLM#.. ....##LLLM#... ......####....')


ARTISTS=[layer,post,mirage,welder,scope,mammoth]
CROPS=[(0,-11),(2,-20),(1,-13),(0,-13),(1,-11),(14,-13)]
# Leave the first 312x20 strip for the twelve native portraits.
# Hand silhouettes for three puffs and one spiral. Wind disperses them
# in reverse size order after the tusk flares.
PUFFS=[
    ".##.. #ww#. #was# .ss#.",
    "...##.. ..#ww#. .#wwww# #wwaas# #wasss# .#ass#. ..###..",
    "....###.... ...#www#... ..#wwwww#.. .##wwwaaw#. #wwwasssa#. #wwas##sa#. #waas#aass# .#aasaaas#. ..#assss#.. ...#####...",
    """
    ......#####......
    ....##wwwww##....
    ...#wwwwwwwww#...
    ...#wwwwwwaww#...
    .##wwwwaaawwaw#..
    #wwwawaaasssaaw#.
    #wwaaaaasssssaaw#
    #wwaaass#####saw#
    .#waass#wwww#saa#
    #wwass#wwaaaw#sa#
    #waass#was#aw#sa#
    #aasss#as##aw#ss#
    .#ss#ss##saa#ss#.
    ..##.##sssss###..
    .......#####.....
    """
]


def plumes(atlas):
    ink={'#':'383256','w':'fff9e1','a':'a4e0f9','s':'728aca'}
    for frame,pattern in enumerate(PUFFS):
        rows=pattern.split()
        w,h=len(rows[0]),len(rows)
        assert w<=20 and h<=20 and all(len(r)==w for r in rows)
        for side in (0,1):
            for j,row in enumerate(rows):
                for i,c in enumerate(row[::1-2*side]):
                    if c=='.': continue
                    px=330+20*frame+side*80+i-w//2
                    atlas.putpixel((px,atlas.height-10+j-h//2),(*bytes.fromhex(ink[c]),255))


def gauge_table():
    pairs=[draw_frame(mammoth,5,0,state,i).gauge for state,i in FRAMES]
    data="extends RefCounted\n# Boiler dial origins generated by tools/steam.py.\nconst GAUGE:=[\n"
    for row in range(6):
        data+="\t"+", ".join("Vector2i(%d,%d)"%p for p in pairs[row*8:row*8+8])+",\n"
    return data+"]\n"


if __name__=='__main__':
    render('steam',ARTISTS,CROPS,plumes)
    file=Path(__file__).resolve().parents[1]/'game'/'dial.gd'
    if '--check' in sys.argv: assert file.read_text(encoding='utf-8')==gauge_table()
    else: file.write_text(gauge_table(),encoding='utf-8',newline='\n')
