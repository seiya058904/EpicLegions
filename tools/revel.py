"""The travelling pageant. 48 keyed native cels per character and team."""
from math import cos, sin, radians, tau, pi
from auxiliaries import Pose, boot, render
from high_guards import disc, pivot
from steam import motion, pose
from sky import rod, tick, PAW
from units import eyes

SILK={
    'I':(255,250,223),'w':(255,229,182),'m':(214,172,154),'n':(137,94,111),
    'q':(67,52,88),'l':(100,79,136),'s':(163,142,213),'K':(55,38,70),
    'O':(255,210,57),'G':(146,55,42),'D':(69,35,58),
    'f':(245,75,77),'F':(211,38,59),'R':(151,24,67),'Z':(255,157,144),
    'Y':(255,253,144),'P':(187,119,71),'X':(99,162,255)
}
COAT='..#######.. .#accccca#. #cbbggbbbc# #bbggbbbbd# #ddddYgddd# #bcbbggbbd# #bcbdbbbbd# #dgggggggd# .#########.'
PANDA="""
..###.......###...
.#qqq#.....#qKK#..
#qKKKK#####KKKKK#.
#qKK#IIIIIII#KKK#.
.#K#IIIIIIIIIW##..
..#IWIIII##II#I#..
.#WWIIII#KK#IW#I#.
.#WIIIIIKK#IIIIW#.
.#wwIIIIW#######W#
.#wwWII##NNNNNNN##
.#mwWI#NNNNNNNNN#.
..#mwI#NNNNNNNNN#.
..#mwW#NNNNNNNNN#.
...##WI#########..
.....##IIIIwww#...
.......#######....
"""
FLORAL='..##... .#iZ### #iZZZi# #ZZfZZ# .#fOf#. #iZfZZ# #ZZ#iZ# .##.##.'
TIGER='..##....#####... .#g#...#g#g#y#.. #N#..##N#N#gN#.. #N###ggNNgNNgg## .#NgNNggNNggNNNN# ..#NNNNNNNNN#y#. ..#N##g##gNN#N#. .#g#.....##gg#.. .##.......##....'


def cloth(a,x,y,length,angle,bend,t,body='bc',width=3):
    # The loose end follows the wrist with a phase lag.
    track=[]
    for j in range(length+1):
        u,v=a.arc(x,y,angle,j)
        v+=round(bend*sin(.29*j+t)*j/length)
        track.append((u,v))
    for z in range(width+2):
        for idx,(u,v) in enumerate(track):
            c='#' if idx==length or z in (0,width+1) else body[int(z==1)]
            a.p(u,v+z,c)
            if idx and abs(v-track[idx-1][1])>1:
                a.p(u,v+z+(1 if track[idx-1][1]>v else -1),c)


def paws(a,start,end,c='q'):
    rod(a,start,end,c,1)
    a.stamp(end[0]-2,end[1]-2,PAW)


