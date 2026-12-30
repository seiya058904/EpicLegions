"""Tidebound company. Native-pixel silhouettes, 48 motion keys per faction."""
from math import sin, cos, tau
from auxiliaries import render, stance, boot
from units import eyes, MITT

SHELL="""
......#########......
....##ccWWWWWcc##....
...#caaaabbbcbbbc#...
..#caccbdbbcbdbbbc#..
.#cbccbddbbbdgghhhh#.
.#cbbbdgghhhgLLLLLM#.
#cbbbhh#MMMM#######.#
#dbdh#..#LL#NNNNNNN##
#ddg#...#MM#NNNNNNNN#
#hh#....#SS#NNNNNNNN#
.##......#SL########.
..........##gghhhhr#.
............#######..
"""
ROUNDEL="""
.#######.
#ygggggh#
#gcbbbch#
#gbbWbbh#
#gbWWWhh#
.#cbWbd#.
..#ggh#..
...###...
"""


def pennant(a,x,y,t,face=-1):
    a.line(x,y,x,y+11,'#',1)
    a.line(x,y,x,y+11,'p')
    for l in (1,0):
        for n in range(1,12):
            u=x+n*face
            dy=round(1.25*sin(n*.63-t))
            v=y+2+dy
            size=5-abs(n-8)//2 if n>8 else 5
            if l: a.line(u,v,u,v+size,'#',1)
            else:
                a.line(u,v,u,v+size,'b')
                a.p(u,v,'a' if n<8 else 'c')
                a.p(u,v+size,'g')
                if 2<n<7: a.p(u,v+2,'W')
                if n in (4,5): a.line(u,v+1,u,v+3,'W')
    a.stamp(x-1,y-1,'.#. #yg# .##.')


def phase(state,i):
    return tau*i/({'idle':6,'walk':8,'charge':8,'attack':12,'victory':3}.get(state,5))


