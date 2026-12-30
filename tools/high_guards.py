"""Hand keyed regalia for the Cloud Court, in the standard 64 by 52 combat cell."""
from math import sin,cos,pi,radians
from auxiliaries import stance
from units import eyes

ROYAL={
    'I':(255,250,223),'w':(255,230,181),'m':(217,178,162),'n':(139,101,127),
    'q':(74,55,106),'l':(104,87,154),'s':(167,146,223),'K':(54,38,79),
    'O':(255,216,58),'A':(216,111,39),'G':(150,59,39),'J':(102,38,67),
    'f':(249,84,80),'F':(236,36,59),'R':(169,21,64),'D':(60,28,54),
    'Y':(255,253,142),'P':(138,84,153),'V':(201,145,231),'X':(132,165,255)
}
# 20 distinct frames across attack + charge, indexed by the gameplay clock.
BEFORE=(0,1,3,5,7,9,11,13,15,17,18,19)
BETWEEN=(2,4,6,8,10,12,14,16)


def timekey(state,i):
    if state=='attack': return BEFORE[i]
    if state=='charge': return BETWEEN[i]
    return -1


def pivot(a,x,y,data,cx,cy,degrees,swatch=None):
    # Integer-grid inverse lookup. The art is packed once, never rotated at runtime.
    rows=data.split()
    w=max(map(len,rows))
    h=len(rows)
    u=cos(radians(degrees))
    v=sin(radians(degrees))
    extent=max(w,h)+5
    for j in range(-extent,extent):
        for i in range(-extent,extent):
            px=round(i*u+j*v+cx)
            py=round(-i*v+j*u+cy)
            if py<0 or py>=h or px<0 or px>=len(rows[py]): continue
            c=rows[py][px]
            if c!='.': a.p(x+i,y+j,swatch.get(c,c) if swatch else c)


def disc(a,x,y,r,colors):
    for u in range(-r,r+1):
        for v in range(-r,r+1):
            size=round((u*u+v*v)**.5)
            if size<=r: a.p(x+u,y+v,colors[min(len(colors)-1,r-size)])


def strip(a,x,y,r,h,colors):
    a.line(x-r,y,x+r,y,'#')
    for k in range(1,h-1):
        a.line(x-r,y+k,x+r,y+k,'#')
        a.line(x-r+1,y+k,x+r-1,y+k,colors[0])
        a.line(x-r+2,y+k,x+r-4,y+k,colors[1])
        a.line(x-2,y+k,x+2,y+k,colors[2])
    a.line(x-r+1,y+h-1,x+r-1,y+h-1,'#')


def quill(a,x,y,s,angle,length=11,light=True):
    # The outside feather leads the short inside feathers by one beat.
    for j in [2,1,0]:
        start=x+j*s
        dy=y+2*j
        theta=radians(angle+6*j)
        r=length-j*2
        for layer,c in [(3,'#'),(2,'m' if light else 'q'),(1,'I' if light else 'l')]:
            for i in range(r):
                p=start+round(i*s*cos(theta))
                q=dy+round(i*sin(theta))-(1 if layer==1 else 0)
                a.line(p,q,p,q,c,min(layer,r-i-1+int(layer==3)))


# Black and ivory chess knights are cast from the same mould.
KNIGHT="""
.....#.....
...##I##...
..#IIIm##..
.#Imm#II##.
.#mwwIIww#.
##wIIIwwmm#
#wIIIIwmmm#
#wII#wmmw#.
#wI#.##mm#.
#wII#..##..
#wIIw#.....
#mwwww#....
#mwwwww#...
#########..
"""
PARAPET="""
.#####..#####..#####.
#IIIII##IwwII##IIwwm#
#IwwIw##IwwIw##Iwwmm#
#IwwIw##IwwIw##Iwwmm#
#IwwIwwwwwmwwwwwwmmm#
#Iwwwwwwwwwwwwwmmmmm#
.#wwwwwwwwwwmmmmmmn#.
..#################..
"""
TOWER="""
..#############..
..#nmmmmmmnnnn#..
..#wwwwwwwwwwm#..
..#IIw#########..
..#II#NNNNNNNN#..
..#Iw#NNNNNNNN#..
..#Iw#NNNNNNNN#..
..#ww#NNNNNNNN#..
..#wm##########..
.##mwwwwwwwwww##.
#OYYYYOOOOOOOOAg#
#gggggggggggAhhG#
.###############.
"""


