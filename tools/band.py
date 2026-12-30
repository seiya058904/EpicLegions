"""The little ensemble on the pause and sound ribbons. 32 pixel cells."""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image
from units import Pixels
from wind_band import court_player
OUT=Path(__file__).resolve().parents[1]/'art'/'band.png'
BIRD="""
......######...
....##WWWWWW#..
...#WiiiiiiiW#.
..#WWWWWWWWWW#.
.#W########iiW#.
.#W#NyNNNyN#iW#.
#WW#NyNNNyN#WW#.
#WW#NNNNNNN#WW#.
.#WL#######LL#..
..#bccccccccb#..
..#dddbbbdgdd###
...#iWLLiWLLW#..
...#iiWWWWWWL#..
....#WWWWWWL#...
.....#######....
"""
HAT="""
....#######...
..##WWiiiii#..
.#WLiWWWWWWL#.
..#bddggdbb#..
..#bgbyygcb##.
..#####hg##bc#
...........##.
"""
OWL="""
#..........#...
#b#......#b#...
#bd######db#...
#dLLkkkkLLd#...
#dNWLLLLWNd#...
#NNyWNNWyNN#...
#NNyNNNNyNN#...
#zkNNggNNkz#...
.#zzkkkkzz#....
..#LLWLLL#.##..
..#bgiygb##cb#.
.#cbbyybbwbc#..
.#bdbbbbdbb#...
.#dddbbddd#....
..########.....
"""
CLOCK="""
....######.....
..##ggyygg##...
.#gyWWWWWWyg#..
.#yWiW#WWWiW#..
#gWi#######iWg#
#gW#NyNNNyN#Wg#
#yW#NyNNNyN#Wy#
#yW#NNNNNNN#Wy#
#gWi#######iWg#
#hgWWiWWiWWWgh#
.#hgWW#iWWWgh#.
..#hggyygggh#..
...##hhhhh##...
.....#####.....
"""
TINY=[
  '.######## .#aaaaaa# .#cc###c# .#bb#.#c# .#bb#.#c# .#bb#.#b# .#bb###b# ###b#acb# #acb#bbb# #cbb####. .###.....',
  '.....#.....# ...##b#..#.. ..#acb#...#. ###acb#.#.#. #aaccb#.#..# #ccbbd#.#..# #bbddd#.#.#. ###bbd#...#. ..##bd#..#.. ....###....#',
  '.....#..... .#...g...#. ..g.###.g.. ...#yyy#... ..#yWWyg#.. #g#yWyggh#g ..#yyggh#.. ...#ggh#... ..g.###.g.. .#...g...#. .....#.....',
  '#####..##### #acc#..#acc# #ab#....#ab# #b#.#..#.#b# ##..#..#..## ............ ##..#..#..## #a#.#..#.#a# #ac#....#ac# #bbb#..#bbb# #####..#####']