def gong(a,state,i):
    a.colors=a.colors|SILK
    state,i,k,x,y,m=motion(state,i)
    t=tick(state,i,k)
    if state=='attack':
        x=pose(k,[0,-1,-2,-2,0,2,3,3,2,1,0,0])
        y=pose(k,[0,0,-1,-2,0,2,1,0,0,-1,0,0])
    fallen=state=='death' and i>1
    if fallen: x,y=-3,6
    else: boot(a,x,y,state,i)
    cloth(a,x-4,y-10,13,162 if state=='idle' else 183,2,t)
    a.stamp(x-5,y-11,COAT,dict(b='q',d='K',c='I',a='L',g='w',Y='I'))
    a.stamp(x-6,y-11,'############ #cbcccccccb# .#bbbcbbbd#. ..#ddddbg#.. ...#####....')
    hx=x-1 if state=='attack' and k<4 else x
    a.stamp(hx-8,y-23,PANDA)
    eyes(a,hx+1,y-13,m,4)
    gx=x+11
    gy=y-7+round(cos(t))
    angle=82+round(6*cos(t))
    if state=='attack':
        angle=pose(k,[82,-54,-61,-33,-50,90,68,87,118,124,103,87])
        gx=x+pose(k,[11,12,13,13,10,12,14,15,13,12,12,11])
        gy=y-8+pose(k,[2,2,1,1,1,-1,0,0,1,1,2,2])
    elif state=='victory': angle=-86; gy-=5
    elif state=='block': gx-=4; gy-=4
    elif state=='hit': gx-=2; gy-=3; angle=24
    elif state=='death': angle=-23+10*i
    gy=min(gy,-6)
    rod(a,(x+5,y-7),(gx,gy-6),'P')
    rod(a,(gx,gy-6),(gx,gy),'c')
    bright=state=='attack' and 5<=k<6
    disc(a,gx,gy,6,'#gYOYgG' if bright else '#gYgqKK')
    a.line(gx-3,gy-4,gx-1,gy-5,'I')
    a.line(gx+2,gy+4,gx+3,gy+3,'w')
    grip=(x,y-5)
    if state=='attack':
        hand=pose(k,[0,-3,-6,-5,-3,5,4,2,-1,-2,-1,0])
        grip=(x+hand,gy if k>=4.75 else y-5+pose(k,[0,0,-3,-6,-4,0,0,0,0,0,0,0]))
    if fallen: grip=(x-1,-3)
    # A back swing over the ear, then the head meets the centre of the gong.
    tip=a.arc(*grip,angle-90,7)
    if state=='attack' and k==5: tip=(gx,gy)
    rod(a,grip,tip,'g')
    disc(a,*tip,2 if not bright else 3,'#RFf')
    a.p(tip[0]-1,tip[1]-1,'Z')
    paws(a,(x-4,y-7),grip,'K')


RACCOON="""
.##.........##.
#wm#.......#mw#
#wKq#######qKw#
#wKqmmwwwwwqKw#
.#mmwwwwwwwwm#.
.#nmmwWIIIIII#.
.#nmmWI######I#
#nmmWI#NNNNNNN#
#nmmI#NNNNNNNN#
#nnwW#NNNNNNNN#
.#nnW#NNNNNNN#.
..#mmw#######..
...##wIIIIII#..
.....#######...
"""
RINGTAIL='...#####....... ..#wwnmm##..... .#Iwwnmmwn###.. #wwwnmmwInnmw#.. #mwwnmmIwnnmw#.. #mmnmmwwnnwmw#.. .#mnmmwwnnwm#.. ..##mmwwnn##... ....######.....'
CHINA='...#######... .##WiiiiiW##. #iWbWWWbbWWi# #WiiiiiiiiiW# .##2bbbbb2##. ...#######...'


def spin_plate(a,u,v,i):
    a.stamp(u-6,v-3,CHINA,dict(b='2'))
    a.p(u+(i%5)-2,v-2,'3')
    a.p(u-4+i%2*8,v,'X')


def plate(a,state,i):
    a.colors=a.colors|SILK
    state,i,k,x,y,m=motion(state,i)
    t=tick(state,i,k)
    if state=='attack':
        y=pose(k,[0,1,1,2,0,-3,-4,-2,0,1,1,0])
    fallen=state=='death' and i>1
    if fallen: x,y=-4,3
    # One leg kicks up to counterbalance the spinning porcelain.
    if state=='walk' or (state=='attack' and 3<k<=7):
        v=round(4.3*sin(t))
        for j in (-1,1):
            fx=x+j*v
            fy=y-1-max(0,round(cos(t)*4*j))
            rod(a,(x,y-5),(fx,fy),'n',1)
            a.stamp(fx-2,fy-1,'.###. #mmw# #####')
    elif not fallen: boot(a,x,y,state,i)
    pivot(a,x-3,min(-3,y-5),RINGTAIL,12,5,round(7+sin(t-.8)*15))
    a.stamp(x-5,y-11,COAT,dict(g='O'))
    a.stamp(x-7,y-22,RACCOON)
    a.stamp(x-4,y-10,'########## #ffFFFFFR# .#RRfFFR# ..######.')
    a.stamp(x-5,y-26,'##........ #b###..... .#bcc##... .#ccbb##.. .#yOOggd#. .#bbbbbb#. ..######..')
    disc(a,x-5,y-26+round(sin(t)),2,'#gY')
    eyes(a,x+1,y-14,m,4)
    for s in (-1,1):
        idle_angle=(-118 if s<0 else -70)+round(5*sin(t+s))
        grip=(x+10*s,y-10+round(sin(t)*1.6*s))
        length=11
        thrown=False
        if state=='attack':
            if s>0:
                angle=pose(k,[-69,-72,-76,-74,-56,-25,-13,-7,-32,-58,-69,-74])
                grip=(min(12,x+8),y-9+pose(k,[0,0,1,1,-2,-4,-3,1,1,0,0,0]))
                thrown=5<=k<9
            else:
                angle=pose(k,[-118,-112,-126,-131,-126,-112,-107,-104,-107,-112,-119,-117])
        elif state=='victory': angle=-90+s*(20+round(sin(t)*15))
        elif state=='hit': angle=-112+s*12+i*4
        elif state=='death':
            angle=-90+s*(32+i*13)
            grip=(x+5*s,y-7)
            length=9
        elif state=='block': angle=idle_angle+15
        else: angle=idle_angle
        if s<0 and not fallen: angle=min(-107,angle)
        if s>0 and not fallen: angle=max(-76,angle)
        tip=a.arc(*grip,angle,length)
        rod(a,grip,tip,'O')
        paws(a,(x+s*3,y-7),grip,'I')
        if not thrown:
            spin_plate(a,tip[0],tip[1]-2,round(t*4)+s)
        elif k==5:
            for d in (0,3):
                a.line(tip[0]-2,tip[1]-d,tip[0]+3,tip[1]-d,'I')