def crab(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    walk=state in ('walk','charge')
    wind=state=='attack'
    brace=state=='block'
    out=wind and 4<=i<=8
    y=min(0,y)
    if walk: y=-round(.8*abs(sin(t*2)))
    if brace: y=1
    # Two alternating tripods. With a planted pincer every foot braces.
    for j in range(6):
        step=t+(j%2)*tau/2
        dx=round(2.5*cos(step)) if walk else 0
        dy=min(0,round(2.8*sin(step))) if walk else 0
        root=x-9+j*3
        u=root+dx+(3 if j>2 else -3)
        knee=u+(-2 if j<=2 else 2)
        foot=dy+(min(0,y) if state in ('hit','victory') else 0)
        for col,width in [('#',2),('h',1),('y',0)]:
            a.line(root,y-7,knee,foot-4,col,width)
            a.line(knee,foot-4,u,foot-1,col,width)
    # Banner rocks behind the visor, clipping neither the clamp nor the lenses.
    pennant(a,x-6,y-24+round(sin(t)),t)
    a.stamp(x-12,y-16,SHELL)
    a.stamp(x-11,y-10,ROUNDEL)
    for j in [0,1]:
        u,v=x+1+j*4,y-16
        end=a.arc(u,v,-94+round(10*sin(t+j))+13*j,3 if brace else 5)
        a.line(u,v,*end,'#',1)
        a.line(u,v,*end,'h')
        a.stamp(end[0]-1,end[1]-1,'.##. #yg# #gh# .##.')
    eyes(a,x+1,y-8,m,3)
    # Claw hinges snap closed at contact then lift with a slow recovery.
    dist=(9,8,7,7,10,16,16,15,14,12,10,9)[i] if wind else (8 if brace else 10)
    hy=(0,-1,-2,-3,-2,0,0,1,1,0,0,0)[i] if wind else round(sin(t-.7))
    z=min(y-6+hy,-5)
    h=x+dist
    a.line(x+5,y-6,h,z,'#',3)
    a.line(x+5,y-6,h,z,'h',2)
    a.line(x+6,y-7,h,z-1,'g')
    if brace:
        a.stamp(h-2,-15,"...###.. ..#WWL#. .#WLLLg# .#WLLgh# #WLLghd# #WMMhbb# #WMMhbb# #WMMhbW# #WMMhbb# #WMMhbd# #LLLghd# .#LLLgh# .#MMLL#. .#SSMM#. ..####..")
        return
    gape=(1,2,3,4,4,0,0,1,1,2,1,1)[i] if wind else 1+int(state=='victory')*2
    a.stamp(h-3,z-5-gape,"..#####.... .#ygggg###. #ygWWWWWLL# #gWLLMMSSM# #gLLM####L# #hLM#....#. .#S#.......")
    a.stamp(h-3,z-1,".###....##. #MLM####W#. #WLLLLLLM#. .#SMMMSM#.. ..######..." )
    if out and i in (5,6):
        a.p(h+8,z-2,'i')
        a.p(h+9,z-4,'y')


HELM="""
......#####....
....##ccaaa##..
..##bcaaacccb#.
.#bcbbbbbbbbb#.
#dddbbbgghhggg#
#gghhggLLSgLLS#
#ggggghWMSgWMS#
.#dddhhSShhSSh#
.##LMM########.
..#B#NNNNNNNNN#
..#B#NNNNNNNNN#
..#B#NNNNNNNNN#
...###########.
"""
BEARD="""
....#####.....
..##ggggg###..
.#gghhhggggh#.
#ghhuuuhhhggg#
.##ougguuo##h#
..#huuuhuoh.#.
...#ohoou#....
....##ouh#....
......###.....
"""
POWDER="""
...####...
..#gggh#..
..#####...
.#MLMSS#..
#MWSBBBB#.
#SSBBBBN#.
#SBBBBNN#.
.#BBNNN#..
..#####...
"""


def fuse(a,x,y,t):
    a.stamp(x-4,y-4,POWDER)
    dx=round(1.5*sin(t))
    a.line(x,y-4,x+2+dx,y-7,'#',1)
    a.line(x,y-4,x+2+dx,y-7,'h')
    a.stamp(x+1+dx,y-9,'.g. gyu .u.')
    a.p(x+5+dx,y-9,'e')


def bomb(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    launch=state=='attack'
    boot(a,x,y,state,i)
    a.stamp(x-12,y-11,".######.. #gPPPPp#. #pttppt#. #PtPPPt#. #pggggt#. #pPJppt#. #pptppt#. .#tttt#.. ..####...")
    a.stamp(x-6,y-8,".##########. #SMLWLLMMLS# #LLLbcbbbdB# #cbdbccbdBd# #SMgghghhhS# .#dbbdbbd#. ..#######.")
    dx=round(sin(t-.4))
    def face():
        a.stamp(x-7,y-21,HELM)
        eyes(a,x+1,y-12,m,4)
        a.stamp(x-5+dx,min(-8,y-10),BEARD)
    above=(launch and 2<=i<=5) or state=='victory'
    if not above: face()
    # Grip travels behind the helmet, through a high release to the follow-through.
    u,v=(11,-7)
    if launch:
        u,v=[(9,-8),(8,-13),(3,-19),(-7,-22),(-4,-25),(11,-20),(14,-14),
             (12,-10),(11,-7),(7,-6),(8,-7),(9,-7)][i]
    elif state=='victory': u,v=9,-22
    elif state=='death': u,v=10,-3
    h=x+u
    k=min(-3,y+v)
    a.line(x+3,y-6,h-2,k,'#',2)
    a.line(x+3,y-6,h-2,k,'b',1)
    a.line(x+3,y-7,h-2,k-1,'c')
    if above: face()
    if not launch or i<5 or i>9: fuse(a,h+1,min(-4,k-1),t)
    a.stamp(h-3,k-1,MITT)
    if launch and i in (5,6):
        a.stamp(h,k-4,"..y... g...e. ...gy.")


FINS="""
......#####...
....##3a333##.
...#3aaaaa33#.
..#3aa3333332#
.#33222bbbbb2#
#b2cbbggggggh#
#cccghWWWWWWW#
#bbgWLL######.
#dgWL#NNNNNNN#
#dgLM#NNNNNNN#
.#bgM#NNNNNNN#
..#dgh#NNNNN#.
...###ggghhh#.
......######..
"""
LYRE="""
....#####....
.###gyyyy###.
#ygg##hhggy#.
#ghhW#W#W#gh#
.##gW#W#W#g#.
...#g#W#W#h#.
...#g#W#Wg#..
...#gygggh#..
....######...
"""


def harp(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    play=state=='attack'
    if state in ('walk','idle','charge'): y=round(1.6*sin(t))-1
    y=min(y,0)
    # One small wave supporting the musician.
    wx=round(2*cos(t))
    a.stamp(wx-10,-5,"........######.... ......##WWWWWW#... ....##W4444W#W#... ..##W4333222##.... ##W43332211#...... #W43332211#....... .#########........")
    u,v=x-11,y-6+round(1.6*cos(t))
    for w,c in [(3,'#'),(2,'b'),(1,'c')]:
        a.line(x,y-9,x-4,y-5,c,w)
        a.line(x-4,y-5,u,v,c,w)
    a.stamp(u-5,v-5,".#...##. #a#.#U#. #Uc#cb#. .#Tbcb#. ..#bc#.. ...##...")
    a.stamp(x-4,y-12,".#######. #WaUUaWW# #LUUUUWL# .#bbcgL#. .#ddbgh#. .#cccb#.. ..#db#... ...##....")
    # Coronet and little gold fin behind the hood.
    head=x+round(sin(t*.9))
    a.stamp(head-7,y-24,FINS,{'2':'b','3':'c'} if a.enemy else {})
    a.stamp(head-9,y-17,"###... #yg##. .#yyg# ..#gh# ...##.")
    a.stamp(head-6,y-21,"..g.. .gyg. gyyyy .gyg. .g.g.")
    eyes(a,head,y-15,m)
    hy=y-10+round(sin(t-.9))-(2 if play and 4<=i<=7 else 0)
    a.stamp(x+2,hy-4,LYRE)
    hand=x+(round(2*sin(2*t))+6 if play else 5)
    a.stamp(hand-2,hy+1,MITT)
    if play and 3<=i<=9:
        a.stamp(x+12,hy-7-(i-3),".ggg .g.g .g.. yg.. gg..")
    if play and 5<=i<=10:
        a.stamp(x+17,hy-4-i,".aa. .a.a .a.. aa..")

DIVER="""
.....#######.....
....#hgyyygh#....
..##ygghhhggy##..
.#gyyyyyggggggh#.
#hggPPPgghhhhggh#
#hgPPPghgLLLLLgh#
#ggghhghL#####Lg#
#gh##hhM#NNNNN#h#
#ghNMhhM#NNNNN#h#
#rgLLhgM#NNNNN#h#
#rh##hgM#NNNNN#h#
.#rhghrgL#####Lh#
..#rhghhgLLLLgh#.
...#rrhhgggghh#..
....##########...
"""
ANCHOR="""
.....#....
....#W#...
....#L#...
....#M#...
.##.#L#.##
#LL#ML#LL#
#LLMLLLML#
.#MLLWLM#.
..##MM##..
....##....
"""


def hook(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    attack=state=='attack'
    boot(a,x,y,state,i)
    a.stamp(x-12,y-13,".####. #LWWL# #hggg# #SMLM# #SMLM# #SMLM# #SMLM# #SMLM# #SMLM# #Shhg# .####.")
    a.stamp(x-5,y-8,".#########. #LLMMMMMLS# #bbcccccbb# #bbbbbbbdb# #hhhgghhhB# #dddddbbbd# .#########.")
    a.stamp(x-8,y-21,DIVER)
    a.stamp(x-10,y-16,"..###.. .#ygg#. #ggWgg# #gWNWg# #ggWgg# .#hhh#. ..###..")
    a.stamp(x-5,y-23+round(sin(t)),"..###... ##accb#. #cbbbd#. .####...")
    eyes(a,x+1,y-13,m)
    u,v=x+3,y-7
    z,k=x+11,-9+min(y,0)
    if attack:
        u=x+(-1,-2,-3,-4,3,8,7,4,1,0,1,2)[i]
        v=y+(-7,-9,-11,-10,-9,-7,-7,-8,-9,-9,-8,-7)[i]
        z=x+(8,4,0,-3,4,13,14,14,11,9,9,10)[i]
        k=min(-8,y+(-11,-16,-20,-21,-14,-12,-11,-10,-10,-10,-10,-9)[i])
    if state=='victory': z,k=x+12,y-16
    if state in ('walk','charge'): z+=round(2*sin(t))
    a.line(x-5,y-7,u,v,'#',2)
    a.line(x-5,y-7,u,v,'b',1)
    a.line(x-4,y-8,u,v-1,'a')
    if not attack or not 5<=i<=8:
        a.line(u,v,z,k,'#',1)
        a.line(u,v,z,k,'M')
        a.stamp(z-5,k,ANCHOR)
        a.stamp(z-1,k-2,'.#. #L# .#.')
    else:
        a.line(u,v,z,v,'#',1)
        a.line(u,v,z,v,'L')
        a.stamp(z-1,v-1,".#.. #LM# .##.")
    a.stamp(u-2,v-1,MITT)


DOME="""
......#####......
....##44aa33#....
...#45W443333#...
..#4WW43c33bb2#..
.#4WW4cccbb222b#.
.#4a3cccbb2###bc#
#4a3ccbb##NNNNN##
#3ccbb##NNNNNNNN#
#cbbggh#NNNNNNNN#
#gggWWL#NNNNNNNN#
#LWLWLLM#########
.##W##LLW##WLW#..
...#..###..###...
"""
BELL="""
...##...
..#Wh#..
.##gg##.
.#yggg#.
.#yggg#.
#yygggh#
.######.
"""


def bell(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    charged=state=='attack' and 2<=i<=5
    if state in ('idle','walk','charge'): y=min(1,round(2*sin(t)))
    if state=='death': y=min(4,i+1)
    if state=='attack': x=(-1,-1,-1,-1,0,2,2,2,0,0,0,0)[i]
    j=y-17
    # Dome contracts as the tendrils straighten. Upstroke and release trail the head.
    for f in range(5):
        u=x+f*3-6
        v=j+7
        w=round(3*cos(t+f*.64))
        if charged: w+=(-2 if f<2 else 2)
        path=[(0,0),(w,4),(w+1,6),(w-1,8-(1+f)%2)]
        a.path(u,v,path,'#',1)
        a.path(u,v,path,'c' if f%2 else 'a')
        a.p(u+w-1,v+8-(1+f)%2,'y' if charged else 'V')
    shift={'4':'W','3':'U','c':'a','b':'c','2':'b'} if charged else ({'3':'a','4':'y','2':'d'} if a.enemy else {})
    a.stamp(x-8,j-3,DOME,shift)
    a.stamp(x-4,j-9,BELL)
    eyes(a,x+1,j+4,m)
    if charged or state=='victory':
        for f in [-1,1]:
            u=x+f*(10+i%3)
            v=j+round(sin(t)*4)
            a.path(u,v,[(0,3),(1,0),(-1,0),(1,-3)],'5' if i%2 else 'y',flip=f)
    if state=='attack' and 5<=i<=7:
        a.path(x+8,j+4,[(0,0),(3,-2),(4,1),(9,-2)],'a',1)
        a.path(x+8,j+4,[(0,0),(3,-2),(4,1),(9,-2)],'5')


HULL="""
...........################.....
........###aaaaaaaaacccccc###...
.......#aaccccccbbbbbbbbbbccc#..
......#ccbbbbbbbbbbbbbbbbbbbbc#.
.....#ccbbbbbbbbbbbbbbbbbbbbbcb#
...##cbbbbbbbbbbbbbbb########bb#
..#cbbbbbbbbbbbbbbb##NNNNNNNN###
.#ccbbbbbbbbbbbbbb#NNNNNNNNNNNN#
#cbbbbbbbbbbbbbbdb#NNNNNNNNNNNN#
#bbbbbbbbbbbbbbbdb#NNNNNNNNNNNN#
#bbbbbbbbbbbbbbddbb###########L#
#bbbbbbbbbbddddbbLWWWWWWWWWWWWL#
.#dddddddddbbbLLLLLWWWWWWWWLWL#.
..#ddddLLLLLWWWWLLWWWWLWWWLWLW#.
...#LLLLLLWWWWLLWWWWWLWWWLWLW#..
....#LLLLLLWLLWWWWWWLWWWLWLW#...
.....##LLLLLWWWWWWWLWWWLWLW#....
.......##MLLLLLLWMLWWLLWL##.....
.........###MMMMMMMMMMM##.......
............###########.........
"""
FLUKE="""
.##........##.
#Lc##....##cL#
#Wccc####ccaW#
.#cccbccbccc#.
.#cbbcbbcbcb#.
..#bdbccbdb#..
...##cbbc##...
.....#bb#.....
.....#dd#.....
......##......
"""
CABIN="""
........###.......
.....###caa###....
...##acccWcccc##..
..#cabcbbWbbbbbc#.
.#bbbbdbbWbbddbb#.
#yyyygggggggggggh#
.#hr##JJJ#JJ##rh#.
.#p#Fy#JtJ#Fy##p#.
.#p#gy#JtJ#gy##p#.
.#t#hg#JtJ#gh##t#.
.#r###rrJrr###rr#.
.################.
"""


def whale(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    attack=state=='attack'
    if state in ('walk','charge','idle'):
        x=0
        y=round(1.8*sin(t))
    if attack:
        x=(0,0,0,1,1,-3,-1,-3,-1,-3,-1,0)[i]
        y=(0,-1,-2,-3,-2,0,1,1,1,0,0,0)[i]
    if state=='victory': x,y=i,(-2,-4,-2)[i]
    if state=='death': x,y=-min(2,i),i
    hull_x=x-13
    hull_y=y-25
    v=hull_y+10
    # The tail and near flipper are hinged separately from the wooden gondola.
    tx=x-20
    ty=v-4+round(3*sin(t-1.0))
    for width,c in [(4,'#'),(3,'b'),(2,'c')]:
        a.line(x-8,v+2,tx,ty,c,width)
    a.stamp(tx-7,ty-8,FLUKE)
    a.stamp(hull_x,hull_y,HULL)
    eyes(a,x+9,v-3,m,5)
    a.stamp(x+15,v+1,"..##. .#ML# #WM#. #L#.. ##...")
    blade=[(0,0),(-3,4),(-9,6),(-12,5)]
    lift=round(3.6*sin(t+.65))
    for j in range(4):
        a.path(x,v+3,[(u,z+round(lift*n/3)) for n,(u,z) in enumerate(blade)],
               ['#','M','L','W'][j],3-j)
    # Serve the mortar. Tail of the flag follows the recoil with a one-key delay.
    u=x-4
    k=hull_y-1
    pennant(a,u+1,k-16,t,face=-1)
    a.stamp(u-10,k-9,CABIN)
    a.stamp(u-11,k,".##########################. #gyyyyyyyyyyyyyyyyyyyyyyyyg# #tpppJpJppppJpppJppppJpppth# .#tttJtJttttJtttJttttJttth#. ..##rrrrr########rrr#######.")
    for q in [-8,3]:
        a.line(u+q,k+4,u+q,k+9,'#',1)
        a.line(u+q,k+4,u+q,k+9,'h')
        a.stamp(u+q-1,k+7,".##. #yg# #gh# .##.")
    a.stamp(u-6,k+4,ROUNDEL)
    hot=attack and i in (5,7,9)
    m_x=x+8-(3 if hot else 0)
    m_y=k-2
    q=round(-23+3*cos(t)) if not hot else -39
    p=a.arc(m_x,m_y,q,10)
    for w,c in [(4,'#'),(3,'h'),(2,'g')]: a.line(m_x,m_y,*p,c,w)
    a.stamp(m_x-4,m_y-2,".#####. #gLLgg# #hMMhh# #hSghh# .#####.")
    a.stamp(p[0]-2,p[1]-4,".####. #yggy# #ghNN# #ghNN# #ghNN# #hghh# .####.")
    if hot:
        a.stamp(p[0]+4,p[1]-3,"...4.. .4a44. a45554 .4a44. ...4..")


ARTISTS=[crab,bomb,harp,hook,bell,whale]
CROPS=[(1,-12),(1,-12),(0,-13),(0,-12),(1,-15),(7,-20)]


if __name__=='__main__':
    render('tide',ARTISTS,CROPS)
