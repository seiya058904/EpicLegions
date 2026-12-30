"""Amber island regiment. Draw all poses on a 64 by 52 integer grid."""
from math import sin, cos, tau
from auxiliaries import render, stance, boot
from tide import phase
from units import eyes, MITT


def rod(a,x,y,u,v,color='h',thick=0):
    a.line(x,y,u,v,'#',thick+1)
    a.line(x,y,u,v,color,thick)


ELYTRA="""
..........###.
.......###yyg#
.....##yiyygg#
...##yyyygggg#
..#yyggggbggg#
.#ygggcbcbggg#
#yggcbbaabgggh#
#ggcbaaybbgghh#
#ygbbacbdbggh#.
#ghgdbbbdggh#..
#hgggddgggh#...
.#hhgggghh#....
..##hhh###.....
....###........
"""


def scarab(a,state,i):
    x,y,m=stance(state,i)
    wind=state=='attack'
    stride=state in ('walk','charge')
    t=phase(state,i)
    if wind:
        y=(0,1,1,1,0,-3,-4,-2,-1,0,0,0)[i]
    # Alternating tripods, hooked hind feet and raised front legs on the toss.
    for j in (1,3,5,0,2,4):
        s=t+(j%2)*tau/2
        dx=round(2.7*cos(s)) if stride else 0
        dy=min(0,round(3*sin(s))) if stride else min(y,0)
        u=x-7+j*3
        z=u+dx+(-3 if j<2 else 2)
        if wind and j>3 and 5<=i<=7: dy-=3
        rod(a,u,y-7,z,dy-2,'h',1)
        a.stamp(z-2,dy-3,'.##.. #yg#. #ggg# #####')
    p=x+4
    h=y-8
    brace=state=='block' or wind and 1<=i<=3
    if brace: h+=2
    a.stamp(x-3,y-17,'......#####.. ....##yyygh#. ...#yggggghh# ..#gggchhhr#. .#hhhbdbrr#.. #dddddd###...')
    a.stamp(x-7,y-12,'..##########. .#dddbbbbhhr# #Ndddbbbhrrr# #Ndddbbghrrr# #Ndddddddddd# .###########.')
    a.stamp(p-5,h-6,'....#######.. ...#WLLLWWL#. ..#WWLLWWWLL# .#WMLLLLLM### #MMLM######## #SML#NNNNNNN# #SSL#NNNNNNN# #BSM#NNNNNNN# .#SLL#######. ..###MMB##... .....###.....')
    eyes(a,p+1,h,m)
    ang=(-10,-5,0,6,-4,-44,-63,-48,-30,-18,-14,-11)[i] if wind else (-72 if state=='victory' else -12+round(6*sin(t)))
    root=(p+5,h+2)
    u,v=a.arc(*root,ang,6)
    z,w=a.arc(u,v,ang-33,4)
    rod(a,*root,u,v,'g',1)
    rod(a,u,v,z,w,'y')
    a.line(root[0],root[1]-1,u,v-1,'y')
    a.p(z,w,'W')
    shift=4 if brace else 0
    if wind and i in (5,6,7): shift=-3
    a.stamp(x-11+shift,y-17+round(sin(t)),ELYTRA)
    if brace:
        a.stamp(x+1,y-13,'..#######. .#yyggygh# #ygccbggh# #ygbaabgh# #ggbcbghh# #hgggggh#. .#hhhgh#.. ..#####...')


EAR="""
##......
#W##....
#yWW##..
#yFFWW#.
.#yFFFg#
.#yRFg#.
..#ggh#.
...###..
"""
FOX_HEAD="""
....######...
..##WWyygg#..
.#WWWyyyygg#.
#WyyyyWyyWW##
#gyWWW#######
#gWWW#NNNNNN#
#hWW#NNNNNNN#
.#WW#NNNNNNN#
..#WWW#####W#
...#WWWWWgg#.
....#######..
"""
MOON="""###.... #yy##.. .##gg#. ...#yg# ...#ig# ..#Wgh# ##ygh#. #ghh#.. ###...."""