DANCER="""
..#............
.#c##..#####...
..#bc##cbbba#..
...#cIIIIIIIW#.
..#bIIIIIIIIII#
.#bIIIW########
.#bIIW#NNNNNNN#
#bbIW#NNNNNNNN#
#bbW#NNNNNNNNN#
.#bW#NNNNNNNNN#
..##w#NNNNNNN#.
....##yyyyyyy#.
......#######..
"""
FROCK="""
...######....
...#iWbc#....
...#Wbcbd#...
..#cbbbd##...
..#bYggbW#...
.#YIgO#IWI#..
#yOgOO#WIW#..
##ggO#WWL#...
..########...
"""


def canopy(a,x,y,tilt,scale,step):
    # A faceted oval seen from below; six ribs and one pendulous knot.
    if scale<4:
        pivot(a,x,y,'.###. #Ogy# #gyO# #gyO# #OgO# #OgO# #ggP# #Ogg# #gPg# #rgg# .#g#. ..#..',
              2,8,tilt+61)
    else:
        high=round(scale*.68)
        tw=radians(tilt)
        def point(u,v):
            return x+round(cos(tw)*u-sin(tw)*v),y+round(cos(tw)*v+sin(tw)*u)
        for dx in range(-scale,scale+1):
            for dy in range(-scale,scale+1):
                u,v=dx*cos(tw)+dy*sin(tw),dy*cos(tw)-dx*sin(tw)
                if (u/(scale+.38))**2+(v/(high+.38))**2>1: continue
                rim=(u/(scale-.69))**2+(v/(high-.69))**2>1
                a.p(x+dx,y+dy,'#' if rim else ('O' if v<=2 else 'g'))
        for j in range(5):
            angle=pi*(j/5+step*.039)
            u,v=round(cos(angle)*(scale-1)),round(sin(angle)*(high-1))
            a.line(*point(u,v),*point(-u,-v),'P')
            a.p(*point(u,v),'w')
        a.stamp(x-2,y-2,'.###. #GGG# #GyG# #GGG# .###.')
        bx,by=point(scale-1,1)
        a.line(bx,by,bx-1,by+4,'#')
        a.stamp(bx-3,by+3,'.###. #fF#. #RR#. .##..')