def performer(kind,i):
    a=Pixels(0,0,size=(32,32,28))
    beat=i in (1,2,4)
    y=(0,-1,-2,0,-1,0)[i]
    x=0 if i!=4 else -1
    for u in (-4,2):
        a.stamp(u,y-2,'.##. #yg# ####')
    if kind==3:
        a.line(x,y-19,x,y-13,'#',1)
        a.line(x,y-19,x,y-13,'g')
        a.line(x-3,y-4,x+4,y-4,'#',1)
        a.stamp(x-5,y-22,'.###..###. #ygy##ygy# #ghg##ghg# .###gg###. ....##....')
        a.stamp(x-7,y-16,CLOCK)
        for side in (0,1):
            a.stamp(-13 if side==0 else 6,y-(15 if beat else 11),'###.... #iW##.. .#iiW## ##WLLW# #WLLL#. .#LL#.. ..##...',mirror=bool(side))
    elif kind==2:
        a.stamp(x-5,y-16,OWL,{'w':'d','k':'M','z':'S'})
        a.stamp(x-3,y-21,'..######.. .#bccabc#. .#bbcccb#. .#ddbbbd#. ##gyyyyy## #dggggggd# .########.')
        a.line(-6,y-6,-11,y-14-3*int(beat),'#',1)
        a.line(-6,y-6,-11,y-14-3*int(beat),'p')
        a.stamp(-14,y-17-3*int(beat),'...#... ..#y#.. .#gyg#. #yyiyg# .#gyg#. ..#g#.. ...#...')
    else:
        a.stamp(x-6,y-16,BIRD,{'W':'u','i':'g','L':'C','b':'r','c':'o'} if kind else None)
        if i==5: a.line(x-3,y-11,x+5,y-11,'N')
        if kind==0:
            a.stamp(x-6,y-20,HAT)
            a.stamp(x-2,y-8,'.##.. #yy#. #gg#. .#b#. .#d#. ..#..')
            a.line(x-4,y-10,-12,y-8-3*int(beat),'#',1)
            a.line(x-4,y-10,-12,y-8-3*int(beat),'g')
            a.stamp(-15,y-12-3*int(beat),'.##... #ig#.. #yyg#. #yyhg# #ggh#. #hg#.. .##...')
        else:
            a.stamp(x-6,y-20,'....######... ..##WiiWWL#.. .#LWWWWWWLL#. .#WLLWWLLLL#. ##ggggggggg## .###########.')
            a.stamp(x,y-26,'...####.. ..#Wiii#. .#WWWW#.. .#iLL#... #LL##.... #g#......')
            a.stamp(-10,y-9,'.############. #giiiiiiiiigy# #hggggggggggh# #bWbbcWcbbWbb# #bWbbbWbbbWbb# #bddbbbbbdddb# #hggggggggggh# .############.')
            for j in range(2):
                sy=y-8-(6 if (j==1)==beat else 2)
                a.line(-10+14*j,y-7,-7+7*j,sy,'#',1)
                a.line(-10+14*j,y-7,-7+7*j,sy,'P')
                a.stamp(-9+7*j,sy-2,'.##. #yy# #gh# .##.')
    assert not a.overflow,(kind,i,a.overflow)
    return a


# The three passing bands stay on the original 32 pixel grid. Field actors
# are drawn separately; their equipment is simplified here for the ribbon.
MASK="""
...#######...
..#WiiiiWW#..
.#WW#######..
#WW#NNNNNNN#.
#WL#NyNNNyN#.
#WL#NyNNNyN#.
.#L#NNNNNNN#.
..#L#######..
...#WWWWL#...
....#####....
"""


