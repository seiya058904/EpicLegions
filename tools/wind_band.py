"""Ten performers for the five Cloud Court scores. Feet share the pause ribbon."""
from high_guards import ROYAL, pivot, disc
from units import COLORS, Pixels

PAW='.##. #IW# #wm# .##.'
SHOE='.##.. #wIg# #####'
FACE='..#######.. .#NNNNNNN#. #NNNNNNNNN# #NNNNNNNNN# #NNNNNNNNN# .#NNNNNNN#. ..#######..'
HOOD='....######.... ..##WIIIIW##.. .#WIIIIIIIIW#. .#IIIIIIIIIIW# #WIIII######## #wwI##NNNNNNN# #wwI#NNNNNNNN# .#ww#NNNNNNNN# .#mw#NNNNNNNN# ..#mw#NNNNNN#. ...##W######.. ....######....'
FLOWER='..##... .#iZ### #iZZZi# #ZZfZZ# .#fOf#. #iZfZZ# #ZZ#iZ# .##.##.'
HORN='...........##. ..........#YO# ..........#IOg# .........#YggA# ........#OO##A# ...#######g#.#. ##ygOOgggOg#... #ggg###AAgg#... .##g#YOg#Og#... ..#g#g#g#OA#... ..#gg#gg#g#.... ...#gg#OgA#.... ....#ggg##..... .....###.......'
BELL='..##... .#yOg#. .#IOg#. .#yOg#. #IOggA# #ggggA# .##g##. ...#...'


def baton(a,x,y,u,v,c='g'):
    a.line(x,y,u,v,'#',1)
    a.line(x,y,u,v,c)


def eyes(a,x,y,i,width=4):
    for u in (x,x+width):
        if i==5: a.line(u-1,y+1,u,y+1,'Y')
        else: a.line(u,y,u,y+1,'Y')