def rook(a,state,i):
    a.colors=a.colors|ROYAL
    t=timekey(state,i)
    x,y,m=stance('attack' if t>=0 else state,min(11,t//2) if t>=0 else i)
    x=0 if state!='hit' else -1
    bob=round(1.6*sin(i*pi/3))
    wing=round(-32+27*cos(i*pi/3))
    lift=0
    squash=0
    push=0
    if state=='walk':
        bob=(0,-1,-2,-1,0,1,1,0)[i]
        wing=(-40,-58,-49,-20,6,18,9,-13)[i]
    if t>=0:
        # Compression, ascent, impact at key 9, an overshoot and recovery.
        bob=[0,1,2,2,0,-2,-4,-5,-3,3,3,1,-1,-2,-1,0,1,1,0,-1][t]
        squash=[0,1,2,3,1,0,0,0,0,5,4,3,1,0,0,1,1,0,0,0][t]
        wing=[-23,-17,-8,14,-18,-53,-70,-58,-15,24,14,1,-26,-38,-51,-55,-49,-37,-21,-15][t]
        lift=[0,0,1,2,3,2,1,0,-2,-7,-5,-1,2,1,0,-1,0,0,0,0][t]
        push=1 if t in [7,8,9,10,11] else 0
    if state=='death':
        bob=min(3,i)
        squash=i*2
        lift=(0,-4,-1,4,8)[i]
        wing=6+i*4
        push=2
    if state=='victory': bob=(0,-4,-2)[i]
    if state=='hit': bob=-1+i
    y=-17+bob
    lean=0
    if t>=0: lean=[0,-4,-8,-12,-11,-5,0,5,12,0,0,4,2,-3,-5,-2,1,0,0,0][t]
    elif state=='walk': lean=(3,4,5,4,2,0,-1,0)[i]
    elif state=='death': lean=-6*i
    elif state=='idle': lean=(-2,0,1,2,0,-1)[i]
    elif state=='hit': lean=-12+3*i
    elif state=='victory': lean=6-i*7
    for s in [-1,1]: quill(a,17*s,y+1,s,wing+s*lean,12)
    # Tapered, checkerboard body.
    for j in range(13):
        w=8+j//3
        a.line(-w-1,y-7+j,w+1,y-7+j,'#')
        for u in range(-w,w+1):
            mark=(u+10)//4+j//4
            shade=0 if u<4 else (1 if u<8 else 2)
            col=['I','w','m'][shade] if mark%2 else ['b','d','d'][shade]
            a.p(u,y-7+j,col)
    for s in [-1,1]:
        u=s*(13+push)
        z=min(-15,y+lift-10+round(lean*.17*s)+(1 if s<0 else 0))
        a.stamp(u-5,z,KNIGHT,{'I':'s','m':'K','w':'q'} if s==1 else {},s<0)
        strip(a,u,z+13,6,5,'Agy')
        a.line(u-4,z+16,u+4,z+16,'#')
    joint=y-5+squash
    off=round(lean*.23)
    pivot(a,x,joint,TOWER,8,12,lean)
    eyes(a,x-1+round(lean*.12),joint-7,m,5)
    pivot(a,x+off,joint-11,PARAPET,10,7,lean)
    if state=='death':
        for j in range(i+1):
            a.line(x-j,y-21+squash+j,x-2-j,y-19+squash+j,'n')
    a.stamp(x-8,y+8,"""
.###############.
.#AhhbbbbbbbhhA#.
..#AhbbcccbbhA#..
...##hbbAbbA##...
.....##ggg##.....
.......#y#.......
........#........
""")
    strip(a,x,y+5,15,5,'AgY')
    a.line(-12,y+6,11,y+6,'Y')
    if t in [6,7,8,9,10]:
        a.line(-2,y+8,3,y+8,'I')
        a.line(0,y+6,0,y+10,'I')

PLUME="""
.........######..........
.......##slllll##........
......#sllqqqqlll#.......
.....#llqqKKKKqqll##.....
....#llqKKNNNNKKKqqq##...
..##llKKNNNNNNNNKKKKqq#..
##KlllqNNNNNNNN#####qqq#.
.#KllqKNNNNNNN#sssll##qq#
..#qqKNNNNNNNN#slllqq###.
.##llKNNNNNNNN#llqqqKKK#.
#.KKqqKNNNNNNN#qqqKKK###.
...#KKqKKNNNKKN########..
..#qqKKKqqKKKNNN#........
.####KKKqKKNNNN#.........
.....######NNN#..........
..........####...........
"""
COAT="""
........###########......
.....###qqqqqqqqqll#.....
...##qqqKKKqqqqqqqql##...
..#qqqKKKKKKKKqqqqqqls#..
.#qqKKKKKKKKKKKKKKqqll#..
.#qKKKKKKKKKqKKKKKKKKqK#.
#qKKKKKKKKqqqKKKKKKKKKK#.
#qKKKKKKKqlqqKKKKKKKKKKK#
#qKKKKKKqlqqKKKKKKKKKKKK#
#KKKKKKqlqqKKKKKKKKKKKKK#
#KKKKKqqqKKKKKKKKKKKKKKK#
#KKKKKKKKKKKKKKKKKKKKKKK#
.#KKKKKKKKKKKKKKKKKKKKK#.
.#KKKKKKKKKKNNNNNNNNKN#..
..#KKKKKKKKKNNNNNNNNN#...
...#KKKKKKKNNNNNNNNN#....
....##KKKNNNNNNNNN##.....
......####NNNNN###.......
..........#####..........
"""
LANTERN="""
.....###.....
....#ygg#....
.....#g#.....
...##ggg##...
..#YOOOgAh#..
.###########.
.#g#YYIY#g#..
.#g#YYIY#g#..
.#g#yyIY#g#..
.#A#OOOO#A#..
.###########.
..#OgOgOgh#..
...#######...
.....#g#.....
......#......
"""
PRINCE="""
......##......
.....#yy#.....
##...#gg#...##
#y#..#gg#..#g#
#yg##gOgg##gA#
.#ygggffgggA#.
.#yggFRRgggA#.
.#gyggghgggA#.
..##########..
"""
GHOST="""
..###.....
.#IIi#....
#II#II#...
#IIIIII#..
.#IIwwII##
..##wwmww#
....#####.
"""


def raven_pinions(a,x,y,angle,flare,far=False):
    for j in [3,2,1,0]:
        stroke=angle+9*j
        radius=20-2*j
        ex=x-round(radius*cos(radians(stroke)))
        ey=y+round(radius*sin(radians(stroke)))+j
        ex=max(-30,ex)
        ey=min(0,max(-44,ey))
        for k,c in [(3,'#'),(2,'K'),(1,'q' if far else 'l' if j%2 else 'P')]:
            dx=round((ex-x)*(.92 if k!=3 else .94))
            a.line(x,y+j-2,x+dx,ey-1,c,k)
        a.line(x,y+j-3,ex+2,ey-3,('q' if far else ('X' if flare else 's')) if j<2 else 'P',0)
        a.line(ex,ey-1,ex+3,ey,'#')
    disc(a,x,y,5,'#qlqK')


def raven(a,state,i):
    a.colors=a.colors|ROYAL
    t=timekey(state,i)
    x,y,m=stance('attack' if t>=0 else state, min(11,t//2) if t>=0 else i)
    wing=19
    arc=round(3*sin(i*pi/3))
    jump=0
    beak=0
    dip=0
    if state=='walk':
        wing+=round(6*sin(i*pi/4))
        arc=[0,2,4,2,-1,-3,-4,-3][i]
    elif t>=0:
        wing=[16,20,22,22,17,3,-18,-35,-55,-64,-58,-38,0,22,36,34,29,25,20,17][t]
        arc=[0,-1,-3,-4,-4,-3,-1,1,3,4,4,3,1,-1,-3,-4,-3,-2,-1,0][t]
        beak=[1,2,3,4,3,1,-2,-4,-5,-6,-5,-3,-2,-1,1,3,2,1,0,0][t]
        x=clampi(x,-2,1)
        jump=[0,1,1,2,2,1,-1,-2,-3,-3,-2,0,1,2,1,1,0,0,0,0][t]
        y=0
    elif state=='death':
        dip=i*2
        x=max(-2,x)
        y=0
        wing+=3*i
        beak=i
        arc=-i
    elif state=='victory':
        y=max(-3,y)
        wing=-36+i*22
    bob=y+jump
    # Legs cross and take the weight at different times.
    for k in [0,1]:
        dx,dy=(0,0)
        if state=='walk':
            j=(i+4*k)%8
            dx=[3,2,0,-2,-3,-1,1,3][j]
            dy=[0,0,0,0,0,-3,-4,-2][j]
        px=x+dx-7+k*10
        foot=dy+min(0,jump)
        a.line(x-6+k*8,bob-8,px,foot-2,'#',2)
        a.line(x-6+k*8,bob-8,px,foot-2,'l',1)
        a.stamp(px-3,foot-3,'..####.... .#lll###.. #llll#ql#. ##########')
    if -43<wing<1 or t in (7,8,9,10): raven_pinions(a,x+4,bob-19,wing-17,False,True)
    for j in range(3):
        a.line(x-8,bob-11-j*2,max(-29,x-23+j*3),-4-j*3,'#',3)
        a.line(x-7,bob-11-j*2,max(-29,x-22+j*3),-5-j*3,'q',2)
        a.line(x-8,bob-12-j*2,max(-29,x-21+j*3),-6-j*3,'l')
    base=bob+min(4,dip)
    a.stamp(x-13,base-23,COAT)
    raven_pinions(a,x-6,base-16,wing,t in (7,8,9))
    hx=x+6+(1 if t>4 and t<10 else 0)
    hy=max(-39,bob-33+beak+dip)
    # Pendulum pinned to the tip, with extra slack on the return.
    hook=hx+12
    ly=min(-15,hy+13+max(0,2-abs(arc)))
    lx=hook+round(arc*.62)
    if state=='death' and i>=3:
        pivot(a,15,-5,LANTERN,6,7,-80)
    else:
        a.line(hook,hy+10,lx,ly+2,'#',1)
        a.line(hook,hy+11,lx,ly+2,'g')
        pivot(a,lx,ly,LANTERN,6,0,-arc*5,{'Y':'i','O':'Y','g':'y'} if 6<=t<=10 else None)
    a.stamp(hx-10,hy,PLUME)
    if 7<=t<=10:
        a.line(hx+7,hy+10,hx+13,hy+13,'#',1)
        a.line(hx+8,hy+10,hx+12,hy+12,'l')
        a.line(hx+7,hy+9,hx+11,hy+10,'R')
    if m=='sleep': a.line(hx-1,hy+7,hx+2,hy+7,'g')
    elif m=='happy': a.stamp(hx-1,hy+5,'.yy. y..y')
    else:
        a.line(hx,hy+5,hx,hy+7,'O',1)
        a.line(hx,hy+4,hx,hy+6,'Y')
        if m=='strike': a.line(hx-2,hy+4,hx+2,hy+5,'K')
    if state=='death':
        pivot(a,hx+[0,6,12,15,16][i],[-32,-36,-26,-14,-4][i],PRINCE,7,5,[0,15,29,56,10][i])
    else: pivot(a,hx-3,hy+2,PRINCE,7,8,-8+arc*2)
    # Ribbon and the white ghost leave at different speeds.
    collar=min(-8,base-17+int(beak/2))
    for j in range(2):
        ty=max(-36,collar-6-j*4+round(3*sin(i*.8+j*2)))
        a.line(x+4,collar,x-14-j*2,ty,'#',3)
        a.line(x+4,collar,x-14-j*2,ty,'d',2)
        a.line(x+4,collar-1,x-14-j*2,ty-1,'b',1)
        a.line(x+4,collar-2,x-13-j*2,ty-2,'c')
    disc(a,x+2,collar,4,'#AgyJ')
    if state!='death':
        a.stamp(x-15,min(-27,collar-9+round(cos(i*.82)))-int(6<=t<=11)*6,GHOST)
        if 8<=t<=11: a.line(x-14,collar-19,x-16,collar-21,'#')
    elif i>=3: a.stamp(x-13,-14,GHOST,{'#':'q'})


def clampi(value,low,high):
    return min(high,max(low,value))

FIST="""
.......#######...
.....##IYY#YYO#..
....#IYYO#YOOOg#.
...#IYOOO#OOggg#.
.###YOOOg######..
#I#YOOOgg#YYOOO#.
#w#YOOggg#OOgggg#
#I#OOgggg#ggggAA#
#w#Oggggg#######.
#m#gAAgA#YYOOOO#.
.#m#gAA#OOggggg#.
..##gAA#ggggAAA#.
....###g#######..
.......##........
"""
PAULDRON="""
....########....
..##IIIIIwwm##..
.#IIwwwwwwwmm##.
#Iwwwwwwmwwnmm#.
#wwmwwwwnnmmnnn#
#wwgOgggggggggg#
#YOOOOOOggggAAA#
.##############.
"""
GORGET="""
.####################.
#IwwOYYYYYOOOOOOgggmm#
#Iwwwwwwwwwwwwwwwwwmn#
.#IwIwwwwwggwwwwwwmn#.
..#wIwwwgYffgAwwwmm#..
...#wwwgYifFFgAwmm#...
....#wwgYfFFFRgmm#....
.....#wwgFFRRgmn#.....
......#mmgRRgmn#......
.......#mmggmn#.......
........#mnnn#........
.........####.........
"""
BOOTS="""
..#########..
.#nnwwwwmm##.
#nwwwwwggOgg#
#nmwwmgOYYOgg#
#nmmmnggggghh#
.###########.
"""
FACE="""
.....########....
....#NNNNNNNN#...
...#NNNNNNNNNN#..
...#NNNNNNNNNN#..
...#NNNNNNNNNN#..
.###NNNNNNNNNN###
#IwwwwwNNNNNwwII#
#WIwwwwmmNNwmIIw#
.#IIwwwwwMIIwwm#.
..##mmwwwmmwm##..
....#########....
"""


def monarch(a,state,i):
    a.colors=a.colors|ROYAL
    t=timekey(state,i)
    x,y,m=stance('attack' if t>=0 else state,min(11,t//2) if t>=0 else i)
    boot=0
    wing=-23+round(8*sin(i*pi/3))
    # The hands take flight after key 2. Game and effects share the return at key 15.
    if t>=0:
        x=[0,-1,-2,-1,0,1,1,1,2,3,2,1,0,0,-1,-2,-2,-1,0,0][t]
        y=[0,1,2,3,2,1,1,1,2,5,4,3,1,0,0,2,2,0,-1,0][t]
        wing=[-18,-14,-8,-14,-24,-34,-44,-54,-52,-13,-7,-14,-23,-29,-32,-18,-20,-28,-26,-22][t]
        boot=1 if 3<=t<=13 else 0
    if state=='victory': y=[0,-3,-1][i]
    if state=='death':
        x=-i
        y=[0,3,8,12,16][i]
        if i>=3:
            a.stamp(-14,-7,BOOTS)
            a.stamp(2,-8,BOOTS)
            a.stamp(-10,-12,FACE)
            a.stamp(13,-9,PRINCE)
            a.line(-2,-8,1,-6,'Y')
            a.line(-2,-6,1,-8,'Y')
            quill(a,-6,-9,-1,-51,9)
            return
    for j in range(2):
        s=1 if j else -1
        u=(7+boot)*s
        v=min(0,y)
        if state=='walk':
            k=(i+4*j)%8
            u+=[3,1,-1,-3,-4,-1,2,4][k]
            v=[0,0,0,-1,-3,-5,-4,-1][k]
        a.line(x+s*4,y-14,u,v-4,'#',4)
        a.line(x+s*4,y-14,u,v-4,'q',2)
        disc(a,u,v-7,4,'#nmw')
        a.stamp(u-6,v-5,BOOTS)
    # Cape and shoulder rings sit behind the gold sockets.
    a.stamp(x-10,y-24,"""
....############....
..##bbbbbbbbbbbb##..
.#bbbbcccccbbbbbb##.
#dbbcccccbdbbbbbbbd#
#dbbcbbbdddbbbcbbbd#
#dbbbbdd##dbbbcbbbd#
#dbbbd#..#dbbccbbbd#
#dbbd#....#dbbcbbbd#
#dbbd#....#dbbcbbbd#
#dbbd#....#dbbcbbbd#
#dbd#......#dbbcbbd#
#ddg#......#dbbcbbd#
#ggg#......#dbbbggg#
#####......#########
""")
    for s in (-1,1):
        disc(a,x+10*s,y-21,7,'#nmw')
        quill(a,x+s*12,y-26,s,wing,11)
    a.stamp(x-11,y-24,GORGET,{'F':'I','f':'Y'} if t in [5,6,7,8,9] else None)
    head=x+2+(1 if t in [8,9,10] else 0)
    hy=y-34
    a.stamp(head-8,hy,FACE)
    eyes(a,head-1,hy+3,m,4)
    ty=hy-(11 if state=='death' else 7)
    pivot(a,head-1,ty+7,PRINCE,7,7,(-i*10 if state=='death' else (3 if state=='walk' else -3)))
    for j in (1,0):
        s=j*2-1
        u=x+12*s
        v=y-20
        opening=3<=t<15
        if opening:
            u=x+13*s
            v=y-20-round(5*sin((t-3)*pi/12))
            a.line(x+9*s,y-21,u,v,'#',3)
            a.line(x+9*s,y-21,u,v,'q',1)
            disc(a,u,v,4,'#AgGN')
            a.p(u,v,'I' if t==9 else 'N')
            continue
        off=round(2*sin(i*pi/4)*s) if state=='walk' else 0
        px=15*s+off
        py=-13+abs(off)+y
        rotate=-s*12
        if t>=0:
            px=(15+{0:-1,1:1,2:4,15:5,16:2,17:0,18:-1,19:0}[t])*s
            py=y+(-16-abs(t-9) if t in [2,15] else (-16 if t in [1,16] else -12))
            rotate=s*(15 if t in [2,15] else -6)
        elif state=='victory':
            px=17*s
            py=-31-i*2
            rotate=s*6
        elif state=='death':
            px=(16+i*2)*s
            py=-15+i*3
            rotate=i*s*26
        elif state=='hit':
            px=16*s
            py=-16+2*i
            rotate=-13+i*10
        elif state=='idle':
            py+=round(s*sin(i*pi/3))
        a.line(u,v,px,py-4,'#',4)
        a.line(u,v,px,py-4,'q',2)
        a.stamp(px-8,py-9,PAULDRON)
        hand=FIST if s<0 else ' '.join(row[::-1] for row in FIST.split())
        pivot(a,px,py+2,hand,8,7,rotate)
