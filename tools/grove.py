"""Six forest heroes. Ink contours, keyed moving parts, one logical pixel per cell."""
from math import sin, cos, tau
from auxiliaries import render, stance, boot, pennon
from units import eyes, MITT
from amber import rod
from tide import phase


CROWN="""
...#...
#.#y#.#
#gyiyg#
.hgggh.
.#####.
"""

FROG="""
..###.....###..
.#aWW#...#aWW#.
#cWNN#####WNN#.
#cWNNWcccWWNNW#
#bcWWcaaaacWWc#
.#bcccccccccc#.
.#bbcccWWWWWW##
#dbbcWWNNNNNNN#
#dbbWNNNNNNNNN#
.#dbWNNNNNNNNN#
..#bbWNNNNNNN#.
...##bWWWWWW#..
.....#######...
"""


def frog(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    jumps=state in ('walk','charge')
    if jumps:
        y=(1,-1,-4,-5,-4,-1,0,1)[i]
        x=(1,1,2,3,2,1,1,0)[i]
    if state=='attack':
        x=(0,-1,-1,-2,-2,3,4,3,2,1,0,0)[i]
        y=(0,1,2,2,1,-3,-2,-1,0,1,1,0)[i]
    if state=='death': y-=1
    # Arms and legs tuck under the cape at the top of each hop.
    for d in (-1,1):
        h=y if jumps or state=='victory' else min(y,0)
        a.stamp(x+3*d-2,h-4,'.##.. #bc#. #WcW# #####')
    k=x-10
    h=y-10+round(sin(t))
    a.stamp(k,h,'.....######.. ...##cccccbb# ..#caaaaacbb# .#cccbbbbbd# #bbbddddgg# #yygggggg# .########')
    a.stamp(x-4,y-10,'.#######. #bbbbbgg# #bbcgcbb# #bbbgbbd# #ddbbbdd# .#hgggh#. ..#####..')
    a.stamp(x-7,y-18,FROG)
    eyes(a,x+1,y-10,m)
    if state=='attack' and i in (2,3,4):
        a.stamp(x-5,y-11,'.###. #WPP# #WPP# .###.')
    if state=='attack' and i in (5,6):
        a.stamp(x+3,y-8,'#### RRFF ####')
    lift=2 if state=='victory' or (jumps and 2<=i<=4) else 0
    if state=='death': lift=(1,5,3,2,0)[i]
    a.stamp(x-3-(i*2 if state=='death' else 0),y-22-lift,CROWN)
    if state=='victory' or jumps and 2<=i<=4:
        for k in (x-5,x+4):
            a.stamp(k,y-17,'WNNW NWWN WWWW')
    a.stamp(x-3,y-6,MITT)
    a.stamp(x+5,y-6,MITT)
    if state in ('block','victory') or state=='attack' and 8<=i<=10:
        a.stamp(x+5,y-10,'.#####. #WLLLM# #WacaM# #LbcbM# #LbcbM# .#LdM#. ..#M#.. ...#...')


def crescent(a,x,y,th,d):
    u,v=a.arc(x,y,th,5)
    z,w=a.arc(u,v,th-43*d,3)
    a.line(x,y,u,v,'#',2); a.line(u,v,z,w,'#',1)
    a.line(x,y,u,v,'L',1); a.line(u,v,z,w,'W')
    a.line(x,y-d,u,v-d,'W')
    a.line(*a.arc(x,y,th+90,2),*a.arc(x,y,th-90,2),'#',1)
    a.line(*a.arc(x,y,th+90,2),*a.arc(x,y,th-90,2),'g')
    a.stamp(x-1,y-1,MITT)


def bat(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    pose=state=='attack'
    drift=state in ('walk','charge')
    flap=round(3*sin(t)) if drift else round(sin(t))
    if drift:
        x=1+round(sin(t))
        y=-3-round(2*cos(t))
    if pose:
        x=(-1,-2,-3,-4,-1,6,8,7,5,3,1,0)[i]
        y=(0,1,1,-1,-4,-4,-3,-1,1,1,0,0)[i]
        flap=(1,1,-2,-4,-7,-2,0,2,1,2,1,0)[i]
    if drift or state=='victory' or pose:
        for d in (-1,1):
            a.stamp(x-2+3*d-(3 if drift else 0),y-4,'.##.. #dt#. #Jtp# #####')
    else: boot(a,x,y,state,i)
    a.stamp(x-5,y-10,'..#######.. .#bbbbddb#. #dbbcbbdd# #dbbbghdd# #hhgyyghh# .#drrrdb#. ..######..')
    for d in (1,-1):
        if d==1 and not (drift or pose and 2<=i<=5 or state=='victory'): continue
        dx=x+2*d
        k=6+(3 if drift else 0)+max(0,-flap)
        h=y-14+flap
        # Folded red cape becomes two spread bat wings at takeoff.
        for n in range(k+1):
            u=dx+n*d
            roof=round(-4*sin(2.75*n/k))+h+3
            bottom=roof+4+round(3*abs(cos(n*6.1/k)))
            a.line(u,roof,u,bottom,'#',1)
        for n in range(k):
            u=dx+n*d
            roof=round(-4*sin(2.75*n/k))+h+3
            bottom=roof+4+round(3*abs(cos(n*6.1/k)))
            a.line(u,roof,u,bottom,'A')
            a.line(u,roof,u,roof+2,'C')
            a.p(u,roof,'E')
            if n%5==3: a.line(u,roof+2,u,bottom,'D')
    a.stamp(x+1,y-21,'..##.. .#AC#. #ACC#. .#AC# .#D#.')
    a.stamp(x-7,y-18,'....#######... ...#WWWLLML#.. ..#WLLWLLMLL#. .#LLMLWLLMLW# #SLLMLLLLMLLL# #SMLMLL####### #SMLL#NNNNNNN# #BSML#NNNNNNN# .#SML#NNNNNNN# ..#SML#######. ...####ddd#... ......####....')
    a.stamp(x-10,y-22,'.##..... .#E##... .#ECC##. .#CCCCC# #ECAAAC# .#ACCCA# ..##CA#. ....#D#.')
    eyes(a,x+1,y-11,m)
    theta=(-30,-49,-85,-125,-98,18,41,9,-12,-30,-29,-28)[i] if pose else (-89 if state=='victory' else -29+flap*4)
    if pose or state=='victory':
        crescent(a,x-4,y-7,-180-theta,-1)
        crescent(a,x+6,y-6,theta,1)
    else:
        crescent(a,x,y-5,-160+flap,-1)
        crescent(a,x+4,y-5,-20-flap,1)
        a.stamp(x-1,y-7,'#g..g# .#gg#. .#gg#. #g..g#')


def dart(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    shoot=state=='attack'
    if shoot:
        x=(-1,-1,-2,-2,-2,2,3,2,1,0,0,0)[i]
        y=(0,0,1,2,1,0,0,0,1,0,0,0)[i]
    boot(a,x,y,state,i)
    a.stamp(x-9,y-10,'.....#########.. ...##7777bbbdd# ..#888777bbgbb# .#8776777bbdbb# .#77666766bhd# #866#667#6d##. .###.###.##...')
    a.stamp(x-10,y-11,'..###.. .#hgp#. #pgJht# #phJpt# .#tpt#. ..###..')
    a.stamp(x-5,y-18,'...########.. ..#PPW##NNN#. .#PPWNNNNNNN# #rP#NNNNNNNN# #tW#NNNNNNNN# .#P#NNNNNNN# .#WPP#####.. .#cccbbbc#.. ..#bbdbb#... ...#####....')
    eyes(a,x+1,y-14,m)
    a.stamp(x-9,y-22,'.......###....... .....##yyg##..... ....#gyyyyyg##... ..##yyyygggggg##. .#ggghhhggyyyygg# #ggyyyyyyggggggg# #################')
    a.stamp(x-10,y-25+round(sin(t)), '...###.. ...#87#. .####77# #8876#6# .##76##. ...####.')
    if shoot and i in (2,3,4): a.stamp(x-2,y-14,'.###. #WPP# #WPP# .###.')
    angle=(24,14,1,0,0,-4,-7,2,9,21,24,26)[i] if shoot else (-76 if state=='victory' else 26+round(sin(t)*6))
    u=x+5
    h=y-11
    if state=='death': angle+=i*9
    z,w=a.arc(u,h,angle,10)
    rod(a,u,h,z,w,'7',1)
    a.line(u,h-1,z,w-1,'8')
    for l in (4,8):
        a.line(*a.arc(u,h,angle,l),*a.arc(u,h-1,angle,l),'6')
    a.stamp(z-1,w-2,'.##. #WL# #LN# #ML# .##.')
    a.stamp(x+1,y-8,MITT)
    p,q=a.arc(u,h,angle,4)
    a.stamp(p-2,q,'.##. #PP# .##.')

def fan(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    dance=state=='attack'
    if dance:
        y=(0,0,-1,-2,-3,-3,-2,-1,0,1,1,0)[i]
    boot(a,x,y,state,i)
    # Two streaming ribbons lag the dancer's turn.
    for j in (0,1):
        a.stamp(x-14+(j*2),y-10+3*j+round(sin(t-j)*2),'....######## ..##ECCCCCCC .#CCCAAAA### #CA###.... .##......')
    a.stamp(x-7,y-12,'....#######... ...#cbbcbbc#.. ...#bbcbbdc#.. ..#bbbcbddd#. ..#yggghhbb#.. .#bbcgbcbbbd# #cbbgbbcbbbd# #ddbgbcbbddd# .#dbcbbdddd#.. ..#########...')
    a.stamp(x-8,y-13,'.....####... ..###yygg#.. .#yyyyygg#. #yyyyggg#.. #gggghh#... .######....')
    a.stamp(x-6,y-21,'...#######... .##DDDWWWW##. #DDDWWWWWWWL# #DDWWWWW#### #DDWW##NNNNN# #bDW#NNNNNNN# #bWW#NNNNNNN# .#LW#NNNNNNN# ..#LW#######. ...##WLL#.... .....###.....')
    eyes(a,x+1,y-15,m)
    a.stamp(x-8,y-25,'..###.. .#pJD#. #pJDDD# #DDDDD# .#DDN#. ..###..')
    a.stamp(x-7,y-23+round(sin(t)), '....#.... .#.#u#.#. #oouuuoo# .#ouguo#. #uugyguu# .#oogoo#. .#uo#ou#. .##...##.')
    if dance:
        ang=(-44,-66,-103,-122,-80,-18,9,32,42,20,-8,-31)[i]
        spread=(12,20,34,49,64,63,60,55,43,30,16,12)[i]
    else:
        ang=-98 if state=='victory' else -44+round(9*sin(t))
        spread=54 if state in ('victory','block') else 14
    hx,hy=a.arc(x+3,y-8,ang,5)
    hy=min(-8,hy)
    rod(a,x+2,y-8,hx,hy,'b',1)
    for j in (0,1):
        for n in range(-spread,spread+1,2):
            z,w=a.arc(hx,hy,ang+n,10)
            if not j:
                a.line(hx,hy,z,w,'#',1)
            else:
                a.line(hx,hy,z,w,'b')
                a.line(*a.arc(hx,hy,ang+n,4),z,w,'g' if (n+spread)%20<6 else 'y')
                a.p(z,w,'W')
    a.stamp(hx-1,hy-1,MITT)


def ear(a,x,y,ang):
    z,w=a.arc(x,y,ang,8)
    rod(a,x,y,z,w,'W',2)
    a.line(*a.arc(x,y,ang,2),z,w,'F')
    a.p(z,w,'R')


def rocket(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    fire=state=='attack'
    if fire:
        x=(0,-1,0,0,1,-2,-4,-3,-3,-3,-2,0)[i]
        y=(0,0,1,2,2,-1,-2,0,2,2,1,0)[i]
    boot(a,x,y,state,i)
    a.stamp(x-9,y-10,'..#####. .#gppt#. #pgtrtt# #pgtJtt# .#tttt#. ..####..')
    a.stamp(x-5,y-11,'...#######.. ..#bbcccbc# .#ybbbdgdb# #ygybbgggb# #bybbbdbbb# .#bdggbhdb# .#bdbbdbbd# ..########..')
    ear1=(-134,-139,-148,-151,-141,-106,-101,-130,-188,-202,-173,-145)[i] if fire else -141+round(10*sin(t))
    ear2=(-91,-99,-107,-110,-101,-79,-63,-31,27,38,-18,-83)[i] if fire else -97+round(11*cos(t))
    ear(a,x-2,y-17,ear1)
    ear(a,x+2,y-17,ear2)
    pennon(a,x-5,y-15,t,6)
    a.stamp(x-6,y-19,'...#######... ..#WWWWWWW##. .#WWWacbccc# #acccbbbdbbb# #bbWWW######. #LWW#NNNNNNN# #LWW#NNNNNNN# .#LW#NNNNNNN# ..#LW#######. ...##WLL#... ....####....')
    eyes(a,x+1,y-13,m)
    a.stamp(x-3,y-7,MITT)
    a.stamp(x+5,y-7,MITT)
    if fire and i<=9 or state=='victory':
        bump=1 if fire and i==5 else 0
        u=10 if fire else x+10
        w=-4-bump
        rod(a,x+3,y-5,u,w,'p')
        a.stamp(u-6,w-2,'############# #gppppppppph# #ttttttttttr# .###########.')
        for n in (-4,4):
            a.stamp(u+n-2,w+1,'.###. #tpt# #pNp# #tpt# .###.')
        if not fire or i<5:
            a.stamp(u-3,w-13,'...#... ..#E#.. .#EEC#. #EyggC# .#CrC#. .#CEo#. .#CyC#. .#ygy#. .#CyC#. .#CCC#. .#####.')
        if fire and i in (3,4,5):
            a.stamp(u-7,w-7,'.u..y. ..g... .yWy.. .uge.. g...u.')
    else:
        a.stamp(x-10,y-18,'..#.. .#E#. #EEC# .#C#. .#y#. .#C#. .###.')


BOUGH="""
.....#####.....
...##uuggg#....
..#ouguuugg##..
.#ouuuuuuuuu#..
.#ouuooooougg#.
#EoooEoooouuo#.
#CCoEEEooEooo#.
.##CAAECCCC##..
...##CC##A#....
.....##..#.....
"""
MOSS="""
...####....
..#8877##..
.#8888777#.
#878777776#
#767766677#
.#6##66#6#.
..#..##.#..
"""


def ent(a,state,i):
    x,y,m=stance(state,i)
    t=phase(state,i)
    walk=state in ('walk','charge')
    swing=state=='attack'
    if swing:
        y=(1,0,-1,-3,-3,2,3,2,1,0,0,0)[i]
        x=(-1,-1,-2,-3,-2,2,3,3,2,1,0,0)[i]
    if state=='victory': y+=2
    if state=='death': y+=i
    for d in (-1,1):
        step=t+d*tau/4
        dx=x+7*d+(round(3*sin(step)) if walk else 0)
        dy=min(0,round(-4*cos(step))) if walk else min(0,y)
        rod(a,x+5*d,y-9,dx,dy-3,'t',3)
        a.stamp(dx-5,dy-5,'...#####... ..#ppppt#.. .#ppppttt#. #pttppttpt# #t#ttt#ttr# ###########',mirror=d==1)
    # Trunk fork and sunlit maple crown, offset over the trunk.
    for d in (-1,1):
        rod(a,x+d*3,y-17,x+10*d,y-27,'t',2)
        a.line(x+3*d,y-18,x+10*d,y-27,'p')
    wind=round(sin(t))
    a.stamp(x-18+wind,y-31,BOUGH)
    a.stamp(x+1+wind,y-34,BOUGH)
    a.stamp(x-12,y-35+wind,BOUGH,dict(E='o',C='o',u='g',g='y'))
    a.stamp(x-9,y-23,'...#############... ..#tpppppppppptt#.. .#ttppppppppppttt#. .#tppppp#######tt#. .#ppppp#NNNNNNN#tp# #tppppp#NNNNNNN#tp# #tppppp#NNNNNNN#pt# #ttptpt#NNNNNNN#pt# #ttptttt#######ptt# #Jtptppppppppppptt# #Jtttppppppppppttt# #Jttpppppppppptttt# #Jtttppppppppptttt# .#JtttpppppttttJt#. .#JJttttttttttJJJ#. ..##JJttttttJJJ##.. ....###########....')
    eyes(a,x+1,y-18,m,4)
    a.stamp(x-4,y-15,'...JJJJJ... ..JppPppJ.. .JpPPPPPpJ. JpPPJJJPPpJ JpPJpPPJPpJ JpPJPgPJPpJ JpPJpJJPPpJ .JpPPPPppJ. ..JpppppJ.. ...JJJJJ...')
    # Roof and hanging bronze bell rock in opposite directions as roots strike.
    bx=x+10+round(1.6*cos(t))
    by=y-32+wind
    a.stamp(bx-7,by,'...########... ..#bccacbcb#.. .#cbbcbbcbbb#. #cbbbbbbbbbbb# ############## ..#p#....#t#.. ..#p#....#t#.. ..#p#....#t#.. ..#p#....#t#.. ..#p#....#t#.. .#pptttttttt#. .############.')
    if swing and 5<=i<=7:
        a.stamp(bx-1,by+4,'..##..... .#yh#.... #gyyh#... #gyyyh#.. .#gghyy#. .#yyyh##. ..gh#.##. ..##.....')
        a.stamp(bx+8,by+5,'...g.. .g..g. ..y..g ..y..g .g..g. ...g..')
    else:
        a.stamp(bx-3+round(sin(t)*1.4),by+4,'..##.. .#yg#. #yggh# #yggh# #gggh# #yyyy# .#oh#.')
    for d in (1,-1):
        angle=(19,-5,-32,-63,-71,59,68,57,41,37,32,25)[i] if swing else (round(21+12*d*cos(t)))
        if state=='victory': angle=-67+round(10*sin(t))
        if state=='death': angle=14
        u=x+9*d
        v=y-14
        z,w=a.arc(0,0,angle,8)
        h=u+z*d
        k=min(-5,v+w)
        rod(a,u,v,h,k,'J',3)
        a.stamp(h-5,k-4,'...#####... ..#tpppt#.. .#ppppttt#. .#ppppttt#. #ppptptptt# #pttpttptt# #tt#tt#ttJ# .#t#tt#JJ#. ..#######..',mirror=d==1)
        a.stamp((u+h)//2-5,(v+k)//2-7,MOSS)
        if d==-1: a.stamp(u-2,v-3,'.###. #ygy# #bcb# #bdb# .#g#. ..#..')


ARTISTS=[frog,bat,dart,fan,rocket,ent]
CROPS=[(0,-11),(0,-12),(1,-14),(0,-15),(0,-14),(1,-20)]

if __name__=='__main__': render('grove',ARTISTS,CROPS)
