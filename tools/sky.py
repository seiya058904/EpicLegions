"""The Cloud Court. Hand-authored native cels and keyed weapon arcs."""
from math import sin, cos, pi, tau, sqrt
from auxiliaries import Pose, boot, pennon, render
from steam import motion, pose
from units import eyes


def circle(a,x,y,r,col):
    for j in range(-r,r+1):
        w=int(sqrt((r+.28)**2-j*j))
        a.line(x-w,y+j,x+w,y+j,col)


def rod(a,start,end,c,r=0):
    for shade,w in [('#',r+1),(c,r)]:
        a.line(*start,*end,shade,w)


def tick(state,i,k):
    if state=='idle': return i*tau/6
    if state=='walk': return i*tau/8
    if state=='attack': return k*.8
    return (i+.5)*1.35


HOOD="""
....#######...
..##WWiWWWW#..
.#LWiWWWWWLL#.
#LWiWW#######.
#LWWL#NNNNNNN#
#MLL#NNNNNNNN#
#MLL#NNNNNNNN#
.#LL#NNNNNNNN#
.#LLW#######..
..#LWWWWWWL#..
...########...
"""
STAR='..y.. .ygy. ygygy .ygy. .y.y.'
PAW='.##. #iW# #WL# .##.'


def mouse(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=tick(state,i,k)
    atk=state=='attack'
    fall=state=='death' and i>=2
    lift=round(sin(wave)*2)
    if atk:
        y=pose(k,[0,1,1,2,1,1,1,0,-1,0,0,0])
    if fall:
        x,y=-2,5
    else: boot(a,x,y,state,i)
    # The little naked tail curls independently of the long silk pennant.
    tail=[(-3,-4),(-7,-4),(-10,-7),(-13,-8+lift),(-16,-7+lift),(-17,-5+lift)]
    if fall: tail=[(-3,-4),(-9,-6),(-13,-4),(-16,-5)]
    for col,w in [('#',1),('F',0)]:
        a.path(x,y,tail,col,w)
    a.stamp(x-8,y-10,'..########... .#cccbdbbb#.. .#cbbgbbdb#.. .#bbbybbbd#.. #dbbbybbbd#.. #dgghgghgg#.. #ggh######... ###..........')
    if state=='walk' or atk:
        pennon(a,x-5,y-9,wave,7,'W')
    hx=x+(2 if atk and 4<k<8 else 0)
    a.stamp(hx-6,y-18,HOOD)
    a.stamp(hx-10,y-19,'..#####.. .#iWWWW#. #iWFFFWW# #WFRRRF# #WFRRRFW# #WFRRFWW# .#LWWWW#. ..#LLL#.. ...###...')
    a.stamp(hx-6,y-10,'.##########. #WWWWWWWWLL# #LLLMMMLggh# .######hyg#. .......###..')
    eyes(a,hx+1,y-13,m,4)
    grip=(x+6,y-8)
    if state=='victory': grip=x+8,y-11
    angle=-82+round(4*cos(wave))
    if state=='walk': angle=-69+lift*2
    elif atk:
        angle=pose(k,[-82,-95,-103,-92,-61,-24,-16,-32,-55,-72,-81,-83])
        grip=(x+pose(k,[6,6,5,5,7,8,8,7,6,6,6,6]),y-8)
    elif state=='hit': angle=-62+5*i
    elif state=='death': angle=[-60,-28,-14,-9,-7][i]
    elif state=='victory': angle=-64+lift*3
    elif state=='block': angle=-54+lift*2
    length=min(27,round(15/max(.1,cos(angle*pi/180)))) if angle>-62 else 27
    tip=a.arc(*grip,angle,length)
    base=a.arc(*grip,angle,-7 if grip[1]<-5 else -3)
    rod(a,base,tip,'P')
    a.stamp(tip[0]-2,tip[1]-3,'..#.. .#y#. #yyg# #ggh# .#g#. ..#..')
    # Two split tails drag, then fold upwards as the pole sweeps down.
    fx,fy=a.arc(*grip,angle,length-3)
    if fall:
        fy=-7
    tipover=max(0,min(1,(angle+64)/35))
    def seam(j):
        rise=round(10*tipover+tipover*j*.28) if not fall else 0
        return fy+round(sin(j*.31+wave)*1.32)-rise
    for j in range(24):
        u=fx-j-1
        v=seam(j)
        if j>13:
            for strip in [0,1]:
                if strip and j>19: continue
                w=v+strip*5+int(j>17)
                a.line(u,w,u,w+2,'#')
                if j<23: a.p(u,w+1,'g' if j in (18,22) else 'b')
        else:
            for l,c in enumerate('#ygbbbbbdg#' if not fall else '#gbbbdg#'):
                a.p(u,v+l,c)
    a.stamp(fx-10,seam(7)+(2 if not fall else 1),STAR)
    if not fall:
        end=seam(0)+9
        if end<fy: a.line(fx,fy,fx,end,'g')
        for q in (seam(0)+1,end):
            a.p(fx,q,'g')
    a.stamp(grip[0]-2,grip[1]-2,PAW)


def snowball(a,x,y,r,turn):
    circle(a,x,y,r,'#')
    circle(a,x,y,r-1,'3')
    circle(a,x,y-1,max(1,r-2),'5')
    if r>=5:
        for deg in range(0,360,60):
            a.line(x,y,*a.arc(x,y,deg+turn,r-3),'2')
    a.p(x-1,y-r+2,'5')


def ermine(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=tick(state,i,k)
    atk=state=='attack'
    eager=state=='victory'
    rise=round(2*sin(wave))
    if atk:
        x=pose(k,[-2,-3,-3,-2,1,3,4,3,2,0,0,0])
        y=pose(k,[0,1,2,2,1,-1,-2,-1,0,1,1,0])
    if state=='death': y=min(3,y)
    curve=[(-4,-5),(-9,-6),(-14,-8),(-16,-11),(-15,-14+rise),(-12,-16+rise)]
    if state=='walk' or (atk and k>4):
        curve=[(-4,-6),(-10,-7),(-15,-9),(-19,-9+rise),(-21,-8+rise)]
    if state=='death': curve=[(-4,-6),(-10,-5),(-14,-6),(-16,-9-i)]
    for col,w in [('#',4),('M',3),('W',2)]:
        a.path(x,y,curve,col,w)
    u,v=curve[-1]
    a.stamp(x+u-3,y+v-3,'..####. .#SSBB# #MSSBB# #WMSBB# #WWMSB# .#WWB#. ..##...')
    for j in range(2):
        stride=round(4*cos(wave+j*pi)) if state=='walk' else 0
        hop=round(-3*max(0,sin(wave+j*pi))) if state=='walk' else 0
        z=min(y,0) if eager else 0
        a.line(x+j*5-4,y-5,x+j*6-5+stride,z+hop-2,'#',2)
        a.stamp(x+j*6-7+stride,z+hop-4,'.###. #LWW# #WWWW# #MLLL# .####.')
    a.stamp(x-8,y-12,'....#######... ...#WiiWWWL#.. ..#WiWWWWWW#.. .#Wcccccccb#.. #WLcbbWbbbd#.. #LLbbWWWbbd#.. #MLbccWbbbd#.. .#MLbbbbbd#... ..#MLWWWLL#... ...#######....')
    hx=x+(3 if not eager else 0)
    hy=y-(18 if eager else 15)
    if atk: hy+=pose(k,[0,1,2,3,3,0,-1,-1,0,0,0,0])
    a.stamp(hx-6,hy-2,HOOD)
    a.stamp(hx-6,hy-2,'.####. #WiWW# #WFFW# #LRWW# .#WL#.')
    eyes(a,hx+1,hy+3,m,3)
    a.stamp(hx-8,hy+7,'..####....##. .#iWWW####WW# #iWiWWWWWWWW# .#WWWWWWLLL#. ..#########..')
    bx=x+12
    r=6
    if atk:
        bx=pose(k,[11,10,10,10,13,17,20,19,16,14,12,12])
        r=pose(k,[5,5,6,6,6,0,0,0,0,3,4,5])
    if r>=3 and state not in ['death','hit','victory']:
        snowball(a,bx,-r,r,round(wave*31))
    for j in range(2):
        start=(x+2,y-7-j)
        end=(x+7+j*3,y-10)
        if atk:
            end=(x+pose(k,[6,6,6,6,8,11,10,8,6,5,6,6])+j*2,y+pose(k,[-9,-9,-9,-8,-8,-10,-10,-8,-6,-8,-9,-9])-j)
        if eager or state=='hit': end=(x-6+13*j,y-12-rise)
        if state=='death': end=(x+6+j*2,y-6)
        rod(a,start,end,'L',1)
        a.stamp(end[0]-2,end[1]-2,PAW)


RAM_BODY="""
......###############.....
.....#WiiWWWWWiiiiiWW#....
...##WiiWWWWWWWWWWWWWL##..
..#WiiWWWWWWWWWWWWWWWLLL#.
.#WiWWWWWWWWWWWWWWWWWWLL#.
.#WWWWWWWWWWWWWWWWWWWWLL#.
#WWWWWWWLLLLWWLLLLWWLLLLL#
#WLWWWWLLLLLLLLLLLLLLLLMM#
.#LLWWLLLLLLMLLLLLLLMMML#.
..#LLLLLLLLMMLLMLLMMMLL#..
...##MMMMMM###MMMMMLS##...
.....######...#######.....
"""
RAM_HEAD="""
....#######...
..##WWiWWWL#..
.#WiWWWWWWWW#.
#iWWWWWWWWWWL#
#WWWWWWWWWWLL#
#WWWWWWWWWWML#
#LLWWWWWWWWML#
#MLLWWWWWW#####
.#MLLWWWW#LSSk#
..#MLLWLL#Mkk##
...##MMLLL###.
.....######...
"""
HORN="""
...######...
..#yyyygg#..
.#yygggghg#.
#ygghhh#hg#.
#ygh#rrr#hh#
#gg#rgggh#h#
#gg#hygg#h#.
#hggh#hhh#..
.#hggygh#...
..##hgh#....
....###.....
"""
HELM="""
...#######..
..#LLWWWWL#.
.#MLWWWWWWL#
#SMLWWW#####
#SMMLL#NNNN#
#SMMM#NNNNN#
#SMM#NNNNNN#
.#SLL#NNNNN#
..###LYg####
.....###....
"""


def wing(a,x,y,angle,span,color):
    for pass_n in (0,1):
        for j in range(3,-1,-1):
            theta=angle-j*14
            end=a.arc(x,y,theta,span-j*2)
            if not pass_n:
                a.line(x,y,*end,'#',3)
                continue
            a.line(x,y,*end,color[0],2)
            a.line(x,y,*end,color[1],1)
            a.line(x-1,y-1,end[0],end[1]-1,color[2])
            a.line(x,y,*a.arc(x,y,theta,span//3),color[0],1)
    a.stamp(x-4,y-2,'.###. #WWW# #WLL# .##..',dict(W=color[2],L=color[0]))


def ram(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=tick(state,i,k)
    atk=state=='attack'
    fall=state=='death'
    if atk:
        x=pose(k,[0,0,-2,-1,1,2,2,1,1,0,-1,0])
        y=pose(k,[0,2,3,0,-1,2,3,2,-1,-1,0,0])
    if fall: y=min(y,3)
    if state=='walk': y=round(-1+1.45*sin(wave*2+.25))
    for n in range(4):
        front=n%2
        step=wave+(n//2)*pi+front*1.18
        lateral=round(4*cos(step)) if state=='walk' else 0
        lift=round(3*max(0,sin(step))) if state=='walk' else 0
        if atk and (2<k<5 or 7<k<10): lift,lateral=2,(-3 if not front else 2)
        xx=x-10+front*15+(n//2)*4
        u=xx+lateral
        v=min(0,y)-lift
        if state=='victory' and front: v-=4+i
        a.line(xx,y-7,u,v-2,'#',2)
        a.line(xx,y-7,u,v-2,'L' if n<2 else 'W',1)
        a.stamp(u-2,v-3,'####. #yg#. #ghh# .###.')
    a.stamp(x-17,y-12,'...####. .##WWWW# #WWWWLL# #LLWWLL# .#LML##. ..###...')
    a.stamp(x-13,y-15,RAM_BODY)
    nod=0
    if atk: nod=pose(k,[0,1,3,2,1,5,5,3,-1,0,0,0])
    elif fall: nod=i
    elif state=='victory': nod=-3
    hx,hy=x+6,y-18+nod
    a.stamp(hx+3,hy-4,HORN)
    a.stamp(hx,hy,RAM_HEAD)
    if m in ['sleep','happy'] or nod>=4: a.stamp(hx+7,hy+5,'#..# .##.')
    else: a.stamp(hx+7,hy+4,'##. ### .##')
    pen=round(2*sin(wave))
    a.stamp(x-7,y-15,'############.. #ghhhgggghhh#. #gbccccbbbg#. #gbcbbbbbdb#. #gbbbybbbdb#. #gbbgygbbdb#. #gbbbybbbdb#. #gbbbbbdddgh# .#gggbdggg#. ....#gg#.... .....##.....')
    theta=180+pen*3
    if atk: theta=pose(k,[186,182,176,204,235,221,197,180,210,198,193,182])
    if state=='victory': theta=226+i*5
    if fall: theta=162+i*2
    wing(a,x-6,y-12,theta+7,16 if atk or state=='victory' else 14,'MLW')
    # The rider lags the mount by one movement on landing.
    rx=x-1+(1 if nod>=2 else 0)
    ry=y-15+(max(0,nod-1)//2 if atk else 0)+(i*2 if fall else 0)
    pennon(a,rx-4,ry-6,wave,10)
    a.stamp(rx-5,ry-7,'..#######. .#accccbg# #bcbbbbbgh# #bbdbbdbgg# .#ddbbbgh# ..######..')
    a.stamp(rx-5,ry-14,HELM,dict(Y='y'))
    eyes(a,rx+1,ry-9,m,3)
    a.line(rx-2,ry-13,rx-2,ry-17,'#',1)
    a.line(rx-2,ry-13,rx-2,ry-17,'g')
    start=ry-17
    for j in range(1,10):
        v=start+round(1.18*sin(j*.58+wave))
        a.line(rx-2-j,v,rx-2-j,v+3,'#')
        a.p(rx-2-j,v+1,'y')
        a.p(rx-2-j,v+2,'g')
    a.stamp(hx-3,hy-4,HORN)
    a.stamp(rx+2,ry-4,PAW)


def scissors(a,x,y,angle,spread):
    # Both blades pivot on a shared pin. The handle follows its opposite blade.
    for s in (-1,1):
        t=angle+s*spread
        end=a.arc(x,y,t,12)
        u,v=a.arc(x,y,t,-4)
        u,v=a.arc(u,v,angle+90,s*-3)
        rod(a,(x,y),(u,v),'h')
        a.stamp(u-3,v-3,'..###.. .#iyg#. #yg.hg# #g#.#g# #gh.#g# .#ggh#. ..###..')
        rod(a,(x,y),end,'g',1)
        a.line(x,y,end[0],end[1]-1,'y')
        a.p(*a.arc(x,y,t,13),'#')
    a.stamp(x-2,y-2,'.###. #yyg# #grg# #ggh# .###.')


def tailor(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=tick(state,i,k)
    atk=state=='attack'
    if atk: y=pose(k,[0,0,1,1,-1,-1,1,2,0,0,0,0])
    if state=='death': y=min(2,y)
    boot(a,x,y,state,i)
    pennon(a,x-2,y-9,wave,12)
    a.stamp(x-14,y-15,'..######.. .#yyyggg#. #yWWWWyyg# .#hhhhhh#. ..#ACREA#. ..#CRREC#. ..#CRRCA#. ..#CRECA#. ..#CEECA#. ..#CCEEA#. .#ghhhhh#. #yyyggggh# .########.')
    a.stamp(x-8,y-11,'...#########.. ..#ccbbgbbbb#. ..#bbbgybbbd#. .#cbbbybbbbd#. .#cbbgybbbbd#. #bcbbbbbbddd#. #bbbbbdddddh#. #yyyygggggh#. .#ggggh###... ..####.......')
    # Tape measure with short interval markings.
    a.line(x-3,y-10,x-6,y-2,'h',1)
    a.line(x-3,y-10,x-6,y-2,'y')
    for j in (2,5,8): a.p(x-3-round(j*.36),y-10+j,'h')
    hx=x+1
    hy=y-21
    if state=='death': hy+=i
    a.stamp(hx-9,hy,'.....######..... ...##cccbcb#.... ..#cabcccbbb#... .#cccbccbbbbb#.. #bbbbbdbbbbigg#. #bb###dbbiyyggh# .##..#biyg#####. ....#byyg#NNNNN# ....#yg#NNNNNNN# ....#g#NNNNNNNN# ....#h#NNNNNNNN# .....#WW#######. ......#WWWWLL#.. .......######...')
    a.stamp(hx-6,hy+1,STAR)
    eyes(a,hx,hy+9,m,4)
    cx,cy=x+10,y-9
    angle=-39+round(5*sin(wave))
    spread=12
    if atk:
        angle=pose(k,[-54,-46,-25,-17,-10,1,1,6,2,-37,-65,-54])
        spread=pose(k,[5,10,16,26,23,4,3,3,6,7,5,5])
        cy+=pose(k,[0,0,1,2,1,0,0,0,0,-1,-1,0])
        cx+=pose(k,[0,-1,-1,-2,0,3,2,2,1,-1,0,0])
    if state=='victory': angle=-89+6*i
    if state=='hit': angle=-15-8*i
    if state=='death': angle=-3*i; cy=-6
    if state=='walk': angle+=round(13*sin(wave))
    rod(a,(x+3,y-7),(cx-3,cy+1),'b',1)
    scissors(a,cx,cy,angle,spread)
    a.stamp(cx-6,cy,PAW)


def vane(a,x,y,angle):
    # Inverse mapping keeps the diagonal sail cloth watertight.
    theta=angle*pi/180
    u,v=cos(theta),sin(theta)
    for j in range(-12,13):
        for i in range(-12,13):
            p,q=abs(i*u+j*v),abs(j*u-i*v)
            length,depth=max(p,q),min(p,q)
            if length>11.45 or depth>(2.72 if length>=3.55 else .9): continue
            col='#'
            if 4.5<=length<10.54 and depth<=1.77:
                col='P' if 7.2<=length<8.1 or depth>1.3 else 'W'
            a.p(x+i,y+j,col)
    a.stamp(x-3,y-3,'..###.. .#yyy#. #yWWyg# #ygghg# #gghhh# .#ghh#. ..###..')


def mill(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=tick(state,i,k)
    fall=state=='death'
    atk=state=='attack'
    x=0
    y=round(sin(wave)*.55) if state=='walk' else 0
    shaft=2
    if atk:
        x=pose(k,[0,0,0,-1,0,-3,-4,-3,-1,1,1,0])
        y=pose(k,[0,0,0,1,0,-1,-1,0,1,0,0,0])
        shaft=pose(k,[3,5,7,9,12,9,5,4,3,2,1,2])
    elif state=='hit': x=-3+i
    elif fall: x,y=-2,i
    elif state=='victory': shaft,y=7,-i
    rotor=30+round(k*15*(1+k*.12)) if atk else 32+i*(21 if state=='walk' else 15)
    if state=='block': rotor+=5
    if state=='victory': rotor+=29
    a.stamp(x-16,y-21,'..###########################... ..#gppphhhhhhhhgppppppppppph#... ###hJJJJJJJhJJJhhJJJJJJJJJh##... #gyppttptpttptghhNNNNNNNNNh#.... #httttttttJtttghhNNNNNNNNNh#.... .#tppptptptpttghhNNNNNNNNNh#.... .#ttttttttttttghhNNNNNNNNNh#.... .#tpppppJpppptghhNNNNNNNNNh#.... .#tJJJJJJJJJJtghhNNNNNNNNNh#.... .#tpppppptptptghhNNNNNNNNNh#.... ###ghhhhghhhhhggggghhhghhhh###.. #yyyyygggyyyyyyyygyyyyyyygggh#.. #htttttttttttttttttttttttttth#.. .##JJJJJJJJJJJJJJJJJJJJJJJJ##... ..##########################....')
    # The driver stays in the protected open arch.
    a.stamp(x+1,y-20,HELM,dict(Y='y'))
    eyes(a,x+7,y-15,m,3)
    a.stamp(x-13,y-19,'######### #ggggggg# #gbbbbdg# #gbcccdg# #gbbybdg# #gbgygdg# #gbbybdg# #gbbbbbd# #ggg#ggg# #gg#.#gg# #g#...#g# ##.....##')
    end=x+12+shaft
    for j in range(10,12+shaft):
        u=x+j
        for dy,col in enumerate('#yght#'):
            a.p(u,y-13+dy,col if j%4 else ('#' if dy in [0,5] else 'r'))
    a.stamp(end-1,y-14,'.###. #ygg# #yg## #yhN# #ghN# #gh## #ghh# .###.')
    # Two differently sized wheels with independent brass caps.
    for z in (0,1):
        u=(-9 if not z else 8)+int(fall)*i*(2*z-1)
        r=6-z
        v=-r
        for w,c in [(r,'#'),(r-1,'S'),(r-2,'M')]:
            circle(a,u,v,w,c)
        for j in range(3):
            theta=i*(45 if state=='walk' else 5)+j*120
            a.line(u,v,*a.arc(u,v,theta,r-2),'L')
        circle(a,u,v,2,'#')
        a.p(u,v,'g')
    hy=y-21+(i*2 if fall else 0)
    for j in range(9):
        n=round(j*.7)
        a.line(x-10-n,hy+j-8,x+8+n,hy+j-8,'#',1)
    for j in range(8):
        n=round(j*.7)
        for u in range(-10-n,9+n):
            a.p(x+u,hy+j-8,'d' if j==3 or (u+n)%6==1 else ('c' if j in [0,4] else 'b'))
    a.line(x-16,hy,x+14,hy,'g')
    a.line(x-12,hy-8,x+9,hy-8,'y')
    rod(a,(x-5,hy-8),(x-5,hy-15),'h')
    pennon(a,x-6,hy-15,wave,13,'g')
    rod(a,(x+11,hy),(x+11,hy-9),'h',1)
    vane(a,x+11,hy-9,rotor)
    if fall:
        for n in range(3):
            dx,dy=a.arc(x-1,hy,210+n*56,4+i*5)
            a.stamp(dx-1,dy-2,'.##. #cb# #bd# .##.')


EMBER="""
....##.
..##yE#
.#yyyE#
#yyiig#
#oggyE#
#rroh#.
.####..
"""
EGG="""
....####....
...#Wyyg#...
..#iWWyyg#..
.#WWWWWggg#.
.#iWWWWWgy#.
#WWWWWWWyyg#
#WWWWiyyggy#
#WWyyyyyggh#
#yyyyyygggh#
#yyyygggghh#
.#ggggghhh#.
..#hhhhhh#..
...######...
"""


def bird(a,state,i):
    state,i,k,x,y,m=motion(state,i)
    wave=tick(state,i,k)
    if state=='block':
        a.stamp(-13,-6,'...###..####.....#####... ..#MSk##zrBB##..#MMSBk#.. .#Mkrkoogghkzk###SSMMkk#. #kkBooyghhkSB#BMkkooghBk# #MB#zkMSSMMSSkkSBhrrkBSk# .#######################.')
        a.stamp(-6,-15,EGG)
        if i>=1: a.stamp(-5,-11,'.........r #...r...r. .#.#g#.r.. ..#...#...')
        if i==2:
            a.stamp(-5,-22,'..#..##... .#g##yg#.. .#yyyg#### #gggoooggh #roogNNNN# #uoNNNyNN# #ooNNNyNN# .#ohNNNNhg .#yyggwoo#. ..#yyggg#.. ...####....',dict(w='W'))
            a.stamp(3,-18,'..##. ##yg# #ggh# .##..')
            a.stamp(-11,-15,'##..... #g#.... #yg#### .#ygggg .#yhorr ..####.')
        return
    atk=state=='attack'
    if atk:
        x=pose(k,[0,-2,-3,-4,-1,3,4,4,2,1,0,0])
        y=pose(k,[-5,-5,-6,-8,-10,-8,-7,-4,-3,-4,-5,-5])
        theta=pose(k,[205,192,175,204,245,223,190,160,149,166,186,210])
    elif state=='death':
        y=-7+i*2
        x=-i
        theta=201-12*i
    else:
        theta=198+round(41*sin(wave))
        y=-6+round(2.6*cos(wave+.6))
        x=round(sin(wave)*1.4)
    if state=='victory': theta=224+8*i; y=-9-i
    if state=='hit': theta=162+i*14; x=-3+i
    if state=='walk': x+=1; theta-=12
    for j in range(3):
        t=193-20*j+round(6*sin(wave+.8*j))
        fx,fy=a.arc(x-1,y-11,t,21-j)
        rod(a,(x-4,y-10),(fx,fy),'C')
        a.stamp(fx-4,fy-3,EMBER,mirror=True)
    # Opposite wing and talons.
    wing(a,x+5,y-12,theta-10,14,'ruy')
    for j in range(2):
        a.stamp(x-4+j*7,y-4,'.###. #gh#. #gyg# #g##. ##...')
    a.stamp(x-12,y-21,'........#######......... ......##gyyyggh##....... .....#goooooooogh##..... ....#goEECooEEEoooh#.... ...#googCooEEEEEoogh#... ..#hooEooEEEoEEoooogh#.. .#hCCEEoooooEoooogoogh#. .#CoEEEooooEoooogyyyyg#. #rCEEooEEoooEygyyyWWyy# #rCEoooooooEyyWWWWWWyy# #rCEEEoooggyWWWWWWWWyy# #rACCCgggyyWWWWWWWWWyg# #rAACgggyyWWiWWWWWWyyg# #rrAAgggyyWWWWWWWWyyyg# .#rCCgggyWWWyWWyyyyyg#. .#rrgggYYYYyyyyyyggg#.. ..#rgggyyyyyyyygggh#... ...##hggggggggghh##.... .....##hhhhhhhh##...... .......########........',dict(Y='y'))
    hx=x+1
    hy=y-26
    if atk: hy+=pose(k,[0,1,1,1,0,2,3,2,1,0,0,0])
    a.stamp(hx-3,hy-3,'##...##......... #g##.#y##....... #yyg##yyg#####.. .#ggg#gggoooog#. ..##gggoooooggh# ..#gggooooEoooh# ..#ggooooNNNNNN# ..#oooooNNNNNNN# ..#oEEooNNNNNNN# ..#oEEooNNNNNNN# ..#ooEooNNNNNNN# ...#oooooggggg#.')
    eyes(a,hx+7,hy+4,m,4)
    a.stamp(hx+11,hy+5,'..#####.. .#LMMM##. #MMSMMSB# #SSBBBBB# .#####BB# ......###')
    if atk and 4<k<8: a.stamp(hx+11,hy+10,'#rr###. #Eorgg# .##h##. ...#...')
    wing(a,x-1,y-12,theta,17,'ogy')
    a.stamp(x-7,y-17,'...###.... ..#gyg#... .#gyyygh#. #gyoooygg# #ygoegoyg# #gyoooygh# .#gggggh#. ..#ghgh#.. ..#y##g#.. ..#g##y#.. ...#..#...')
    a.stamp(x-5,y-15,'.###. #acb# #cbb# .#d#. ..#..')


ARTISTS=[mouse,ermine,ram,tailor,mill,bird]
CROPS=[(1,-13),(1,-10),(4,-19),(1,-13),(5,-16),(7,-25)]


# FX share the 20px portrait footer. Each graphic is inked at native size.
BOWKNOT="""
.##.......##.
#yg#.....#yg#
#ygg#####gyg#
#ygy#yyy#ggg#
#ygghgyghggg#
#gyg#####yggh
#gh#gh.hg#hg#
.##gh#.#hg##.
..#h#...#h#..
...#.....#...
"""
FEATHER="""
...........###..
.........##yyg#.
.......##Eyyyg#.
......#ooyygg#..
.....#ooyyggh#..
....#rgyyyh##...
....#ryyyho#....
...#ryyyh##.....
...#yyyh#.......
..#gygh#........
.#ygg##.........
.#g##...........
..#.............
"""
SMOKE="""
.............###...
...........##yyW#..
........###yyWW#...
.......#yyWWWW#....
.....##yWWWWWW###..
....#yWWWWWWWyyW#..
...#yWWWWWWWWWW#...
...#yWWWWWWW###....
...#WWWWWWWWWW#....
..#WLLWWWWLL##.....
.#WWWWLLL###.......
#WLLLL###..........
.#####.............
"""


def effects(atlas):
    for i in range(29):
        a=Pose(0,0)
        a.base=28
        if i<16:
            snowball(a,0,0,4+i//4,15*(i%4))
        elif i<20:
            k=i-16
            for j in range(4):
                a.stamp(-8+j*3,-3,'.###. #ygg# #PPpg #Pphg #phh# .###.')
                a.p(-7+j*3,k-2,'r')
            a.stamp(3,-3,'.###. #yPP# #ypyg #Ppyg #yph# .###.')
        elif i<22:
            a.stamp(-8,-6,FEATHER,mirror=i==21)
        elif i<24:
            a.stamp(-9,-6,SMOKE,mirror=i==23)
        elif i==24: a.stamp(-6,-5,BOWKNOT)
        elif i==25: a.stamp(-4,-4,'....#.... ...#y#... ..#yiy#.. .#yiiyg#. #yi###gg# .##...##.')
        elif i<28:
            a.stamp(-9,-9,SMOKE,dict(y='o',W='g',L='E'),mirror=i==27)
            a.stamp(-3,-3,EMBER)
        elif i==28:
            a.stamp(-9,-5,"""
.......####.......
......#Wyyg#......
###..#WWyygg#..###
#yy###Wyyogg###yy#
.#Wyg#yyooog#gyW#.
..#yy#yooroG#yy#..
..##gg#ooor#gg##..
....###hhhh###....
.......####.......
""",dict(G='g'))
        img=a.im.crop((22,18,42,38))
        assert a.im.getbbox()==tuple(c+o for c,o in zip(img.getbbox(),(22,18,22,18)))
        assert not a.overflow,(i,a.overflow)
        atlas.paste(img,(320+i*20,atlas.height-20))
    # Every graphic above uses a 20x20 cell including transparent padding.


if __name__=='__main__':
    render('sky',ARTISTS,CROPS,effects)
