"""Old-gate, rail and court guardians. Armatures and original clusters on the 64x52 battle grid."""
from math import cos, sin, pi
from auxiliaries import render, stance, pennon
from units import eyes
from rail_guards import moth, smith, astral
from high_guards import rook, raven, monarch

STEP = [(0,0),(-2,0),(-3,0),(-3,-1),(-1,-3),(2,-4),(3,-2),(2,0)]


def hooves(a,x,y,state,i,z,iron=False):
    for n in range(4):
        ox,oy=STEP[(i+[3,7,0,4][n])%8] if state in ('walk','charge') else (0,0)
        if state=='attack' and iron:
            if n==3 and i<5:
                ox=[2,-1,-4,2,-2][i]
                oy=[-2,-1,0,-2,0][i]
            elif i in (4,5,6):
                ox=(4 if n<2 else -4)*(1 if n%2 else -1)
                oy=-int(i==5)*2
        if state=='victory' and n%2: oy-=i*2
        bx=x+(-z if not n%2 else z)+(4 if n<2 else 0)
        by=(min(y,0) if state in ('victory','hit','death') else 0)-(2 if n<2 else 0)
        a.line(bx,y-9,bx+ox,by+oy-3,'#',4)
        a.line(bx,y-8,bx+ox,by+oy-3,'S' if n<2 else 'M',2)
        a.stamp(bx+ox-4,by+oy-6,"..#####.. .#MLLLM#. #MLLMMMS# #SSSSSSS# #Sgg#ggh# #hyy#yg## .#######.",
                {'M':'S','L':'M','y':'g','g':'h'} if n<2 else {})


SHELL="""
...........#########..........
........###vvvvvvvvv###.......
......##vqqqqqqqqqqqqqv##.....
....##vqqqqqtwwwtqqqqqqvv#....
...#vvqqqtttwwwtttttqqqqqv#...
..#vqwwtt0wwqqqqqwt0wtwwwqv#..
.#vqtwqqwt0wqqtwwqwt0wqqwtqw#.
.#qttqwwwqwwqqw0wqw0wtqqwwtw#.
#vqw0wqqwqwwtqqqwwttwqw0wqtw##
#qqw0wtqwwt0wwwwtt0twwwwqwtw0#
#wwt0twwtt0tttttttt0ttwwt0tw0#
#000www000wwwwwwwwwww000ww000#
#ggyyyygggggggggggggggggyyygg#
.#hhgggghhhggggggggghhhggghh#.
..##########hhhhhh##########..
............######............
"""
ROOF="""
...........###...........
..........#gyg#..........
..........#hhh#..........
........##ygghg##........
.......#ybcccccby#.......
.#...##gbbcacacbbg##...#.
#y###ggbbcacccacbbgg###y#
#gbyyybbccccccccccbyyybg#
.##gbbbdddddddddddbbbg##.
...#ggggyyyyyyyyggggg#...
....#################....
"""
BELL="""
....###....
...#ygy#...
..#ygggh#..
..#ygghh#..
..#hhrhh#..
.#ygggggh#.
#yyyyggggh#
#hhggggghh#
.#########.
....#g#....
.....#.....
"""
MASK="""
.....######....
...##WWWWWL##..
..#MWLLLWWWLM#.
.#MLLMMMLLLMLM#
#SMMLLMMMLLLMM#
#SMMLLL#######.
#SSMLM#NNNNNNN#
#MSMM#NNNNNNNN#
.#SMM#NNNNNNNN#
..#SM#NNNNNNNN#
...#SM########.
....#MMMLLLLM#.
.....########..
"""