def parasol(a,state,i):
    a.colors=a.colors|SILK
    state,i,k,x,y,m=motion(state,i)
    t=tick(state,i,k)
    roll=0
    depth=86
    width=1
    theta=-38
    tilt=0
    leg1=75
    leg2=102
    reach=8
    cx=x
    cy=y-11
    if state=='attack':
        angle=lambda arr: pose(k,arr)
        roll=angle([0,12,45,165,300,352,361,370,366,358,358,360])
        cy=angle([-11,-9,-16,-19,-21,-19,-18,-17,-15,-12,-9,-11])
        cx=angle([0,-2,-3,-1,1,2,2,1,-1,-2,-1,0])
        theta=angle([-38,-17,-35,-39,-51,-60,-63,-57,-46,-32,-28,-40])
        tilt=angle([6,10,-7,13,14,20,11,-2,-10,11,18,6])
        width=angle([1,1,4,8,10,10,10,10,9,6,1,1])
        reach=angle([8,8,9,12,12,13,13,13,12,8,8,8])
        leg1=angle([74,55,39,11,-35,-15,6,44,69,89,77,75])
        leg2=angle([102,125,150,212,135,116,119,121,124,124,105,102])
        depth=angle([80,71,115,171,118,101,100,116,108,91,75,80])
    elif state=='walk':
        cy=-12+round(cos(t))
        theta=-28+round(5*cos(t))
        leg1=90+round(53*sin(t))
        leg2=90-round(53*sin(t))
        roll=9
    elif state=='victory':
        width=10
        cx=0
        cy=-14-i
        leg1=46-i*16
        leg2=91
        theta=-62+round(6*sin(t))
        tilt=15-i*10
    elif state=='death':
        roll=-11-16*i
        leg1=64-i*16
        leg2=91-i*21
        cx,cy=-4,-11+min(3,i)*2
        theta=-70+i*14
        width=max(1,8-i*3)
    elif state=='block':
        width=8
        theta=-25+2*i
        tilt=73
        cy-=1
    elif state=='hit': roll=-27+6*i
    # Separate hem, head, foot and tassel pivots keep the profile readable
    # during the flip. The outstretched shoe coincides with the impact frame.
    def joint(ang,n): return a.arc(cx,cy,ang,n)
    for j,ang in enumerate([leg2,leg1]):
        length=(10 if j==0 else (15 if -45<ang<45 else 10))
        if cy>-10: length=min(length,10)
        knee=joint(ang+(-7 if j else 5),length//2)
        toe=joint(ang,length)
        toe=toe[0],min(toe[1],0)
        rod(a,(cx,cy),knee,'m',1)
        rod(a,knee,toe,'W')
        a.stamp(toe[0]-1,toe[1]-2,'.##. #Yg# .###')
    for n in (0,1):
        v=joint(roll+123,4)
        cloth(a,v[0],min(-8,v[1]-4+n*4),16+2*n,180+11*n,2.8,t+n,'bc' if n else 'ca',2)
    # A second hand counterbalances the travel arc.
    free=joint(depth+94,10)
    free=free[0],min(free[1],-2)
    paws(a,(cx,cy-1),free,'I')
    pivot(a,cx,cy,FROCK,6,3,roll)
    head=joint(roll-90,6)
    pivot(a,*head,DANCER,7,8,roll)
    flower=a.arc(*head,roll+196,6)
    pivot(a,*flower,FLORAL,3,3,roll)
    for d in (1,5):
        eye=a.arc(*head,roll,d)
        second=a.arc(*eye,roll+(180 if m=='sleep' else 90),1)
        a.line(*eye,*second,'Y')
    grip=joint(theta+(13 if width<4 else 28),11)
    shaft=a.arc(*grip,theta,reach)
    paws(a,(cx+3,cy-1),grip,'W')
    rod(a,grip,shaft,'g')
    canopy(a,*shaft,tilt if width>=4 else theta,width,round(t*3))


OPERA="""
.###..........
.#IW###.......
.#IWIIW###....
.#IbbIIIIW##..
.#IbIbcaIIW#..
.#IbbbbbbcbW#.
.#WIWWWbWbbIW#
.#WWWWWWIIWWI#
#WWwW#########
#WW#NNNNNNNNN#
#mW#NNNNNNNNN#
#mW#NNNNNNNNN#
.#mw#NNNNNNN#.
..##w#######..
....#######...
"""
FOLDED='..####. .#WII# #WIIW# #WIW#. .#w#.. ..#...'
HUNT="""
....................
...##........####...
..#NN#.....##NyNN##.
..#N#....##NNgNNygN#
...#N####NggNNNN##I#
....#NNgNNNggNNNI..#
...##NgNgNNN#####NI.
..#NNNNNNN##..#NN##.
.#N###NN##..##N##...
#N#.#NN#...#NN#.....
.#.#N##....###......
..###...............
"""


def puppet(a,state,i):
    a.colors=a.colors|SILK
    state,i,k,x,y,m=motion(state,i)
    t=tick(state,i,k)
    fall=state=='death' and i>=2
    if fall: x,y=-3,4
    else: boot(a,x,y,state,i)
    angle=-42+round(6*sin(t))
    head=0
    if state=='attack':
        x=pose(k,[-1,-2,-3,-3,-1,2,3,2,1,0,0,-1])
        angle=pose(k,[-38,-58,-67,-73,-53,-23,-13,-17,-24,-30,-31,-39])
        head=pose(k,[0,-6,-12,-6,0,5,10,9,7,3,0,0])
    if state=='victory': angle=-72+i*6
    if state=='block': angle=-51+i*5; head=11
    if state=='hit': angle=-55-5*i; head=-11
    if fall: angle=-4; head=18*i
    cloth(a,x-4,y-10,12,185,2.4,t,'bc',3)
    a.stamp(x-7,y-13,'..#########... .#dcaaacccbd#. .#bccccgcbdb#. .#bcccgbcbbd#. ..#bbgygbbd#.. ..#dddddbb#... .#bcccggcc#... .#cccbbgbbd#.. #acccbbgbbc#. #cccbbdgbbd#.. #gggggggggg#.. .##########...')
    hx=x+round(head*.12)
    for j in range(2):
        cloth(a,hx-5,y-19+4*j,15-j*2,181-j*21,2.5,t+1.6*j,'LI',2)
    pivot(a,hx,y-14,OPERA,6,10,head)
    for d in (1,5):
        u,v=a.arc(hx,y-14,head,d)
        a.line(u,v,u+(m=='sleep'),v+(m!='sleep'),'Y')
    a.stamp(hx-10,y-20,FLORAL,dict(f='h',Z='O',O='D'))
    grip=x+6,y-10
    length=12
    if state=='attack':
        dx=pose(k,[0,-1,0,1,2,3,4,3,1,0,0,0])
        grip=x+6+dx,y-10-round(dx*.6)
    tip=a.arc(*grip,angle,length)
    # The tiger leaves its rod at the contact frame. Only the fan is left.
    rod(a,grip,tip,'O')
    for d in (3,6,9): a.p(*a.arc(*grip,angle,d),'P')
    folded=fall or (state=='attack' and 5<=k<9)
    if folded:
        a.stamp(tip[0]-2,tip[1]-4,FOLDED)
    else:
        twist=round(12*sin(t))
        if state=='attack': twist=pose(k,[0,-11,-21,-40,-16,-3,11,15,10,6,4,0])
        pivot(a,*tip,TIGER,8,7,twist)
    paws(a,(x+3,y-7),grip,'c')
    a.stamp(x-10,y-10,'####... #gyg##. #gaccb# #gcabb# #gggc#. .####..')
    a.stamp(x-11,y-10,PAW)


LOTUS='....###.... .###WiW###. #ZfWIIIWfZ# #iZIIIIIiZ# #iWZIIIiWi# .#iWZIfWi#. ..#fZZZf#.. ...#ggg#... ....###....'
def fin(a,x,y,t,j):
    # One inked edge around every column. The upper and lower blades move
    # out of phase, but stay attached below the knot.
    for n in range(16):
        v=y+round(j*(n*.45+sin(n*.24)*2)+sin(n*.31+t)*n*.18)
        h=round(1+2.3*sin(pi*n/15))
        if n==15: h=0
        a.line(x-n,v-h-1,x-n,v+h+1,'#')
        if n==15: continue
        a.line(x-n,v-h,x-n,v+h,'I')
        a.p(x-n,v,'f' if n<8 else 'F')
        if h>=3: a.p(x-n,v-j,'Z')


FISH="""
.......#############.......
....###fFFF#YOg#FFfI##.....
..##ffIffII#Yg#ffIIIII##...
.#IIIfIIfI#IOg#FIIWIIWIW#..
#fIIffIIfI#Yg#fIIIII#K#IW#.
#IffIfffIf#Og#fIIIII#NKfI#.
#fIIIfIIfI#Og#ffIIII#NNfIW#
#fIIfIIIIf#Og#ffffffIFfIIW#
#ffffIIIIf#Og#ffIIIIIIIIWw#
#fIIffIIfI#gg#fIIIIIWIIIwm#
#fIIfIffIf#gg#IIIIIIWIWwm#.
.#IIfIIIfI#gP#IIIWIWWWwm#..
..#wffIIIfI#gP#WWIWWWwm#...
...#wwwwwwm#P##wwwwwm##....
....##mmmmmmmmm######......
......#########............
"""
OPEN='...#####.. ..#IwWWI#. .#IW###w# #Iw#RNK## #w#RNNND# #w#RNNND# #w#RFNND# #w#fFFRD# .#w####W# ..#wwww#.. ...####...'


def tassel(a,x,y,t):
    dx=round(1.65*sin(t))
    rod(a,(x,y),(x+dx,y+4),'O')
    a.stamp(x+dx-2,y+3,'.###. #YYg# #OgP# .###.')


def koi(a,state,i):
    a.colors=a.colors|SILK
    state,i,k,x,y,m=motion(state,i)
    t=tick(state,i,k)
    x=round(cos(t)*1.4)
    y=-10+round(1.6*sin(t))
    if state=='attack':
        y=pose(k,[-10,-9,-9,-11,-13,-12,-10,-9,-8,-8,-9,-10])
        x=pose(k,[0,0,-1,-1,-1,3,-2,-3,-2,-1,1,0])
    elif state=='death': y=min(-1,-12+i*3); x=-2
    elif state=='hit': y=-10-i; x=-4+i
    elif state=='victory': y-=3; x=i-1
    elif state=='block': y=-7+i; x=-i
    # The long tail is a tied pair of forked silk streamers.
    for j in (-1,1):
        fin(a,x-9,y-7,t+j*.7,j)
    cloth(a,x-10,y-8,14,185,2.9,t+.55,'Ff',2)
    if state!='death':
        for n in range(3):
            tassel(a,x-8+n*6,y-3,t+.53*n)
    a.stamp(x-10,y-15,FISH)
    opened=state=='attack' and 3<=k<=7
    if opened:
        a.stamp(x+10,y-10,OPEN)
        if k<=5:
            disc(a,x+16,y-5,3 if k>=4 else 2,'#jvV')
            a.p(x+15,y-6,'i')
    else:
        a.stamp(x+13,y-8,'.###. #IIW# .###. .#ww# ..##.')
    a.stamp(x-14,y-10,'###...### #ca#.#ac# #cb###bc# #dbacaad# #cb###bd# ###...###')
    a.stamp(x-5,y-9,'..##.. .#fI#. #ffII# .#IWI# ..#IW# ...##.')
    # The lotus bends backward with the recoil, then swings through.
    rider=x-1
    if opened: rider-=round(1.4*(k-5))
    ry=y-23-int(state=='walk')
    a.stamp(rider-6,ry,'...######.. ..#WIIIIW#. .#LLIWWLLI# #LLW######. #LL#NNNNNN# #LL#NNNNNN# .#M#NNNNNN# ..#b######. ..#ccccbb#.. ..#dbbbbd#.. ..#######...')
    eyes(a,rider,ry+4,m,2)
    tilt=round(10*sin(t+.2))
    pivot(a,rider-1,ry,'.....######.... ...##accccb##.. .##ccbbbcbbbb# #cbcbbbd##bdb# .#bdd##...#bd# ..###......###',12,4,tilt)
    cloth(a,rider-4,ry+6,9,183,1.5,t,'bc',2)
    swing=round(1.8*sin(t+.36))
    top=(rider+11+swing,ry-6+swing)
    grip=(rider+5,ry+7)
    length=7+swing
    for c,depth in (('#',1),('g',0)):
        a.path(0,0,[grip,(top[0]-3,top[1]+2),top,(top[0]+4,top[1]),(top[0]+7,top[1]+3),(top[0]+7,top[1]+length)],c,depth)
    a.stamp(grip[0]-2,grip[1]-2,PAW)
    lx,ly=top[0]+7,top[1]+length
    a.stamp(lx-5,ly-3,LOTUS)
    a.stamp(lx-1,ly+5,'### #g# #O# ###')


CARRIER="""
...######.
..#accbbc#
##ccbbIWW#
#IbII######
.##I#NNNNN#
..#I#NyNyN#
..##NNyNyN#
...#O######
..#gybba#..
.#ggdbbd#..
..#dbbd#...
...####....
"""
HEAD="""
........##............
.....###Og##..........
....#gOOgggg#.....#...
##..#gcbbbbb##...#y#..
#W###bIIIIIIbb###Og#..
.#IbcIIIIIIWII##ggg#..
.##bcbb#####WWgg###...
#W##bb#NNNNN###gggO##.
#IWLbb#NNNyNN#ggOYYOg#
.##Lcbb#NNyNN#YygyKgg#
##cbbba#NNyN#yIIIWWgg#
#WIIWbbb#####yIWWI###.
.#LWWbccbbyggYI##W#W#.
..##bbbcggyyWO#....#..
....##bbbgggg#........
......#######.........
"""
ANTLER='##........ #y#..##... #yg##yg#.. .#OOOgg##. ..#gggggg# ...###ggg# ......###.'
FAN='....##.... .###Og##.. #YYOrgOg#. .##gYOOgg# ##b#bbgOg# #cbccbbbg# .#bbbbbdb# #acb##gOg# #b##.##Ob# ##...#ggb# .....#bbd# ......###.'
JAW='##........... #g###.....### #OIIR####i##. .#yIwwIIIg#. .#Yggggggg#. ..########..'


def page(a,x,y,px,py,phase,walking,bent):
    stem_x=x+4
    stem_y=y-7+bent
    rod(a,(stem_x,stem_y),(px,py),'g')
    for n in (-1,1):
        h=phase+pi*(1+n)/2
        u=round(sin(h)*4) if walking else 3*n
        v=max(0,round(cos(h)*2)) if walking else 0
        a.line(x+1,stem_y+3,x+u,y-v-1,'#',1)
        a.stamp(x+u-1,y-v-2,'#### #gd# ####')
    a.stamp(x-6,stem_y-6,CARRIER)
    a.stamp(stem_x-1,stem_y,'.##. #Iw# .##.')


def dance(a,state,i):
    a.colors=a.colors|SILK
    state,i,k,x,y,m=motion(state,i)
    t=tick(state,i,k)
    arch=3.2
    tx,hx=-22,15
    ty=-19+round(sin(t+1.)*3)
    hy=-26+round(cos(t)*3)
    tilt=round(sin(t)*6)
    recoil=0
    opened=False
    if state=='attack':
        # The fabric contracts before the lead bearer lunges. The delayed
        # reversal of the rear pole sends a travelling wave down the back.
        track=lambda values: pose(k,values)
        ty=track([-19,-22,-25,-25,-19,-18,-20,-23,-20,-17,-17,-18])
        hx=track([15,12,10,8,12,20,19,17,16,14,13,15])
        hy=track([-24,-23,-26,-30,-28,-17,-18,-20,-25,-27,-26,-24])
        tilt=track([6,10,0,-9,-7,6,10,4,-4,-6,0,5])
        recoil=track([0,0,1,1,-1,4,5,3,2,0,-1,0])
        arch=track([4,5,6,4,4,2,3,3,5,4,4,4])
        opened=3.5<=k<=7.5
        t=k*.51
    elif state=='walk': hy-=1; arch=3.85
    elif state=='victory': hy=-28-i; tilt=-8; opened=True
    elif state=='death':
        ty=-20+4*i
        hy=-24+4*i
        arch=max(0,4-i)
        tilt=8+7*i
        hx-=i
    elif state=='hit': hy=-26+2*i; hx-=3; tilt=10
    elif state=='block': hy=-20+i; hx-=i; tilt=16
    def level(u):
        p=(u-tx)/(hx-tx)
        v=ty*(1.-p)+hy*p
        v+=arch*sin(p*tau*1.13+t)*sin(p*pi)
        return round(v)
    for j in range(3):
        phase=t+j*1.78
        fx=-19+j*16+round(j*recoil*.42)
        px=tx+6 if j==0 else (0 if j==1 else hx+2)
        fy=0
        if state=='victory': fy-=round((1+sin(phase))*1.5)
        if state=='death': fy=min(2,i)
        page(a,fx,fy,px,level(px),phase,state=='walk',round(1.1*sin(phase)))
    for u in range(tx+1,hx+1):
        for direction in (-1,1):
            a.line(u-1,level(u-1)+5*direction,u,level(u)+5*direction,'#',1)
    for u in range(tx,hx+1):
        v=level(u)
        size=4 if u<tx+3 else 5
        a.line(u,v-size,u,v+size,'#')
        a.line(u,v-size+1,u,v+size-1,'b')
        a.p(u,v-size+1,'c')
        a.p(u,v+1,'d')
        a.line(u,v+2,u,v+size-1,'g' if u%5==2 else 'W')
        if (u-tx)%6 in (1,2,3):
            h=2 if (u-tx)%6==2 else 1
            a.line(u,v-size+1,u,v-size-h,'#')
            a.line(u,v-size+1,u,v-size-h+1,'O')
    for u in range(tx+6,hx-7,9):
        a.stamp(u-2,level(u)-3,'..Y.. .gOg. YOOOY .gOg. ..Y..')
    pivot(a,tx,ty,FAN,8,6,round(12*sin(t+.4)))
    def neck(dx,dy): return hx+dx,hy+dy
    pivot(a,*neck(-2,2),JAW,0,0,tilt+14*int(opened))
    if opened:
        a.line(hx+1,hy+3,hx+7,hy+5,'R',1)
        a.line(hx+3,hy+3,hx+6,hy+4,'f')
        a.p(hx+2,hy+3,'I')
    pivot(a,hx,hy,HEAD,11,11,tilt)
    pivot(a,*neck(-2,-8),ANTLER,8,6,tilt+4)
    if state!='death' and not opened:
        by=hy+9
        bx=hx+8+round(sin(t))
        rod(a,(hx+7,hy+3),(bx,by),'P')
        disc(a,bx,by,3,'#bby')
        a.stamp(bx-1,by-1,'.y. yYy .y.')


ARTISTS=[gong,plate,parasol,puppet,koi,dance]
CROPS=[(1,-13),(0,-15),(0,-16),(2,-15),(6,-24),(14,-24)]


BUBBLE='...TTTTT... ..T4444VT.. .T4I4VVVVT. T4I4VVUVVVT T44VVUUVVVT TVVVUUUUTTT TVVUUUUTVVT TVUUUUTT4VT .TVTTTT4VT. ..TVVVVVT.. ...TTTTT...'
PEARL='....#.... ...#y#... ..#gOg#.. .#ggIgg#. #yOIIIgy# .#goIog#. ..#oog#.. ...#g#... ....#....'
CLAW='..##....##.. .#gy#..#yg#. #gyg####gyg# #ggNNggNNgg# .#NNyNNyNN#. .#NIIggIIN#. ..#ggNNgg#.. ...#NyyN#... ....####....'


def effects(atlas):
    # 0..3 turning saucer, 4/5 puppets, 6/7 water, 8 star, 9 mask, 10..12 petals.
    for i in range(13):
        a=Pose(0,0)
        a.colors=a.colors|SILK
        a.base=28
        if i<4:
            pivot(a,0,0,CHINA,6,3,(0,-19,0,19)[i])
            a.p(i*2-3,-1,'4')
            a.p(3-i*2,0,'3')
        elif i<6:
            a.stamp(-10,-6,HUNT,mirror=i==5)
        elif i<8:
            a.stamp(-5,-5,BUBBLE,dict(T='2',V='3',U='2') if i==6 else dict(T='j',U='v'))
            if i==7:
                a.line(-2,0,2,0,'j',1)
                a.line(0,-2,0,2,'j',1)
                a.line(-2,0,2,0,'5')
                a.line(0,-2,0,2,'5')
        elif i==8: a.stamp(-4,-4,PEARL)
        elif i==9: a.stamp(-6,-4,CLAW)
        elif i==10: a.stamp(-2,-2,'..ZZ .ZIf ZffF RF..')
        elif i==11: a.stamp(-2,-1,'fZ... .ZIff ..fFR')
        elif i==12: a.stamp(-1,-2,'.Z. .f. Zf. FR.')
        img=a.im.crop((22,18,42,38))
        assert a.im.getbbox()==tuple(c+o for c,o in zip(img.getbbox(),(22,18,22,18)))
        assert not a.overflow,(i,a.overflow)
        atlas.paste(img,(320+i*20,atlas.height-20))


if __name__=='__main__':
    render('revel',ARTISTS,CROPS,effects)