def fox(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    swing=state=='attack'
    # The tail swings a quarter-cycle behind the hips.
    tip=-round(sin(t-1)*2)
    if swing: tip=(0,-2,-4,-5,-3,1,2,3,2,1,0,0)[i]
    rod(a,x-2,y-4,x-10,y-6+tip,'g',2)
    a.stamp(x-17,y-12+tip,'...#####. ..#WWWyy# .#WWWyyy# #WWWWgyy# #WWygggy# #Wgggghh# .#ggghh#. ..#hhh#.. ...###...')
    boot(a,x,y,state,i)
    a.stamp(x-5,y-11,'..######.. .#hhgWWg#. #gggyWWgg# #gggyWWgh# #hgggWggh# .#bbbgdb#.. .#ddbbhh#. ..#hrhhh#. ...#####..')
    if state=='victory': y-=1
    dx=round(sin(t-.5))
    a.stamp(x+1,y-23+dx,EAR,dict(W='g',y='h',F='p'))
    a.stamp(x-5,y-19,FOX_HEAD)
    a.stamp(x-6+dx,y-23,'..###.. .#ggg#. #ggyyg# #hyyyg# #yyyyyg .#yyyyy')
    a.stamp(x-9+dx,y-27+int(swing and i in [4,5,6])*2,EAR)
    eyes(a,x+1,y-13,m)
    for col,r in [('#',2),('b',1),('c',0)]:
        a.path(x-2,y-10,[(0,0),(-6,-2+dx),(-11,-3+dx),(-15,-1-dx)],col,r)
    a.stamp(x-5,y-11,'.##...... #cccc#### #bbbaaacc# .#ddbbbb# .#bbddd#. .#bd###.. ..##.....')
    angle=(-18,-47,-93,-152,-145,-19,-11,-4,9,8,1,-10)[i] if swing else -10+round(sin(t)*7)
    if state=='victory': angle=-79
    u,v=a.arc(x+1,y-7,angle,9 if swing else 7)
    rod(a,x+1,y-7,u,v,'g',0)
    a.stamp(u-1,v-1,MITT)
    if not swing or i<5 or i>=10:
        a.stamp(u,v-6,MOON)
        a.p(u+3,v-2,'c')
    elif i in (5,6):
        a.line(u+3,v-2,u+9,v-3,'i')
        a.p(u+12,v-4,'g')


DRILL_HEAD="""
...########..
..#WWWLLMMh#.
.#WLLLLLgggh#
#WLLMMMM#####
#BMM#########
#SM#NNNNNNNN#
#SM#NNNNNNNN#
.#M#NNNNNNNN#
..#MM#######.
...###gghh#..
......####...
"""


def mole(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    attack=state=='attack'
    turn=0
    if attack:
        if i in [2,3,8,9]:
            # A small rolling crest marks the underground portion of both legs.
            for j in range(7):
                u=x-12+4*j
                h=round(sin(t+2*j)*2.5)
                a.stamp(u,y//2-4-abs(h),'.###. #Ppp# #hhtJ #tJJJ')
                a.p(u+2,y-9-2*h,'t')
                a.p(u+1,y-8-2*h,'g')
            a.line(x-13,0,x+16,0,'D')
            return
        turn=(0,2,0,0,-4,-5,-2,1,1,0,-1,0)[i]
        y=(0,1,0,0,0,-4,-2,1,1,1,0,0)[i]
    # Diving and breaching are drawn on a sheared chassis. The drill has a
    # separate angle and its flutes scroll by a pixel through every key.
    for j in range(14):
        u=x-11+j
        v=y-6+round((j-6)*turn/12)
        a.line(u,v,u,v+4,'#',1)
        a.line(u,v,u,v+4,'S')
        if 0<j<13: a.line(u,v+1,u,v+3,'N')
        if (j+i)%4==0: a.p(u,v+4,'L')
    for j in range(3):
        u=x-9+5*j
        v=y-4+round((j-1)*turn/3)
        a.stamp(u-1,v-1,'### ### ###')
    rod(a,x-8,y-11,x-9+turn,y-21-turn,'h')
    u=x-9+turn
    v=y-21-turn
    for j in range(1,10):
        z=v+1+round(1.1*sin(j*.73-t))
        a.line(u-j,z,u-j,z+4,'#',1)
    for j in range(1,10):
        z=v+1+round(1.1*sin(j*.73-t))
        a.line(u-j,z,u-j,z+4,'b')
        a.p(u-j,z,'c')
    a.stamp(u-1,v-2,'.#. #yg# .#.')
    a.stamp(x-7,y-19+turn//2,DRILL_HEAD)
    eyes(a,x-2,y-13+turn//2,m)
    a.stamp(x-2,y-22+turn//2,'.####. #Wyyg# #yiigh #yggh# .####.')
    chassis='..#######........ .#yyggggh######## #ggbbbbgyyygggggh# #hgbabghggggggghh# #hgdbdghhhhhhhhh# .#hhrrhrrrrrrrr#.. ..#############...'
    for j,row in enumerate(chassis.split()):
        for n,c in enumerate(row):
            if c!='.': a.p(x-12+n,y-11+j+round((n-8)*turn/15),c)
    for j in range(3):
        u=x-9+5*j
        v=y-4+round((j-1)*turn/3)
        a.stamp(u-1,v-1,'hgh gyg hgh')
        a.p(*a.arc(u,v,i*90,1),'h')
    if state in ('walk','charge') and i%2==0:
        a.stamp(x-17,-3-i%3,'.W. ggy ...')
    for edge in [True,False]:
        for j in range(14):
            h=round((13-j)*.43)
            u=x+4+j
            v=y-8+round(j*turn*.17)+round(sin(t))
            if edge: a.line(u,v-h,u,v+h,'#',1)
            else:
                z=(round(i*.7)+j)%4
                a.line(u,v-h,u,v+h,'r' if z==0 else 'g')
                a.line(u,v-h,u,v,'y' if z>=2 else ('h' if z==0 else 'g'))
                if z==2: a.line(u,v-h,u,v,'W')

ROBE="""
....#####....
..##LLWWL#...
.#dbdLLWbb#..
.#bbbcWbdch#.
#bccbbgghbd#.
#dbbbhygbcb#.
.#hgdgbbcbb#.
.#bbbdhghhd#.
#gcbbddgghh#.
.#ggggghggh#.
..#########..
"""
SKEP="""
.......###.......
......#gyh#......
.....#yyggg#.....
....#yyggghh#....
...#hhhhhhrhh#...
..#yWyyygggghh#..
..#ggghhhhhhhh#..
.#yyWyygggggggh#.
#yygggggggggghhh#
#ghh#############
.#SLL#NNNNNNNN#..
.#LLL#NNNNNNNN#..
#WLWW#NNNNNNNN#..
#WWWWL#######W#..
#WW##LWWWWWW##...
.##..#######.....
"""


def hive(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    cast=state=='attack'
    boot(a,x,y,state,i)
    a.stamp(x-6,y-12,ROBE)
    a.stamp(x-10,y-9,'.#####. #ggyyg# #hhhgh# #ggggh# #hgggh# .#rrr#. ..###..')
    a.stamp(x-8,y-24,SKEP)
    eyes(a,x,y-13,m,4)
    angle=(-30,-51,-69,-74,-68,-12,2,7,0,-5,-12,-17)[i] if cast else -23+round(9*sin(t))
    if state=='victory': angle=-63
    u,v=a.arc(x+5,y-7,angle,10)
    rod(a,x,y-9,x+5,y-7,'b',1)
    rod(a,x+5,y-7,u,v,'g')
    a.stamp(x+3,y-9,'.##. #yy# #gh# .##.')
    a.stamp(u-4,v-4,'...###... ..#yyg#.. .##yhh##. #yggyygg# #ghgyhhg# .##ggh##. ..#ygh#.. ...###...')
    # The bees lift off before the staff descends and return from the rear.
    if not cast or i<5 or i>9:
        for n in (0,1):
            z=x+9+n*9+round(2*cos(t+n*2))
            w=y-21-n*3+round(1.3*sin(t*2+n*2))
            if cast and i<5: z+=i
            a.stamp(z-3,w-2,'..##.. .#WW#. ###g## #g#yg# .####.' if i%2 else '.#..#. #W##W# .#hg#. #g#yg# .####.')


DIAL="""
.....#####....
....#ygghh#...
....#g###h#...
...##g###h##..
..#yyggggggh#.
.#ggWWWWWWWgh#
#ggW#WW#WWWWh#
#gyWWWW#W#WWh#
#gyWWWW##WWWg#
#hg#WWW#WWWWg#
#hgWWWWWW#NNN#
#hggWWW##NNNN#
.#ghgW#NNNNNN#
.#ghh#NNNNNNN#
..#hh#NNNNNNN#
...#rW#######.
....#LLWWWWW#.
.....#######..
"""
GLASS="""
#########
#gyyyygg#
#########
.#iVVVi#.
..#gyg#..
...#g#...
..#iVi#..
.#VggyV#.
#########
#yyggggh#
#########
"""
TURN="""
###......##
#g##....#y#
.#y##..#yg#
.#gW###yg#.
..#WygVW#..
...#ggW#...
..#ViigW#..
.#giV#gig#.
#gg##.##gg#
#h#....#gh#
##......##.
"""


def sand(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    cast=state=='attack'
    boot(a,x,y,state,i)
    a.stamp(x-6,y-12,ROBE)
    a.stamp(x-13,y-11+round(sin(t)),'......### .######ch# .#bcccbch# #bcbbddbh# #bbdddbdh# .#bddhhh#. #bdhh##... #hh##..... .##.......')
    rod(a,x-7,y-9,x-10,y-14,'h')
    a.stamp(x-15,y-18,'.##..##. #gy##yg# #g#gg#g# .#gyyg#. ..####..')
    a.stamp(x-7,y-26,DIAL)
    eyes(a,x,y-14,m)
    dx=(1,2,4,6,6,5,3,2,1,0,0,0)[i] if cast else 0
    dy=(1,2,3,3,2,-3,-3,-2,-1,0,1,1)[i] if cast else round(sin(t))
    u,v=x+10+dx,y-17+dy
    rod(a,x+9,y-3,u,v,'h')
    rod(a,x+3,y-7,u-1,v+8,'b',1)
    a.stamp(u-2,v+6,'.##. #yg# #hh# .##.')
    if cast and i in (2,3,4):
        if i==3:
            a.stamp(u-5,v-4,'###.....### #gh#...#Wg# #giy#.#yyg# #gVyg#WgVg# #yiVygVWWg# #gVVW#Vgig# #gyy#.#Wyg# #gh#...#gg# ###.....###')
        else: a.stamp(u-5,v-5,TURN,mirror=i==4)
    else:
        a.stamp(u-4,v-5,GLASS)
        if cast and 5<=i<=8:
            for j in range(8):
                z,w=a.arc(u,v,j*45+i*10,6+i-4)
                a.p(z,w,'U')
                a.p(z,w+1,'W')


CAT="""
.##..........##...
.#g##.......#yg#..
.#yhg##...##yyg#..
.#g#ygg###yWyyg#..
.#g##gyyyWWyygg#..
#yygggWWyyyyyggg#.
#ygggyyyyyyygggg##
#yyyyyy###########
#gyyyggg#NNNNNNNN#
#gWWWyyg#NNNNNNNN#
#gyyygghh#NNNNNNN#
.#gggggygg#######.
.#hygggWWyyyyyyg#.
..#hggggWWyyggg#..
...##hgggggggh#...
.....#########....
"""
PAW="""
..#####..
.#WWWyy#.
#WWWWyyg#
#WW#WW#y#
#yy#yy#y#
.#######.
"""
SADDLE="""
###############
#ygggggggggggh#
#gcbbbbcbbbbgh#
#gbcbbbybbbbgh#
#gbcbbygybbbgh#
#gbbyygggyybgh#
#hgbbyygyybggh#
.#hgbbbybbggh#.
..#hggcbbggh#..
...#hhggggh#...
....##hhh##....
......###......
"""


def lion(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    walk=state in ('walk','charge')
    attack=state=='attack'
    sleep=state=='idle'
    crouch=(3,4,5,4,-2,-7,-6,1,3,3,2,2)[i] if attack else (5 if sleep else 0)
    y=min(0,y)
    stride=y+crouch
    # Back leg off the ground a moment after the leading one. Stretch before takeoff.
    for j in (1,3,0,2):
        front=j>=2
        leg=x+(-11 if not front else 9)+5*(j%2)
        dx=0
        dy=0
        if walk:
            ang=t+j*tau/4
            dx=round(4*cos(ang))
            dy=min(0,round(5*sin(ang)))
        if attack and 1<=i<=7:
            dx=(4 if front else -3)
            if i in (4,5,6):
                dy=(-4,-12,-9)[i-4] if front else (-2,-7,-7)[i-4]
                dx+=(1 if front else -2)
        if state in ('victory','hit'): dy=y
        rod(a,leg,stride-12,leg+dx,dy-4,'g' if j%2==0 else 'h',3)
        a.stamp(leg+dx-3,dy-5,PAW,{'W':'P','y':'h'} if j%2 else {})
    tail=x-17
    pts=[(0,0),(-5,-round(3*sin(t))),(-8,-4-round(3*sin(t))),(-8,-9-round(4*sin(t))),(-5,-12-round(4*sin(t))),(-3,-11-round(4*sin(t)))]
    for color,radius in [('#',2),('g',1),('y',0)]: a.path(tail,stride-10,pts,color,radius)
    a.stamp(tail-7,stride-23-round(4*sin(t)),'..#### .#cbba# #cbbdb# #bbdd#. .###...')
    rod(a,x-12,stride-12,x+9,stride-12,'g',5)
    a.stamp(x-15,stride-16,SADDLE)
    # Two wing bones. Growth from the base keeps their silhouette broad and legible.
    w=round(2*cos(t))
    if attack: w=(-1,-2,-3,-2,3,3,3,1,-2,-2,-1,0)[i]
    if sleep: w=-3
    for j in (2,1,0):
        u=x-16+j*2
        v=stride-28-w+j*4
        knee=x-9+j
        level=v+round(2-j*.76)
        for color,radius in [('#',3),('W',2)]:
            a.path(x,stride,[(1,-15),(knee-x,level-stride),(u-x,v-stride)],color,radius)
        a.line(knee,level+2,u,v+2,'P')
    rod(a,x+2,stride-15,x-7,stride-23-w,'b',2)
    a.line(x,stride-16,x-7,stride-23-w,'c')
    a.line(x+2,stride-16,x-5,stride-24-w,'g',1)
    hx=x+7+round(sin(t)*1.5)
    hy=stride-25+(1 if sleep else 0)
    if attack: hx+=(-2,-2,-2,0,2,3,2,1,0,0,-1,-1)[i]
    # Nimbused sun disc; at full stretch its rays tuck in.
    u=hx-1
    v=max(-39,hy-6)
    for j in range(8):
        z,h=a.arc(u,v,j*45,7)
        a.line(z,h,z,h,'#',1)
        a.p(z,h,'g')
    a.stamp(u-5,v-5,'...#####... ..#yyyyy#.. .#yiWgggy#. #yiWgggggy# #yWggggggy# #ygggggggy# #ygggggggh# #ygggggghh# .#ygggghh#. ..#hhhhhh#. ...#####...')
    a.stamp(hx-7,hy+10,'######....... #cbaaabb##### #bccbbccbbcb# .#bbccbbcbbd# ..##dddyygd#. ....##ygag#.. ......#yg#... .......##....')
    a.stamp(hx-5,hy,CAT)
    eyes(a,hx+5,hy+9,'sleep' if sleep and i!=4 else m,4)


ARTISTS=[scarab,fox,mole,hive,sand,lion]
CROPS=[(2,-10),(1,-14),(0,-12),(2,-14),(1,-15),(12,-13)]
if __name__=='__main__': render('amber',ARTISTS,CROPS)
