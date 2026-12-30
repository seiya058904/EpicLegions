"""Punched tickets, winged tokens and tiny heads in the station carriages."""
from landscape import Sheet
from heraldry import INK, CREAM, LIT, GOLD, BLUE
from math import sin, cos

PAPER='fff0be'
STRIPE='a8553d'
HONEY='ffb52d'
EDGE='542645'
PANEL='382340'
LIGHT='ffffed'
PALETTE={
    '#':INK,'g':HONEY,'y':'ffeb7d','w':LIGHT,'a':'87e6ff','s':'9289b7','c':'46c2fa',
    'b':'2554ad','d':'153769','r':'d93729','p':'ff8376','o':'ba571e','t':'865340',
    'l':'84dc47','v':'228667','m':'785a94','f':'c297ff','x':'604579','h':'e5dce2',
}


def stamp(d,x,y,art):
    for j,row in enumerate(art.split()):
        for i,v in enumerate(row):
            if v!='.': d.dot(x+i,y+j,PALETTE[v])


def ticket(size=126):
    """Deep notches with a one-pixel ink contour, in the style of a stowed rail pass."""
    wide=size>100
    height=28 if wide else 26
    d=Sheet(size,height)
    for y in range(height):
        v=min(y,height-y-1)
        p=max(0,5-v) if v<6 else max(0,4-abs(y-height//2))
        p=min(4,p)
        d.box(p,y,size-p*2,1,INK)
        if v>=1: d.box(p+2,y,size-4-p*2,1,STRIPE if y>height//2 else CREAM)
        if v>=2: d.box(p+3,y,size-6-p*2,1,HONEY)
        if v>=3: d.box(p+4,y,size-8-p*2,1,PAPER if wide else GOLD)
    for x,k in [(6,1),(size-7,-1)]:
        for y,h in [(3,1),(height-4,-1)]:
            d.line(STRIPE,x,y,x-3*k,y+3*h)
            d.line(LIT,x+k,y,x-2*k,y+3*h)
    if wide:
        for j in range(4,25,4): d.box(101,j,1,2,EDGE)
        d.box(34,5,65,18,PANEL)
        d.box(32,7,69,14,PANEL)
        d.box(32,8,1,12,EDGE)
        d.box(35,22,63,1,EDGE)
    else:
        for j in range(4,23,3): d.box(29,j,1,1,EDGE)
        for x in (32,60):
            d.box(x,2,27,22,INK)
            d.box(x+1,3,25,20,CREAM)
    return d


BELL="""
.....###.....
....#wwg#....
....#yyg#....
...###g###...
..#gyyygog#..
..#ywwyggo#..
..#ywygggo#..
..#yggggoo#..
.#yggggooog#.
#yyygggggggo#
#############
.....#g#.....
.....###.....
"""


def bell(pose):
    lamp=Sheet(20,20)
    for y,line in enumerate(BELL.split()):
        for x,v in enumerate(line):
            if v!='.': lamp.dot(x+4+round(pose*.22*y),y+3,PALETTE[v])
    if pose!=0:
        for side in [-1,1]:
            x=10+7*side
            lamp.line('e43a2b',x,4,x+2*side,6,x+2*side,8)
            lamp.line('fb894a',x-side,5,x+side,7,x+side,8)
    return lamp


def token(i):
    d=Sheet(28,18)
    if i<4:
        # The broad face of a ticket narrows twice as it spins around the seal.
        w=(7,4,1,5)[i]
        rot=(.1,.5,.65,-.47)[i]
        for a in range(-w,w+1):
            for b in range(-4,5):
                if abs(a)==w and not b: continue
                x=round(a*cos(rot)+b*sin(rot))
                y=round(-a*sin(rot)+b*cos(rot))
                col=INK if abs(a)==w or abs(b)==4 else (PAPER if b< -1 else GOLD)
                if w>3 and abs(a)<2 and abs(b)<2: col=STRIPE
                if w>3 and a==w-3 and b%2: col=INK
                d.box(x+14,y+9,2,2,col)
    else:
        for s in (-1,1):
            u=14
            h=-5 if i==4 else -2
            for j in range(3):
                x=u+s*(13-2*j)
                y=8+h+3*j
                d.poly(INK,u,8+2*j,x,y,x-s,y+3,u,12+2*j)
                d.line(CREAM,u,9+2*j,x-s*2,y+1)
                d.line('98e7ff',u,10+2*j,x-s*3,y+2)
        for size,c in [(5,INK),(4,GOLD),(3,'b5551d'),(2,HONEY),(1,LIGHT)]:
            d.egg(14,10,size,size,c)
        d.box(13,6,3,1,LIGHT)
    return d

FROG="""
....#y#y#y....
...##ggggg#...
..#cl###vac#..
.#lllvvvvlvv#.
#l##y##y###v#.
#v##y##y###v#.
#vv#######vv#.
#wwwwhhhvllv#.
.#hhhhhvvv##..
"""
ENT="""
....##ll###...
..##yllvlll##.
.#gllllllvvvl#
#gllllvvplvll#
.##vvvvvv####.
.t#ty##y#tt#..
.g#ty##y#tt#l#
.y#tttttto#lv#
..#twyyytt###.
"""
BAT="""
....#.....#...
..##f##..#f##.
.##sm#mm#fmpp#
.#mmssssmmppp#
#m#######mprr#
##y##y###mrr##
##y##y###mm#.#
#x######mx##..
.#wwfswfm#....
"""
FAN="""
..###....###..
.#mmx####mmx#.
.#xyxxxxxxgx#.
..##mxxxxrog#.
.#x#######ry#.
.#x#y##y#x#o#.
#gg#y##y#mx#..
#pyy####px#...
#ggpp##mmx#...
"""
RABBIT="""
..#h#..#ww#...
..#wh##wp#..#.
..#whwwp#..#p#
..#wwhh#..#rr#
.#rrrggg#.#gw#
#w#######ro#w#
##y##y##grr#g#
##y##y###ro#r#
.#hwwwssh##h#.
"""
MOLE="""
..###.###.....
.#gag#gag##...
.#gcbggcbogo#.
.#########gg#.
.#ty##y#ttgo#.
g##y##y#ttto#.
pwh#####ttt###
#wwhwwh#ttt#h#
.#hhhhhhttt#s#
"""
DART="""
.........##...
.....###ll#...
...#yyggv#....
..#yyggggg#...
.#ygggggogo#..
#oog########..
..##y##y##v#..
ggg#y##y##v#..
llvglllvvvv#..
"""
LION="""
......#gy###..
...###ggoggo#.
..#yygoyygggr#
#gyyyggygoogg#
#ggo######gro#
.#yy#y##y#goo#
.#g##y##y#gro#
#wwww#ghh#ggr#
.wwhhwwwgoorr#
"""
LAYER="""
.......#h###..
..####.#whhh#.
.#cbbb##shss#.
.#bbbgg##t##..
#ggggggb#t#...
.########t#...
.#y##y##ct#...
.#y##y##ww#...
..######w#....
"""
POST="""
......####....
.....#cbbb##..
....#bbygbbg#.
....#gyyyyyb#.
...#hwwwssh#..
...#w#wwwwh#..
.##yggwwhh#...
#yyyggggwh##..
.#oggggohh#w#.
"""
MIRROR="""
..#g#...#g#...
...#h#.#h#..a#
...###w##..#a#
..#wwwss###wc#
..#ws####awwc#
.#w#y##y#awcc#
.g##y##y#cca#.
#aag####ccaa#.
#wag#bb#bcc#..
"""
WELD="""
...#####.###..
..#yoog#.#g#..
.#yggooo##w#..
#g#######oo#..
#yyccgac#gg#..
#g#gggyg#gg#..
#gg##o##og##..
#go##o##ogo#..
.#ggggggogh#..
"""
SCOPE="""
...#g#....#gg#
...#poggggpgo#
..#gayggcgggo#
..#gcgoobbggo#
.#ggoooogooo#.
.#gg###gg###..
gg####y##y##..
gg#w##y##y##w#
ghwwwwwhhhww#.
"""
MAMMOTH="""
.......#gyg#..
.......#ggo#..
.....####h####
.#..#hhsshhhs#
#g##shssswhss#
#h#######shms#
#s##y##y##sms#
#h##y##y##smx#
.#hs#wwwssmx#.
"""
FACES=[FROG,ENT,BAT,FAN,RABBIT,MOLE,DART,LION,
       LAYER,POST,MIRROR,SCOPE,POST,WELD,MAMMOTH,SCOPE]


def window(face,step):
    d=Sheet(22,20)
    for j,k in enumerate((5,3,2,1)):
        d.box(k,j,22-k*2,1,INK)
        if j: d.box(k+2,j,22-k*2-4,1,CREAM if j<3 else GOLD)
    d.box(0,4,22,16,INK)
    d.box(1,5,20,14,BLUE)
    d.box(2,6,18,12,INK)
    d.box(3,7,16,10,PAPER)
    stamp(d,4,7+step,face)
    d.box(1,17,20,1,GOLD)
    d.box(2,18,18,1,HONEY)
    d.box(2,4,18,1,STRIPE)
    if not step: d.box(8,0,6,1,GOLD)
    return d


def decorate(sheet):
    sheet.paste(ticket(),0,712)
    sheet.paste(ticket(94),128,712)
    for i in range(6): sheet.paste(token(i),224+i*28,712)
    for i in range(3): sheet.paste(bell(i-1),400+i*20,712)
    for n,face in enumerate(FACES):
        assert len(face.split())==9 and all(len(s)<=14 for s in face.split()),face
        for step in (0,1): sheet.paste(window(face,step),22*n,740+20*step)