def turtle(a,state,i):
    a.colors.update({'q':(81,207,175),'w':(31,141,142),'t':(28,92,109),'v':(170,239,154)})
    x,y,m=stance(state,i)
    x//=2
    cast=state=='attack'
    n=(i*2)%8
    bell=0 if state=='death' else (0,1,1,0,-1,-1,0,0)[i%8]
    dip=0
    if cast:
        bell=(0,1,2,3,2,-3,-3,-1,2,2,0,-1)[i]
        dip=(0,-1,-3,-4,-5,-3,-1,0,2,1,0,0)[i]
    hooves(a,x,y,state,i,10)
    a.stamp(x-18,y-20,SHELL)
    bx=x-4
    by=y-31+(1 if cast and i in (5,6) else 0)
    for j in (-1,1):
        px=bx+j*8
        a.line(px,by,px,by+12,'#',2)
        a.line(px,by,px,by+10,'d',1)
        a.line(px+1,by,px+1,by+10,'c')
        a.stamp(px-2,by+9,'.###. #ygg# #ghh# .###.')
        q=j*(11+int(n==2))
        a.line(bx+j*11,by,bx+q,by+3,'h')
        a.stamp(bx+q-1,by+3,'.#. #4# #3# .#.')
    a.line(bx,by-1,bx+bell,by+3,'#',1)
    a.stamp(bx-5+bell,by+1-abs(bell)//2,BELL,{'h':'g','g':'y'} if cast and i in (4,5) else {})
    a.stamp(bx-12,by-9,ROOF)
    hx=x+7+(3 if cast and i in (4,5) else 0)
    hy=y-16+dip
    a.line(x+6,y-10,hx+5,hy+6,'#',5)
    a.line(x+6,y-10,hx+5,hy+6,'w',3)
    a.stamp(hx,hy,MASK)
    eyes(a,hx+8,hy+7,m,4)
    a.stamp(hx-2,hy+7,'.###. #ygy# #ghg# .###.')
    if cast and i in (3,4,5):
        a.stamp(hx+14,hy+1-(i%2)*2,'.44. 4533 43.3 .33.')
    if state=='victory': a.stamp(hx+13,hy-6+i,'.4. 454 .4.')



STACK="""
.#########.
#WWMLLLMMM#
#LLLMMMSMS#
.#########.
..#goyog#..
..#uohou#..
..#SSSSS#..
.##LLLMM##.
#MLMMMSSSM#
"""
HEARTH="""
.........##########...........
......###LLLLLLLLMM###........
.....#LMMLLLLMMMMMMMMM##......
....#SSSMMSMMMMMSSMMMSMM#.....
...#MMSSSS#######SSSSSSSM#....
..#MSSSS##LLLWWLL##SSSMSS#....
.#LSSMS#LWMMMMMMMML#SSSSSS#...
.#SSSS#LMMS#####SMML#SSSSML#..
#SMSSS#MM#roooooor#MS#SSSSS#..
#SMSM#LM#rgoruuorgo#MS#SSSS#..
#SSSS#MM#ourouuoouo#SM#SMSMS#.
#SSSS#MM#uyroggooyo#SM#SSSSS#.
.#SBS#SS#ggroeyoryg#SS#SSSS#..
.#BBB#SS#yyryyyryyy#SS#BBBS#..
..#SS###################SS#...
...##LMMLLLMMMMMMSMMMMLM##....
.....##################.......
"""
IVORY="""
......##..
.....#W#..
....#Wy#..
....#Wy#..
....#Wyh#.
....#Wyh#.
...#WWyh#.
..#WWyyh#.
.#WWyygh#.
#WWyygh#..
#yyggh#...
.#hhh#....
..###.....
"""


def bull(a,state,i):
    x,y,m=stance(state,i)
    x//=2
    cast=state=='attack'
    arc=(0,1,2,3,1,-2,-3,-2,-1,0,0,0)[i] if cast else 0
    surge=cast and i in (3,4,5,6)
    tail=[(-11,-14),(-15,-12),(-20,-13),(-22,-17),(-20,-20+i%3)]
    for c,r in [('#',2),('M',0)]: a.path(x,y,tail,c,r)
    a.stamp(x-23,y-23+i%3,'..##.. .#cg## #cbbd# .#bd#. ..##..')
    hooves(a,x,y,state,i,11,True)
    for offset in (-1,1):
        u=x-4+offset*6
        v=y-31+2*offset+int(surge)
        a.stamp(u-5,v,STACK)
        for n in range(3):
            z=(i+2*n+offset)%6
            a.stamp(u-1-z*int(surge),v-z-3,'.LL. LWWL .LL.' if z<4 else '.M. ML. ...')
    a.stamp(x-18,y-22,HEARTH,{'o':'g','u':'y','g':'W'} if surge else {})
    a.stamp(x-18,y-23,'..########. .#gyyyyggg# #gbbbbbbbg# #gbbbccbbg# #gbbbbbbbg# #gbgbbbgbg# #gbbgggbbg# #gbbbgbbbg# .#gbbbbbg#. ..#ggggg#.. ...#####...')
    hx=x+12+int(surge)
    hy=y-16+arc
    a.stamp(hx-10,hy-4,'...##########... ..#LLLMMMMMSS##. .#LLMSMSSMSSSSS# #MMSMSMMMMMMSMS# #SMSMYGGGGGYMSM# #SSMYGYYYYYGYSS# .#SYGNNNNNNNGY#. .#SDNNNNNNNNND#. .#S#NNNNNNNNN#.. .#SN#NNNNNNNN#.. ..#S#NNNNNNNN#.. ...##NNNNNNNN#.. ....####NNNNN#.. ........#####...',{'G':'g','Y':'h','D':'d'})
    a.stamp(hx-13,hy-11,IVORY,mirror=True)
    a.stamp(hx+3,hy-12,IVORY)
    eyes(a,hx-3,hy+4,m,5)
    a.stamp(hx-2,hy+7,'.#######. #MLLLMLL# #SNSSSNS# #SSgSgSS# .##hhh##. ...ggg...')
    if surge: a.stamp(hx+7,hy+8,'.W.L. L.LLW')


def greatsword(a,x,y,theta,glint):
    def pt(d,w=0):
        return a.arc(*a.arc(x,y,theta,d),theta+90,w)
    a.line(*pt(-6),*pt(16),'#',3)
    for r,c in [(2,'#'),(1,'h'),(0,'y')]:
        a.line(*pt(1,-5),*pt(1,5),c,r)
    for k in range(3,19):
        width=min(3,19-k)
        a.line(*pt(k,-width-1),*pt(k,width+1),'#')
    for k in range(3,19):
        for w in range(-min(3,19-k),min(3,19-k)+1):
            a.p(*pt(k,w),('W','L','M','S','S','M','L')[w+3] if not glint else ('y','g','c','b','d','b','g')[w+3])
    a.p(*pt(19),'#')
    a.line(*pt(-6),*pt(-2),'h')
    a.stamp(x-4,y-4,'...###... ..#yyg#.. .#ygghh#. #ygNNNgh# #ygNNNgh# #ggNNNgh# .#hgghh#. ..#hhh#.. ...###...')


def sun(a,x,y,n):
    for r in range(11):
        theta=r*pi/5.5+n*.10
        l=11 if r%2 else 10
        a.line(x,y,x+round(l*cos(theta)),y+round(l*sin(theta)),'#',1)
        a.line(x,y,x+round(l*cos(theta)),y+round(l*sin(theta)),'g')
    for v in range(-9,10):
        for u in range(-9,10):
            d=u*u+v*v
            if d<=82: a.p(x+u,y+v,'#' if d>65 else ('g' if d>47 else 'N'))
    a.line(x+1,y-8,x+3,y-7,'y')


def king(a,state,i):
    x,y,m=stance(state,i)
    sweep=i if state=='charge' else None
    if sweep is not None:
        state,i='attack',4 if i<3 else 5
        x,y,m=stance(state,i)
    attack=state=='attack'
    step=state=='walk'
    if state!='death':
        sun(a,x-8,max(-36,y-33-(3 if attack else 0)),i)
    for n in range(2):
        px=x-5+10*n
        ox,oy=STEP[(i+n*4)%8] if step else (0,min(y,0))
        if attack and 4<=i<=8:
            ox=n*5-3
            oy=0
        px+=ox
        a.line(x,y-11,px,oy-4,'#',4)
        a.line(x,y-11,px,oy-4,'S',2)
        a.stamp(px-5,oy-8,'..######... .#MLLLMM#.. .#SSSMSS#.. .#MMSSSM#.. .#ggyggg#.. #MLMLLMMM#. #MSMMSSSSM# #SSSSSSSSS# .#########.')
    a.stamp(x-9,y-18,'..##############.. .#SSLLLLLLLLLMMS#. #SSMSSMMMMMMMSMSS# #SSSMMLLLLLLMMSMS# #SSSSMMMMMMMSMSSS# .#MBBSMMMSMSSSSS#. .#gggggyyyyggggh#. .#hhhggbbbbgghhh#. .#MMMSgyyyygMMMS#. #SSSMSSbbbbSSSSSS# #MMMMSSddddSSMMML# #SSSMSSggggSSSSSS# .################.')
    hx=x+(1 if attack and i in (5,6) else 0)
    hy=y-29+(1 if state=='death' else 0)
    a.stamp(hx-7,hy,"....#########... ...#LMLLMMMMM#.. .##MMSSSSSSSMM#. #MSMMSMMMMMMMMS# #MMSSM########## #MSSS#NNNNNNNNN# #SSSM#NNNNNNNNN# #SSSM#NNNNNNNNN# .#MSM#NNNNNNNNN# .#SMM#NNNNNNNNN# ..#MS#NNNNNNNN#. ...###NNNNNNN#.. ......#######...")
    eyes(a,hx+1,hy+7,m,5)
    a.stamp(hx-6,hy-4,'..#.....#.....#.. .#g#...#y#...#g#. .#yg#..#y#..#yg#. .#ygg##ygy##ggg#. ..#ygghgyghggh#.. ..#gggggbggggh#.. ..#hhgggyggghh#.. ...##########....')
    a.stamp(hx-12,hy-2,'##..... #W#.... #WL#... #WLL### .#WLLLM# ..#LMM# ...###.')
    pennon(a,x-5,y-18,i*.8,20 if attack else 15)
    pennon(a,x-6,y-15,i*.7+1.4,14)
    a.stamp(x-7,y-18,'.##############. #cbccbbcccbbbbb# .#bbddddbbbbbd#. ..##bbbdddb##... ....#######.....')
    a.stamp(x-14,y-18,'....######.... ...#WWWLLM#... ..#LLLMMMMS#.. .#LLSSMSMSSS#. #LMMSMMMMSMSS# #ggyggggggggh# #hdggbbggbbgh# .##hggbbgggh#. ...#########..')
    theta=18+int(cos(i)*3)
    gx,gy=x+8,y-10
    if attack:
        theta=(7,-18,-51,-94,-121,3,17,20,19,17,16,18)[i]
        gx=x+(7,5,4,3,1,8,7,7,8,8,8,8)[i]
        gy=y+(-12,-15,-19,-23,-24,-11,-9,-9,-9,-10,-10,-10)[i]
        if sweep is not None:
            theta=[-110,-99,-84,-68,-51,-32,-16,-6][sweep]
            gx=[0,1,3,4,6,8,9,10][sweep]
            gy=[-24,-24,-23,-22,-20,-17,-15,-14][sweep]
    elif state=='victory': theta=-68+i*3
    elif state=='death': theta=-4
    elif state=='hit': theta=-18+i*9
    gy=min(-8,gy)
    a.line(gx,gy,x-7,y-12,'#',4)
    a.line(gx,gy,x-7,y-12,'M',2)
    a.stamp(gx-7,gy-3,'.######. #LMMLLM# #LLMMLM# #SMSSSS# .######.')
    greatsword(a,gx,gy,theta,attack and i in (4,5,6))


ARTISTS=[turtle,bull,king,moth,smith,astral,rook,raven,monarch]
CROPS=[(11,-11),(12,-14),(0,-23),(3,-24),(2,-18),(9,-27),(0,-30),(7,-28),(2,-32)]
if __name__=='__main__': render('guardians',ARTISTS,CROPS)
