"""Star railway bosses, drawn one pixel per cell. No external source art."""
from math import cos, sin, radians
from auxiliaries import stance
from units import eyes

GLASS = {'n':(52,47,94),'m':(118,48,108),'q':(228,67,130),
         'w':(255,149,166),'l':(42,148,185),'s':(89,230,218),
         'I':(255,241,217),'K':(248,185,160)}
STEP = [(0,0),(-2,0),(-3,0),(-3,-1),(-1,-3),(2,-4),(3,-2),(2,0)]
GLAZING = """
.............#####.
..........###Iyyyg#
........##ygwwqqsg#
......##ygwqqq#ssg#
.....#ygwqqqq#sslg#
....#ygwqqqm#ssslg#
...#ygqqqm#sg#sllh#
..#ygqqm#ssgyi#lh#.
..#gqm#s##yyygg##..
.#gm#sssssgygmlg#..
.#hsssssll#gmqh#...
.#gssll###qmgh#....
.#ll###qwwgh##.....
#ggggggghh##.......
##########.........
"""
UNDER = """
..###########....
.#ygssssllmgg##..
.#gllssss#qqgyg#.
..#gg##ll#wwghg#.
...##gqq####hgh#.
.....##ggggghh#..
.......#######...
"""
EGG = """
..#######..........####..
.#Igwygyg##......##yygy#.
.#Iws#wwwyg#....#yqwwgyg#
#Iws#s#qqwyg#..#yqwq#sgg#
#ys#sss#qqqygggyqqq#sssg#
#ys#ssl#qqqm#y#mqq#ssllg#
#yg#lllmqqm#yyy#mm#lllmg#
#ygm###mm##yyiyy####mmqh#
.gqqqmm##yyyiiiiyyy#qqgh#
.#gqmm#yyiiiiiiiyyy#qggh#
.#gqlsss#yyyiyy#sssl#gh#.
..#gsssssl#yyy#ssssllg#..
..#glssslml#y#lssllmgh#..
...#ggllmqqg#gqmlmggg#...
....##gmmqmg#gmqmmg##....
......##gggg#gggg##......
........##gg#gg##........
..........##g##..........
............#............
"""
MOTH = """
......######.....
....##IIIIII##...
...#IIIIIIIIII#..
..#IIIII#######..
..#III##NNNNNNN#.
.#KII#NNNNNNNNNN#
.#KIINNNNNNNNNNN#
.#KK#NNNNNNNNNNN#
..#K#NNNNNNNNNNN#
..###NNNNNNNNNN#.
.#IIIK##NNNNN##..
#IIIIIII#####II#.
#KIIIIIIIIIIIII#.
.#KKIIIKKIIIIK#..
..##KKK##KKKK#...
....###..####....
"""
STAR = "...#... ..#y#.. .#yyg#. #yyiyg# .#yyg#. ..#g#.. ...#..."


def wing(a,x,y,width,lift,back=False):
    # Vary the span and leading edge as it hinges, so the leaded panes stay crisp.
    tone={'y':'h','g':'m','I':'w','s':'l','l':'n','q':'m','w':'q'} if back else {}
    for j,row in enumerate(GLAZING.split()):
        for dx in range(width):
            ix=dx*18//(width-1)
            c=row[ix]
            dy=(j-14)+round(lift*(1-ix/18))
            if c!='.': a.p(x+dx-width+1,y+dy,tone.get(c,c))
    a.stamp(x-16,y-1+round(lift*.2),UNDER,tone)