def rail_player(kind,i):
    a=Pixels(0,0,size=(32,32,28))
    y=(0,-1,-2,-1,0,1)[i]
    up=(0,2,4,3,1,-2)[i]
    paw='.##. #WW# #WL# .##.'
    def rod(x1,y1,x2,y2,c):
        a.line(x1,y1,x2,y2,'#',1)
        a.line(x1,y1,x2,y2,c)
    def mallet(x1,y1,x2,y2):
        rod(x1,y1,x2,y2,'p')
        a.stamp(x2-2,y2-2,'.###. #iyg# #yyg# #ggh# .###.')
    def blink(x,h):
        if i==5:
            a.line(x,h,x+4,h,'N')
            a.line(x,h+1,x+4,h+1,'N')
            a.stamp(x-1,h+1,'yy..yy')
    if kind==0:
        for x in (-4,1):
            a.stamp(x,-3,'.##.. .#g#. #ygg# #####')
        a.stamp(-6,y-16,MASK,mirror=True)
        a.stamp(-6,y-9,'.###########. #bcccccccccbd# #dddbbbbddd##. #iWWLWWWWL#... #iWWWWWWWL#... .#WWWWWWLL#... ..#LLLLLL#.... ...######.....')
        a.stamp(-6,y-21,'.....########.. ...##acccbbbd#. ..#ccbbbbbbdd#. .#cbbbbddd###.. .#bbbbddd#..... ##WWWWWWWW#.... #WWiiWWWWLL#... .##########....')
        a.stamp(6,y-22-up//2,'.###. #iiW# #WWW# .###.')
        a.stamp(-9,y-12,'.###. #ygg# .#gh# ..##.')
        rod(1,y-9,7,y-6,'J')
        a.stamp(4,y-8,'.########. #pPPPPPPP# #pWWWWWWt# #pWCEEWWt# #tWWCWWWt# #tWWWWWWt# #JttttttJ# .########.')
        rod(-7,y-11,-13,y-10-up,'y')
        a.stamp(-16,y-14-up,'.##.. #yg#. #iyg# #yiig #gyg# #hg#. .##..')
        a.stamp(-10,y-10-up//2,paw)
        blink(-3,y-12)
    elif kind==1:
        a.stamp(-11,y-12,'...######.. ..#byygbd#. .#bbgygbbd# #cbdddddgd# #ccbbbbbgd# .#bbdddddd# ..#MMMMMSS# ...#MLLMMM# ...#MMMMSS# ...#SSSSSS# ...#yyg#gg# ....###.##.')
        a.stamp(3,y-18,'...####.. ..#LLLM#. .#LMMMMS# #LMMMMMS# #MMMMMSS# #MMSSSSB# .#SSSSB#. ..#####..')
        a.stamp(-3,y-16,'..########.. .#SSS#####.. #SMM#NNNNN#. #LMM#NyNNyN# #MMMSNyNNyN# #SMMSNNNNNN# .#SS#MMLLM#. ..####MMLL#. ......#MMML# ......#SSMM# .......####.')
        a.stamp(-9,y-18,'..#####.. .#LMMMM#. #LLMMMMM# #LMMMMMMS# #LMMMMMMS# #MMMMMMSS# #MMMMMSS#. .#MMSSS#.. ..#SSS#... ...###....')
        a.stamp(-2,y-22,'######### #yyyyygg# ##dhhhh## .#cbbbd#. .#cbgbd#. .#byygd#. .#######.')
        if i in (1,2,3):
            a.stamp(1+i,y-24-i//2,'.###... #WW##.. #iWiW#. .#WL#.. ..##...' if i<3 else '.##. #WL# .##.')
        a.stamp(3,-8,'.###########. #iyyyyyyyyig# #ghhhhhhhhhg# #EWEEWWEEWEA# #CEWWEEWWEEC# #ACCEECCEECA# #ggyyyyyyggg# .###########.')
        a.stamp(-5,y-9,'####.. #LM#.. #LM#.. #MM#.. #MM#.. #MS#.. #yy#.. ####..')
        mallet(9,-8,13-max(0,up)//3,-10-max(0,up)*2)
        tip=max(-1,up-1)
        a.stamp(1,y-11,'.####... #LMML##. #MMMSSL# .######.')
        rod(6,y-10,10,y-8-tip,'M')
        a.line(7,y-10,9,y-8-tip,'L')
        a.p(10,y-9-tip,'L')
    elif kind==2:
        a.stamp(3,y-13-up//2,'......###... ....##WiW#.. ..##LWWWW#.. .#MLLWWWWL#. #MLMMMLWLL#. #LMggMMLLM#. #MgyMMMMLS#. #SgyMMgMS#.. .#MyggMS#... ..#MSSS#.... ...####.....')
        a.stamp(-6,y-10,'.##########. #bLLLLbbbbb# #bcccbbbbbD# #dbbbbbbbbD# .#bWWWWbbd#. .#WWWWWWd#.. .#WWWWWWd#.. .#LLWWLLL#.. #WLL##LWWL#. .###..####..')
        for x in [-7,1]:
            a.stamp(x,y-23,'##..... #b#.... #bc#... #LaL#.. #LMM##. #LLMMM# .#LLL#. ..###..',mirror=x>0)
        a.stamp(-7,y-16,MASK,mirror=True)
        a.stamp(-4,y-21,'..#.. .#y#. #ygy# .#g#.')
        a.stamp(-15,y-10,'........###. ..##.###puj# ##h###hphhr# #puppurhppr# #J##.##hhr#. .#....#rhhr# .......####.',dict(j='r'))
        rod(-10+up//2,y-15-up//2,-2-up,y-5,'g')
        a.stamp(-3-up,y-7,paw)
        blink(-4,y-12)
    elif kind==3:
        for side in (-1,1):
            a.stamp(-14 if side<0 else 3,y-15-up//2,'.######.. #WiiWWW#. #WgggWWW# #WgMgWWL# #WgggWLL# .#WWLLL#. ..#####..',mirror=side>0)
            a.stamp(-12 if side<0 else 2,y-8,'.#####.. #WiiWW#. #WggWWL# #WggWLL# #WWLLL#. .####...',mirror=side>0)
        a.stamp(-7,y-23,'..##........##.. .#WL#......#WW#. #WiiW#....#WiWW# .##WL#....#WW##. ...##L#..#WL#... ....##L##LL#.... ......####......')
        a.stamp(-4,y-9,'.#######. #iWWWWWL# #WWWLLLL# #MLLLLMM# #MMSSSMM# #MS#.#SM# .##...##.')
        a.stamp(-6,y-18,MASK)
        a.stamp(2,-14,'........###.. ......##giy#. ....##gy#gy#. ..##gyy#.##.. ##gyy##.#g#.. #yy#.i.W#y#.. #gg#.W.W#g#.. .#y#.W.W#g#.. .#g#.W.W#g#.. ..#g#W.W#g#.. ..#yg#.#gh#.. ...#gg#gh#... ....#yyyg#... .....####....')
        a.stamp(1+up,y-8,paw)
        blink(-2,y-14)
    elif kind==4:
        a.stamp(3,y-14,'.###.. #gyg#. #y#y#. #yyg#. #gy##. #y#y#. #yyg#. .###..')
        a.stamp(-5,y-12,'.########. #LLWWWWLL# #LccbbccL# #MMdbbdMM# .#MMMMMM#. .#SSSSSS#. ..######..')
        a.stamp(-7,y-21,'##.........## #L#.......#L# #LL#######LL# #LMLLLLLLLML# #LLWWWWWWLLL# #L#########L# #M#NNNNNNN#M# #M#NyNNNyN#M# #M#NyNNNyN#M# .#NNNNNNNNN#. ..#########..')
        a.stamp(-5,y-11,'###....### #cb####bc# #bccbbccb# #bd####db# .##....##.')
        a.stamp(-12,-7,'.#####################. #Wii#WLL#acc#WLL#Wii#L# #WWL#LLM#cbb#LLM#WWL#M# #hhhhhhhhygghhhhhhhhhh# .#rr#dddgyyggddddd#rr#. .#rr#####gg#######Jrr#. .#JJ#.............#JJ#. .####.............####.')
        for side in (-1,1):
            mallet(5*side,y-8,side*(9-up//2),-12+side*(up-2))
        blink(-3,y-14)
    else:
        a.stamp(-14,y-17,'......######.. .....#WWWWWW#. ...##WWWiiWWW# ..#WWWWWWWWWW# .#WLL########. #WWL#NNNNNNNN# .#LL#NyNNNyNN# ..#W#NyNNNyNN# ..#W#NNNNNNNN# .#WWW########. .#WWWWWWWWL#.. #WiWWWWWWLL#.. #WWWWWWWLL#... #WWLLLWLL#.... .##L##LL#..... ..#L#.##...... ...#..........')
        rod(0,-12,12,-14,'g')
        for j in range(3):
            dx=2+j*4
            rod(dx,-12-j//2,dx,-9-j//2,'P')
            sway=int((i+j)%3==1)
            a.stamp(dx-1+sway,-10-j,'### #y# #W# #i# #L# #L# #g# ###')
        mallet(-3,y-7,1+2*i,-9-up*2)
        a.stamp(-5,y-9,paw)
        blink(-8,y-11)
    assert not a.overflow,(kind,i,a.overflow)
    return a


def atlas():
    sheet=Image.new('RGBA',(6*32,21*32))
    for k in range(16):
        poses=[(rail_player(k,i) if k<6 else court_player(k-6,i)).im for i in range(6)]
        assert len({p.tobytes() for p in poses})==6,k
        for i,p in enumerate(poses):
            sheet.paste(p,(32*i,32*(5+k)))
    for k in range(4):
        for i in range(6):
            a=performer(k,i)
            sheet.paste(a.im,(32*i,32*k))
        for mute in (0,1):
            a=Pixels(0,0,size=(16,16,8))
            a.stamp(-6,-5,TINY[k],dict(a='Z',b='k',c='z',y='Z',g='z',h='k') if mute else None)
            if mute:
                a.line(-6,6,6,-6,'r',1)
                a.line(-6,6,6,-6,'E')
            assert not a.overflow
            sheet.paste(a.im,(k*16,mute*16+128))
    return sheet


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    board=atlas()
    if args.check:
        with Image.open(OUT) as f:
            assert f.size==board.size and f.tobytes()==board.tobytes()
        print('120 performer slots plus 8 sound menu icons match')
    else: board.save(OUT)
    if args.proof:
        bg=Image.new('RGB',board.size,'#fff0c1')
        bg.paste(board,(0,0),board)
        bg.resize((3*board.width,3*board.height),Image.Resampling.NEAREST).save(args.proof)