def swallow(a,i,y,t):
    y-=(0,0,1,2,1,0)[i]
    # Forked blue silk streams behind the pipes; wings beat on the upstroke.
    baton(a,-5,y-8,-11,y-6-t,'b')
    baton(a,-11,y-6-t,-15,y-7-t,'c')
    for x in (-4,2): a.stamp(x,y-3,'..#.. ..#.. .###.')
    a.stamp(-6,y-12,'.#########.. #LIIWIIIL#.. #LWWWWWLL#.. #dccbbcbd##. .#bbbdbbdb# .#LIIWWIW#.. .#LIWIIWL#.. #IIIIWWLL#.. #WIIWWWL#... .#LLLLL#.... ..#####.....')
    a.stamp(-10,y-22,'##................ .#b###............ .#cbbb####..##.... ..#cbbbbbb##IW#... ...#cbbbbbbIII##.. ....#bbcbbIIIIIW#. ...#bcbWIII##IIIO# ##.bcbWIIIIIIIIgO# #IWbWIII########gg# .#IWII##NNNNNNNN## ..#WI#NNNNNNNNNN#. ...#W#NNNNNNNNNN#. ....##NNNNNNNNNN#. .....##NNNNNNNN#.. .......########...')
    eyes(a,0,y-12,i)
    wing='##...... #IW##... #WIII##. .#WIIII# .#IWIIW# ..#WLW# .##WL# .#WL# ..##.'
    pivot(a,-4,y-8,wing,6,4,(4,-22,14,25,11,0)[i])
    a.stamp(8,y-10-t//3,'.###. #IIW# .#IW# ..##.')
    a.stamp(0,y-9,'########### #YYYOYYOYY# #AggAggAgg# #Og#Og#Og#. #yg#yg#Og#. #yg#yg#Og#. .###Og#Og#. ....###Og#. .......###.')
    a.stamp(-2,y-8-(i%3)//2,PAW)


def fox(a,i,y,t):
    for x in (-3,2): a.stamp(x,y-2,SHOE)
    pivot(a,-5,y-4,'....####...... ..##IIW#...... .#IIIII#...... #IIIIWW#...... .#WIWgg#...... .#gIggg#...... .#gOOgg#....## ..#gOOOg####g# ...#gOOOOggg# ...##ggggAA# .....######',10,8,(0,10,25,14,5,-6)[i])
    a.stamp(-6,y-12,'.###########. #bcbbdbbbccbd# #dddbddbddddd# .#yyyyyyyygg# .#bbbcbbcbbd# ..##########.')
    a.stamp(-8,y-22,'##..........##.. #g#........#g#.. #Og##.####ggg#.. #OIOg#IOOOgIg#.. #OIIgIIOOIWIg#.. #OgWIIWIWIIIg#.. #gWIIfFIIIFII#.. #gWIFIIIIIIFIW#.. .#gIIWIIIIIWIW#. .#gIW##########. ..#I#NNNNNNNNN#. ..#W#NNNNNNNNN#. ...##NNNNNNNNN#. ....##NNNNNNN#.. ......#######...')
    eyes(a,-1,y-11,i)
    spread=(0,2,4,3,1,0)[i]
    u=-3-spread
    v=3+spread
    for x in range(u,v):
        a.line(x,y-8,x,y-1,'#')
        a.line(x,y-7,x,y-2,'O' if x%2 else 'A')
        if x%2: a.p(x,y-7,'Y')
    if not spread:
        a.stamp(-3,y-8,'####### #cbbbd# #bbybb# #byOyb# #bbybd# #dbbbd# #ddddb# #######')
    for x in (u-2,v):
        a.stamp(x,y-8,'#### #yO# #cb# #bX# #bc# #bd# #yg# ####')
        a.stamp(x+(-2 if x<0 else 2),y-6,PAW)


def rook(a,i,y,t):
    pivot(a,-3,y-10,'.####### ...#yfFF# ..#fFFr# ..#fFFR# .#FFFFr# #fFFRR#. #FFRR#.. #RR##... .##.....',6,0,(0,6,17,12,4,-6)[i])
    for x in (-4,4): a.stamp(x,-2,SHOE)
    a.stamp(-7,y-13,'.############. #gyygggggggyg# #ggAAAAAAAggA# .#WwwWwWWwwW#.. .#IIIIIIIIIW#.. ..#Lwwwwwmm#... ...########....')
    a.stamp(-7,y-22,'####.####.#### #II#.#II#.#II# #II###II###II# #IIIIIIIIIIIW# #wwwwwWWwwwwm# .#mmmmmmmmmm# .#IIWIIIIIIW# .#II######### .#IW#NNNNNNN# .#IW#NNNNNNN# .#wW#NNNNNNN# ..#w#NNNNNNN# ...#wIIIIIII#. ....#wwwwww#.. .....######...')
    eyes(a,0,y-13,i,3)
    for x in (-8,9):
        a.stamp(x,-5,'#### #gA# #gA# #gA# #AA# ####')
    a.stamp(-10,-8,'######################## #I#II#II#II#II#II#II#II# #IIWIIWIIWIIWIIWIIWIIWW# #yyyyyyyyyyyyyyyyyyyggg# #gggggggggggggggggggggA# .######################.')
    for x in range(-8,12):
        for z in range(3):
            a.p(x,z-4,'F' if (x//2+z//2)%2 else 'I')
    a.line(-8,-1,11,-1,'#')
    for s,offset in enumerate(((0,3,0,2,0,1),(2,0,4,0,3,0))):
        x=(-6+t if not s else 7-t//2)
        v=-10-offset[i]
        baton(a,(-5 if not s else 5),y-9,x,v+1,'m')
        a.stamp(x-2,v,'.###. #III# #IWw# .#.#.')
        if not offset[i]: a.line(x-1,-6,x,-6,'g')


def knight(a,i,y,t):
    pivot(a,-5,y-11,'......#### ..##.##FF# ..#I##IIF# .#IIFFII# .#FFIIFF# #IFFIIF#. #FIIF##.. #FI##.... .###.....',8,0,(0,8,12,8,-6,0)[i])
    a.stamp(-6,y-12,'.#######. #qlqqqKq# #qqqqKKK# #KlqqqqK# .#KKKKK#. #qqlqKKK# #qlqqqKK# #qqqqKKK# .#qq#KK#. #IIW#IIW# #mww#wmm# #####.###')
    for foot in (-6,-2):
        a.line(foot+1,y-4,foot+1,-2,'#',2)
        a.stamp(foot,-2,SHOE)
    a.stamp(-9,y-20,'....#######.... ...#IIllqqq##.. ..#IIqqqqqqqq#. .#IIqqqqqqyqqq# #WIIqqqqqKqqqq# .#IIqqq######## ..#Iqqq#NNNNN#. .#IIqqq#NNNNN#. #WIIqqqq#NNNN#. #wwIqqqq#NNN#.. .##wqKKKK###... ...######......')
    baton(a,-4,y-11,-12,y-11-t//2,'F')
    a.stamp(-14,y-12-t//2,'.###. #fFF# #FR#. ###..')
    a.stamp(-6,y-24,'...##..##. #.#YO##y# #g#OOggg# #gOOgggg# .#ggggA#.. ..#####...')
    eyes(a,0,y-14,i,2)
    a.stamp(0,-12,'....####... ...#YggA#.. ..#ygOggA#. ..#OggggA#. ..#ggggA#.. ...#ggg#... ..#OgggA#.. .#yOggggA#. #yOggggggA# #OgggggggA# #gggggggAA# .#ggggAAA#. ..#######..')
    a.line(4,-2,4,1,'#')
    baton(a,4,-2,10,-18,'G')
    a.stamp(8,-20,'.##. #Og# #gg# .##.')
    a.stamp(6,-14-t//2,PAW)
    hand=(-5,-3,0,1,-2,-4)[i]
    baton(a,hand,-9-t//2,hand+13,-4-t,'I')
    a.stamp(hand-2,-11-t//3,PAW)


def crane(a,i,y,t):
    pivot(a,-3,y-10,'....##...... ...#fF#..... ..#fFF##.... .#FR#fFF###. #FR#.##FFFR# #R#....##R## .#.......#..',10,3,(1,12,23,10,1,-4)[i])
    pivot(a,-2,y-12,'.......#### .....##jaT# ....#jaajH# ...#jajjjH# ..#jajjTH#. ##jajjTH#.. #ajjTTH#... .#jjH##.... ..###......',9,0,(6,16,24,18,1,-7)[i])
    for x in (-2,2): a.stamp(x,y-3,'#.. #.. ###')
    a.stamp(-4,y-10,'.########. #jTIIIIIH# #HjTIWIW#.. #IHjaTjH#.. #IIHHHIW#.. #IIWIIWW#.. #WIIWIIW#.. #WWWWLWW#.. .#LLLLL#... ..#####....')
    a.stamp(-6,y-19,HOOD)
    eyes(a,0,y-13,i)
    a.stamp(5,y-16,'..##.... ##yO##.. #yOOgg## .#######')
    a.stamp(-5,y-23,'...#####.... ..#Zffff##.. .#ffFFFFf#.. #FFR######.. #RR#........ .##.........')
    baton(a,-5,y-20,-12,y-22+t//2,'F')
    a.stamp(-14,y-23+t//2,'.###. #fFF# #F### .#...')
    v=y-10-(t//2)
    baton(a,-1,y-10,14,v,'O')
    a.p(13,v,'R')
    a.p(9,v,'A')
    pivot(a,13,v+1,'.##. #gA# .#.. #fF# #FR# #R#.',1,0,t*4)
    a.stamp(-5,y-10,'.#####.. #WIIWW## #WIIIW# .#WIIW# ..#WW# ...##..')
    a.stamp(6,y-10-t//3,'.####. #IIIW# #WWWW# .#LW#. ..##..')


def blossom(a,i,y,t):
    pivot(a,-3,y-10,'.......####. ......#FfFR# .....#fFFFR# ....#fFFFR#. ...#fFFFR#.. ..#FFIIIR#.. .#IIFOfW#... #IIWfW##.... #wwWW#...... .####.......',8,1,(2,6,16,9,4,-4)[i])
    a.stamp(-5,y-13,'.##########.. #FRRIIIIIRR# #fFFRIIIRFF# #FFRIRIRRFF# #FRIIRIRRFR# #RIIRRRRFRR# #RRRfFFfRRR# #ffffRRRFFR# .##########.')
    a.stamp(-8,y-21,'.....######..... ...##ZfffFf##... ..#ffffYOOFFf#.. .#ffFffOIYFFFf#. .#fFFFFfIffFFFW# #fFfFFFFfFfIWWW# #fFFFFFFIWI####. #FfFFFIWI##NNNN# #FRFFIW##NNNNNN# .#RFIW#NNNNNNNN# ..#IW#NNNNNNNNN# ...##NNNNNNNNN#. ....##NNNNNNN#.. ......#######...')
    a.stamp(-11,y-20-t//4,FLOWER)
    eyes(a,0,y-12,i)
    for x in (-7,9):
        a.stamp(x,-4,'#### #RA# #GG# #GA# ####')
    a.stamp(-10,-7,'.....###############.... ...##YgIyYggIYggggAg##.. .##YygggggggOgggAAAAAg#. #yOYYIIIIIIIIIIIIIIIOOY# #AgGGRGRGRGRGRGRGRGRGAA# #gggggggggggggggggggggA# .######################.')
    for x in (-3,1,5,9): a.p(x,-5,'I')
    for j in (0,1):
        u=(-4+t if not j else 7-t)
        v=-7-((0,1,3,1,0,1) if not j else (2,1,0,2,3,1))[i]
        baton(a,-4+9*j,y-9,u,v,'m')
        a.stamp(u-2,v-2,PAW)


def phantom(a,i,y,t):
    y-=2+t//2
    pivot(a,-5,y-3,'..###........ .#IIL#...###. #IWIIW###WWI# #IWIIIIIIIIW# .#WIIWIIIIWL# .#WWLWLWWWL#.. ..##.##LLLW#.. .......####...',11,3,(0,-10,-3,11,20,9)[i])
    a.stamp(-7,y-13,'.########. #fFFRIRRf# #IWIIIIIW# .#IIIWIIW# .#wIWIWWL# .#WIWIIIL# #WIIIIIIL# #IILIIIWL# #IWLIIIWL# #WWIIIIWL# .#WWWWLL# ....#LL# .....##.')
    a.stamp(-8,y-21,HOOD,dict(m='l',w='L',I='i'))
    a.stamp(-13,y-18,'...###L. ..#WIIW. .#WIWWL. #WIWWL#. #IWL##.. .###....')
    eyes(a,-1,y-15,i,3)
    a.stamp(-9,y-12,'.#####. #ffFRR# #FR###. ###....')
    a.stamp(-1,y-12,'..###......###. .#IOg##..##Og#. #yOgOO###gggg# #Ogggggggg##### #ggAgAAAAg#.... .#ggA##..##.... ..###..........')
    u=(-4,-2,0,2,0,-2)[i]
    v=y-5-(u+4)//2
    baton(a,u,v,u+10,v-9,'Y')
    a.stamp(u-2,v-2,PAW)


def corvid(a,i,y,t):
    # The rope and beams stay put even at the bottom of a pull.
    a.stamp(-2,-24,'..###........###.. .#gA#........#gA#. ################## #yOOggggggggggggA# #rGAAGGGAGAGAAGG# .################.')
    for x,pos in ((3,(0,5,9,-4,-7,0)),(11,(0,-6,-9,4,8,2))):
        baton(a,x,-20,x,-17,'A')
        pivot(a,x,-18,BELL,3,0,pos[i])
    v=(-10,-8,-6,-7,-8,-11)[i]
    baton(a,-1,-19,-1,v,'O')
    baton(a,-1,v,-4,v+2,'O')
    a.stamp(-14,-4,'..##...##... ..#....#.... .##...##.... .###..####..')
    a.stamp(-15,y-10,'...#########. ...#FfRFFRR# ..#lqllKqK#.. ..#lqKKKKK#.. .#qKKKKK##... #FfRR###..... #FR##........ ###..........')
    a.stamp(-13,y-16,'....######.... ..##lllqqq#... .#lqqqKKKKK#.. #lqqK#NNNNN#.. #lqqK#NNNNN### #lqqK#NNNNNYOg# .#qqq#NNNNN### ..#qK#NNNNN#.. ...##KKKK##... .....####.....')
    if i==5: a.line(-7,y-11,-5,y-11,'Y')
    else: a.line(-6,y-12,-6,y-10,'Y')
    a.stamp(-15,y-20,'....##..## #..#yg##y# #g##yOOgg# #gOOggggg# .#ggggA##. ..#####...')
    pivot(a,-8,y-6,'###...... #sl###... #sslll##. .#lssllq# ..#llllq# ...##qqK# .....###.',7,4,(6,15,18,7,-4,0)[i])
    a.stamp(-4,v-1,'.####. #yOOg# .##A#. ...#..')


def hunting_horn(a,i,y,t):
    baton(a,-6,y-8,-12,y-7-t,'F')
    baton(a,-12,y-7-t,-15,y-8-t,'f')
    for x in (-8,-1):
        a.line(x+1,y-6,x+1,-2,'#',2)
        a.line(x+1,y-6,x+1,-2,'b',1)
        a.stamp(x,-2,SHOE)
    a.stamp(-9,y-11,'.##########. #IILddbbbd# #IWLbddddd# #LLMdMMMLL# .#bbcccbbd# #IILLLLMLM# #IWWggWWLL# #bdbgOgddb# #bd######d#')
    a.stamp(-10,y-19,HOOD,dict(w='L',m='M'))
    for x in (-11,-3):
        a.stamp(x,y-25,'..###.. .#yy#.. .#Og#.# #Ogg#y# #OgOOg# .#ggg#. ..#g#.. ...##..',mirror=x==-3)
    eyes(a,-4,y-13,i)
    pivot(a,0,y-10,HORN,0,6,(7,0,-10,-14,-4,9)[i])
    baton(a,-6,y-6,1,y-7-t//2,'m')
    baton(a,-6,y-7,1,y-8-t//2,'I')
    a.stamp(-7,y-8,'.##.. #IIW# #IWw# .###.')
    a.stamp(0,y-9-t//2,PAW)


def kettle(a,i,y,t):
    pivot(a,-2,y-9,'.......###. ..#####FFR# ##fFFFFFR#. #fFFFRR#... .###R#.....',8,1,5*t)
    a.stamp(-6,y-13,'.###########. #IAFFIYIFFAI# #WWRFgOgFRWW# #wwIFRIOgIww# .#mIFFFFFIm# ..##ggggg##.. ..#FRRRRRF#.. ..##KKKKK##.. ...#######...')
    a.stamp(-7,y-20,'.....####..... ...##IYYI##... ..#IIIIIIII#.. .#IIIIIIIIII#. .#IW#########. #IW#NNNNNNNN# #Iw#NNNNNNNN# .#g#NNNNNNNN# .#g#NNNNNNNN# ..#W########. ...##wwww##... .....####.....')
    for x in (-11,6):
        a.stamp(x,y-18,'##.... #yg### #gOgg# .#gOg# ..#gg# ...#g# ....#.',mirror=x>0)
    pivot(a,0,y-19,'......#####. ....##fffff# ...#ffFFFRR# ..#ffFRR##.. .#gfFR##.... .#OgR#...... #yyg#....... .###........',1,6,(0,-4,3,9,8,0)[i])
    eyes(a,-2,y-14,i)
    for j in (0,1):
        x=-6+12*j
        v=((-12,-9,-14,-16,-11,-10),(-14,-16,-11,-9,-14,-16))[j][i]
        a.stamp(x-5,-7,'.#########.. #wIIIIIIIw# #wwwwwwwwm# .#AgOOOOgA# .#ggYOOgA#. ..#ggggA#.. ...#AAA#... ....###....')
        u=x+(2*j-1)*max(0,(-v-7)//2)
        baton(a,x,y-9,u,v,'g')
        disc(a,u,v,2,'#wI')
        a.p(u-1,v-1,'i')


DUETS=(swallow,fox,rook,knight,crane,blossom,phantom,corvid,hunting_horn,kettle)


def court_player(kind,i):
    a=Pixels(kind%2,0,size=(32,32,28))
    a.colors=COLORS[0]|ROYAL|{'Z':(255,174,166)}
    draw=DUETS[kind]
    draw(a,i,(0,1,-1,-2,-1,0)[i],(0,2,4,3,1,-1)[i])
    assert not a.overflow,(draw.__name__,i,a.overflow)
    return a