def moth(a,state,i):
    a.colors=a.colors|GLASS
    x,y,m=stance(state,i)
    inset=0
    attack=state=='attack'
    if state=='charge':
        # charge slots bridge the shutter opening, then carry the trailing veil
        attack=True
        inset=i+1
        state,i='attack',4 if inset<5 else 6+inset-5
        x,y,m=stance(state,i)
    wave=i
    y+=-5
    span=18
    slope=0
    if state=='walk':
        x+=2
        y+=(0,-1,-2,-2,-1,0,1,1)[i]
        span=(17,12,9,14,19,22,22,20)[i]
        slope=(-2,-4,-5,-4,-1,2,4,2)[i]
    elif state=='idle':
        span=(19,16,14,15,17,19)[i]
        slope=(0,-1,-2,-2,-1,0)[i]
    elif attack:
        span=(19,16,13,11,9,24,24,21,16,13,15,18)[i]
        y+=(0,-1,-3,-5,-6,-4,-1,0,1,1,0,0)[i]
        slope=(0,-2,-3,-4,-5,-4,0,2,3,0,-1,0)[i]
        if 1<=inset<=4:
            span=9+3*inset
            x+=inset
    elif state=='death':
        span=18-i*2
        slope=i*3
        y+=i
    elif state=='victory': slope=-3+i
    fold=attack and 2<=i<=4 and inset<4
    if attack and i in (4,5,6):
        wing(a,x+8,y-17,16,slope-5,True)
    else:
        wing(a,x+2,y-18,max(10,span-4),slope-1,True)
    for n in range(2):
        z=-4+7*n
        lift=(i+n)%3
        a.stamp(x+z-2,y-6+lift,".###. #mqq# #mgh# #yyg# #ygg# .###.")
    for j in range(19):
        dy=round(2*sin((j+wave*2)*.24)*j/18)-round(j*.28)
        if state=='death': dy+=i*j//23
        for v,c in enumerate('#mqqqwIK#' if j<13 else '#qqwIK#'):
            if v>19-j+1: break
            a.p(x-j,y-11+v+dy,c)
    a.stamp(x-7,y-13,'...########.. ..#wwqqqqqq#. ..#qqqqqqqm#. .#qwqmlmmmq#. .#qqmiigmqq#. #qqqmyygmqqq# #IwwmgggmwwI# #KII######IK# .###......##.')
    wing(a,x,y-16,span,slope)
    a.stamp(x-4,y-21,'..####.. .#Iyyg#. #yg##hg# #g#ss#g# #g#ll#h# .#g##h#. ..#gh#.. ...##... ...#g#.. ..#yyg#. ...##...')
    hx=x+6+(1 if state=='walk' else 0)
    hy=y-26+(i//2 if state=='death' else 0)
    for j in (0,1):
        ax=hx+j*4-3
        drop=(2 if state=='hit' else 0)+wave%2
        curl=[(0,4),(0,-1),(-2,-4),(-5,-7+drop),(-8,-7+drop),(-9,-6+drop),(-8,-5+drop)] if not j else [(0,3),(-1,-2),(-4,-7+drop),(-7,-9+drop),(-10,-9+drop)]
        a.path(ax,hy,curl,'#',1)
        a.path(ax,hy,curl,'I')
        a.p(ax+curl[-1][0],hy+curl[-1][1],'y')
    a.stamp(hx-8,hy,MOTH)
    eyes(a,hx,hy+6,m,5)
    if fold or state=='block':
        a.stamp(x-7,y-17+(1 if inset else 0),EGG)
    elif attack and i in (5,6,7):
        a.stamp(x+8,y-15,'..###.. .#qyy#. #qyyyh# .#yhg#. ..###..')
        a.stamp(x+15+(i-5)*2,y-18,STAR)

CAT = """
....##.......##...
...#ug#.....#yg#..
...#upg#####yog#..
..#puuupPPppuhh#..
..#pPuupppgppphh#.
.#pPp########ppph#
.#pp#NNNNNNNN#phh#
.#p#NNNNNNNNNN#hh#
.#pNNNNNNNNNNNN#h#
.#hNNNNNNNNNNNN#h#
..#NNNNNNNNNNNN#h#
.##h#NNNNNNNNN#hg#
#gyyyyyyyyygggggg#
#hhhhhhhhhhhhhhhh#
.################.
"""
KILN = """
....##############....
..##MLLLLLLLLLLLLM##..
.#MLMSSSSSSSSSSSSMMM#.
#MLMS############SSLh#
#LM#rhyg#uhh#fghr#MMh#
#MS#oPyg#uyo#uouo#MSh#
#MS#uyyy#yyy#yyyh#SSB#
#SS#ygyy#ygy#ggyg#BSB#
#SB###############BBB#
#SSMLLMMMSMSMSMSMSSBB#
.#ShhggggggggggghhBB#.
..#SBNNBBBBBBBBNNSB#..
...################...
"""
GEAR = "...###... .##ygy##. .#ggggg#. #yg###gy# #yg#S#gg# #gg###gh# .#ghghh#. .##hhh##. ...###..."
SMOKESTACK = """.########. #gyyyyygg# #hggggghh# .########. ..#LMSB#.. ..#LMSB#.. ..#LMSB#.. ..#LMSB#.. .#gyyygg#. #hggggggh# #SMLMMSSB# #SSMMSSSB# .########."""


def hammer(a,x,y,ex,ey,tx,ty,angle,hot,far=False):
    # Rigid arms with two moving pivots and a single blow face.
    for color,size in [('#',3),('h',2),('g' if not far else 'M',1)]:
        a.path(x,y,[(0,0),(ex-x,ey-y),(tx-x,ty-y)],color,size)
    a.stamp(ex-4,ey-4,GEAR,{'g':'M','y':'L','h':'S'} if far else {})
    co,si=cos(radians(angle)),sin(radians(angle))
    for j in range(-9,10):
        for i in range(-9,10):
            u=round(co*i+si*j)
            v=round(-si*i+co*j)
            if abs(u)>6 or abs(v)>5 or abs(u)+abs(v)>9: continue
            c='#'
            if abs(u)<6 and abs(v)<5 and abs(u)+abs(v)<9:
                c='M' if v<0 else 'S'
                if v==-4: c='L'
                if u in (-5,5): c='L' if v<0 else 'M'
                if v in (-1,0,1):
                    c='i' if hot and v==-1 else ('y' if hot or v==-1 else 'g')
                    if u in (5,-5): c='h'
                if v in (-2,2): c='B'
            a.p(tx+i,ty+j,c)


def smith(a,state,i):
    x,y,m=stance(state,i)
    follow=state=='charge'
    if follow:
        arc=i
        state,i='attack', (4,4,4,4,4,5,5,5)[i]
        x,y,m=stance(state,i)
        x-=1
    attack=state=='attack'
    hit=attack and i in (5,6)
    if attack:
        y=(1,0,-1,-2,-3,3,2,0,-2,-1,0,0)[i]
    if state=='death': y+=i
    tx,ty,angle=(17,-10,-18)
    ex,ey=(13,-17)
    if attack:
        tx=(17,20,16,9,0,24,23,21,20,18,17,17)[i]
        ty=(-13,-20,-29,-36,-39,-5,-6,-11,-17,-15,-12,-10)[i]
        angle=(-15,-48,-80,-125,-155,0,3,10,24,2,-12,-19)[i]
        ex=(13,13,15,16,14,16,16,14,13,12,13,13)[i]
        ey=(-18,-19,-22,-25,-26,-13,-15,-18,-20,-18,-17,-17)[i]
        if follow:
            tx=(2,7,12,16,20,22,23,24)[arc]
            ty=(-39,-39,-37,-34,-30,-23,-15,-9)[arc]
            ex=(14,15,16,17,17,17,16,16)[arc]
            ey=(-26,-26,-25,-24,-22,-19,-16,-14)[arc]
            angle=(-150,-135,-119,-102,-82,-61,-38,-22)[arc]
            x=arc//2-2
            y=-3+round(arc*arc*.11)
            hit=arc>5
    elif state=='walk':
        ty+=STEP[i][1]
        tx+=STEP[i][0]
    elif state=='hit': ty,angle=-15+i,-37
    elif state=='victory': ty,angle,ey=-26-i*2,-94,-19
    elif state=='death': ty,angle=-7,9
    else: ty+=y
    # Alternating boots support the press even when the upper block recoils.
    for j in range(2):
        ox,oy=STEP[(i+j*4)%8] if state=='walk' else (0,0)
        ux=(13 if hit else 10)*(j*2-1)+ox
        uy=oy+min(0,y) if state=='victory' else oy
        a.line(x+7*(j*2-1),y-8,ux,uy-4,'#',4)
        a.line(x+7*(j*2-1),y-8,ux,uy-4,'S',2)
        a.stamp(ux-5,uy-7,'...#######... ..#MLLLLM#... .#MLMSSMMS#.. #LMMSSSSBBS#. #MS#gyyyygh#. #SS#gggggghh# #BB#hhhhhhrh# .###########.')
    bx,by=x-10,y-10
    hammer(a,bx,by,bx-5,by-6,bx-10+int(hit)*4,-9 if not hit else -15,21 if not hit else 41,False,True)
    a.stamp(x-16,y-28,SMOKESTACK)
    for k in range(3):
        height=(i*2+k*5)%14
        a.stamp(x-12-height//2+(k%2),y-28-height,
                ('LLI. LIIW .WW.' if height<9 else 'LL .I'), {'I':'W'})
    a.stamp(x-11,y-17,KILN)
    a.stamp(x-5,y-14,GEAR,{'g':'o','h':'u','y':'y'} if hit else {})
    hx=x-5+(2 if hit else 0)
    hy=y-27+(1 if attack and i<4 else 0)
    a.stamp(hx,hy,CAT)
    eyes(a,hx+7,hy+8,m,5)
    # Fold the arm in front of the chassis, then let it extend past the boots.
    hammer(a,x+7,y-13,ex,ey,tx,ty,angle,hit)

STAR_CLOTH = {'d':(52,43,111),'b':(68,68,171),'c':(100,113,217),
              'a':(145,182,246),'x':(255,251,220),'z':(230,188,192),
              'U':(237,103,69),'Y':(255,245,176)}
DEER = """
....########........
...#xxxxxxxx##......
..#xxxx####xxx#.....
.#xxx##NNNN##xx###..
#zxx#NNNNNNNN#xxxx##
#zzx#NNNNNNNNxxxxxN#
.#zzx#NNNNNN#xxxxN#.
..#zzx######xxx###..
..#Mzzzzzzzz###.....
...#Szzzz###........
....#######.........
"""
ORB = """
.....######......
....#44iiii#.....
...#43333ii3#..##
..#433333332#yyg#
..#3333322yyygg#.
.#2222yyygggh##..
#ygiyggghh11#....
#gggh#21111#.....
.####.#####......
"""


def crown(a,x,y,flare,tilt,pulse):
    # Branch lengths are independent of the neck. The planet keeps floating.
    bg,lit,trim=('g','i','y') if flare else ('h','y','g')
    for side in (-1,1):
        for path in [[(0,0),(3,-2),(9,-4),(13,-8),(14,-11)],
                     [(8,-4),(10,-8),(10,-11),(8,-14)],
                     [(10,-5),(14,-5),(17,-7)]]:
            twig=[(u*side+round(v*tilt),v+round(u*tilt*.38)*side) for u,v in path]
            a.path(x,y,twig,'#',1)
            a.path(x,y,twig,trim)
            a.path(x,y+1,twig[:-1],bg)
            a.path(x,y+2,twig[:2],'#')
            a.p(x+twig[-1][0],y+twig[-1][1],lit)
    a.stamp(x-8-round(tilt*8),y-14+pulse,ORB,
            {'3':'y','2':'g','4':'i','1':'h','g':'2','y':'4'} if flare else {})


def astral(a,state,i):
    a.colors=a.colors|STAR_CLOTH
    x,y,m=stance(state,i)
    wave=i
    arc=i if state=='charge' else -1
    if arc>=0:
        state,i='attack', [3,4,4,5,5,6,7,8][arc]
        x,y,m=stance(state,i)
    attack=state=='attack'
    fall=state=='death'
    leap=0
    lean=0
    bow=0
    if attack:
        leap=(0,3,6,9,10,0,0,3,5,3,1,0)[i]
        lean=(0,-1,-2,-4,-5,2,3,0,-2,-1,0,0)[i]
        bow=(1,0,-1,-2,-3,8,7,4,0,0,1,0)[i]
        if arc>=0:
            leap=(4,7,8,6,3,0,1,1)[arc]
            lean=(0,-1,-2,-1,0,1,2,1)[arc]
            bow= (3,0,-3,-1,2,7,6,4)[arc]
    elif state=='walk': lean=1
    elif state=='victory':
        leap=i*3
        y=max(y,-2)
    elif fall:
        lean=1
        bow=i+2
        y+=i
    # Split diagonals. Front legs tuck on the lift, then plant ahead.
    for j in (1,0,3,2):
        rear=j<2
        far=j%2
        ox,oy=STEP[(wave+(3,7,0,4)[j])%8] if state=='walk' else (0,0)
        px=x+(-9 if rear else 7)+4*far
        py=y-12-(0 if rear else leap//2)
        fy=min(0,y) if state=='victory' else 0
        fy+=oy-far*2
        fx=px+ox
        if not rear:
            fy-=leap
            fx+=leap//2+int(bow>=6)*3
        knee=px+(-3 if rear else 1)+ox//2+(0 if rear else leap//2)
        ky=(py+fy)//2
        for k,col in [(3,'#'),(2,'M' if far else 'z'),(1,'z' if far else 'x')]:
            a.path(0,0,[(px,py),(knee,ky),(fx,fy-3)],col,k)
        a.stamp(fx-2,fy-4,'.###.. #gyg#. #yggg# #hhh## .####.',{'g':'h','y':'g'} if far else {})
    hx=min(13,x+10+lean)
    hy=y-25+bow
    cx=x+6
    cy=y-14-leap//3
    a.line(x-8,y-13,cx,cy,'#',7)
    a.line(x-8,y-13,cx,cy,'S',6)
    a.line(x-8,y-14,cx,cy-1,'d',5)
    a.line(cx,cy,hx,hy+2,'#',6)
    a.line(cx,cy,hx,hy+2,'z',5)
    a.line(cx+2,cy-1,hx+1,hy+1,'x',3)
    # Cloth mantle lifts in the wake, gold braid follows a frame later.
    for j in range(30):
        ax=cx+1-j
        ay=cy-7+round(4*sin(j*.12))+round(sin(wave*.75-j*.23)*j/17)
        depth=max(3,8+int(4*sin(j*.107))-max(j-22,0)//2)
        for n in range(depth):
            col='d' if n>=depth-5 else 'b'
            if n==0 or n==depth-1: col='#'
            elif n==1: col='c'
            elif n==depth-2: col='g'
            elif n==depth-3: col='y'
            elif n==2 and j%8==2: col='c'
            a.p(ax,ay+n,col)
    a.stamp(x-12,cy-7,'.###########. #yyyyyyyyyyg# #ggggggggggh# #h#gh#gh#gh## .#yy#yy#yy#.. ..##.##.##...')
    a.stamp(x-9,cy-3,STAR)
    a.stamp(x-17,cy-2,'.y. yyy .g.')
    a.stamp(cx-1,cy-5,'##.......... #yy##....... #hggy##..... .#hhgyy##... ...##gggy##. .....##ggy#. .......####.')
    a.stamp(cx+4,cy-3,'..###.. .#yyg#. #ygUggh# #gUUUgh# #ggUgh#. .#ghh#.. ..###...')
    a.stamp(hx-7,hy-4,DEER)
    a.stamp(hx-13,hy-3,'..#####... #xxxxxx##. .#zzzzxx#. ..#SSzzx#. ....####..')
    if m=='sleep': a.stamp(hx,hy+1,'ggg')
    else: a.stamp(hx+2,hy,'yi gy')
    flare=attack and (3<=i<=6)
    tilt= -.25 if bow>5 else (.12 if leap>3 else 0)
    if not fall or i<=2:
        crown(a,hx-2,hy-4,flare,tilt,(0,-1,-1,0,1,1)[wave%6])
    elif fall:
        a.stamp(hx-8,hy-11,ORB)
