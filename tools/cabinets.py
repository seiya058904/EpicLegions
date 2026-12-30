"""Six pocket stages inside the illustrated roster. Native resolution 192 by 102."""
from math import sin,cos,pi
from landscape import Sheet,R,mix,shrub,rock
from heraldry import GOLD,LIT,INK
from railway import pane,planet,envelope,lotus,pipe,LEAF
from keeps import BRASS
from express import wheel

SKIES=[
    '318caf 99f8d6 468798 21596b 163e54',
    '822d70 f89a68 e67a71 8a5a8d 563a71',
    '176993 81edda 348d9d 28646a 173748',
    '321638 e66438 9e4040 6e2534 42223b',
    '1e1852 b780c4 8a6dbf 423875 22214a',
    '111340 604096 3a397b 352956 191637',
]
PLINTH=[
    '20314b 60465b b68065 f4c882 fff0ae',
    '281e46 763e55 ca7c6a ffea9b fff6da',
    '203443 4c6670 9ea694 eee1b0 fff8d9',
    '291536 5b2d3b b56446 f49f47 ffdf64',
    '21183e 463451 9e6987 f4b492 fff6c1',
    '160e37 50325d f6a336 7268ad ffe86d',
]


def lantern(d,x,y):
    d.box(x,y-20,2,21,INK)
    d.box(x-4,y-1,10,11,INK)
    d.box(x-2,y,6,9,'e98231')
    d.box(x-1,y+1,4,6,'ffee80')
    d.box(x,y+2,2,4,'fff9d4')
    d.box(x-3,y,8,1,'ffa03f')
    d.box(x,y+10,2,2,GOLD)


def tower(d,x,y,c,light):
    d.box(x-7,y,15,30,c)
    d.poly(c,x-8,y+1,x,y-12,x+8,y+1)
    d.box(x,y-16,1,6,c)
    d.box(x+1,y-16,5,3,light)
    for j in (0,1):
        for u in (-4,1):
            d.box(x+u,y+4+j*8,3,5,light)


def bridge(d,y,c,trim):
    d.box(0,y,192,5,c)
    d.box(0,y+1,192,1,trim)
    for x in range(1,213,21):
        d.box(x,y+2,4,43,c)
        d.line(c,x-9,y+4,x,y+15,x+10,y+4)
        d.line(c,x-11,y+4,x,y+18,x+12,y+4)
        d.line(c,x+3,y+15,x+21,y+34)
        d.line(c,x+4,y+34,x+21,y+15)


def mine(d,p):
    for j in range(2):
        for x in range(-14,204,20):
            y=R(34,57)+13*j
            d.poly(p[2+j],x-18,92,x,y,x+18,y+5,x+27,97)
            if not j: d.line('63bdac',x-2,y+4,x,y,x+9,y+3)
    for x,h in [(150,30),(174,20),(184,38)]:
        tower(d,x,h,'334776','ffe593')
    d.poly(p[3],128,74,151,40,188,36,201,31,201,102)
    for x,w in ((50,6),(173,7),(181,3)):
        d.box(x,43,w,61,'68f4f1')
        for j in range(6): d.box(x+R(0,w-2),R(44,93),1,R(2,9),'fff9e1')
    bridge(d,56,'402a3f','de965b')
    for x in [135,151]:
        d.box(x,50,13,6,INK)
        d.box(x+1,51,11,3,'c6753c')
        d.box(x+1,49,11,2,GOLD)
    d.poly(p[4],0,4,33,1,54,58,33,100,0,105)
    for x,y,r in [(10,21,17),(25,22,18),(31,46,20),(3,64,25),(34,79,12)]:
        rock(d,x,y,r,['292445','3b3453','655570','ab7884'],1.)
    d.box(4,46,33,44,'161532')
    d.egg(20,45,16,16,'161532')
    for x in (1,34):
        d.box(x,32,6,60,'784034')
        d.box(x,32,2,60,'dc9954')
    d.box(0,29,43,6,'784034')
    d.box(0,29,43,2,'db8c52')
    lantern(d,26,39)
    d.box(4,31,35,3,'a8643e')
    for x,y,h in [(8,82,22),(20,85,16),(173,89,17)]:
        d.poly('0c525a',x-6,y-h+4,x,y-h-2,x+6,y-h+4,x+4,y,x-4,y)
        d.poly('28bea1',x-5,y-h+4,x,y-h-1,x+4,y-h+4,x+3,y,x-2,y-1)
        d.line('92ffda',x-4,y-h+5,x,y-h,x+4,y-h+5,x-1,y-h+4,x-1,y-5)
    for x,y in [(0,7),(20,4),(4,85),(34,92),(170,97),(188,76)]:
        shrub(d,x,y,10,LEAF[0:3])


def aerodrome(d,p):
    d.egg(52,43,14,14,'ffdf79')
    for i in range(23):
        x,y=R(0,190),R(6,64)
        c=mix('da5883','ffb279',y/82)
        d.box(x,y,R(6,32),2,c)
        d.box(x+6,y-2,R(3,14),2,c)
    for x in range(103,193,12): tower(d,x,70-R(0,18),p[3],'ffd0a0')
    bridge(d,71,p[4],p[3])
    d.box(0,31,43,67,p[4])
    d.box(1,32,38,39,'a96869')
    d.egg(20,31,23,20,'20244b')
    d.egg(20,31,19,17,'3e568b')
    d.egg(19,29,12,15,'607bb2')
    d.box(0,28,46,7,'352342')
    d.box(1,29,44,2,GOLD)
    d.box(16,7,8,7,INK)
    d.box(17,8,6,4,GOLD)
    d.box(9,31,23,41,INK)
    envelope(d,20,40,10)
    for x in (2,12,23,34):
        d.box(x,55,5,12,'ffad50')
        d.box(x+1,56,2,7,LIT)
    d.box(42,15,2,60,INK)
    d.poly('f49f22',44,16,57,19,53,23,56,26,44,24)
    # A dirigible with an envelope as its insignia.
    d.poly(INK,161,25,173,11,183,11,177,25,182,39,173,39)
    d.poly(GOLD,167,25,175,13,180,13,175,25,180,37,175,37)
    for w,h,c in [(23,12,INK),(21,11,'df9a60'),(20,8,'ffe8a2')]: d.egg(151,24,w,h,c)
    d.box(128,22,46,4,'64264c')
    envelope(d,150,23,8)
    d.line(INK,136,33,143,42,157,42,164,33)
    d.box(141,39,19,6,INK)
    d.box(143,40,15,3,GOLD)


def glasshouse(d,p):
    for x in [8,49,96,143,184]:
        y=35 if x==96 else 42
        pane(d,x,y,34,50,('09374c','ffdc71','255663'),('67c8ba','4cb9bb','60c4c0','aef4d4'))
    # A shadowed bay behind the dancer separates her white wings from the panes.
    d.egg(96,42,35,34,'175d68')
    d.egg(96,42,32,32,'228796')
    d.box(62,42,69,39,'228796')
    for x in (64,79,94,113,127):
        d.box(x,36,1,43,'347882')
    for x in [24,168]:
        lantern(d,x,24)
        for j in range(13):
            shrub(d,x+R(-25,25),R(62,93),R(9,17),LEAF[:3])
    for x,y in [(9,50),(28,60),(16,71),(186,49),(174,76)]:
        lotus(d,x,y,8,['16697e','fbc88a','fff4b7','ffffea'])
        d.egg(x,y-5,2,2,'f5a529')
    for i in range(3):
        y=49+14*i
        w=7+i*6
        d.box(152,y,6,16,INK)
        for off in [-w+1,w-1]:
            d.box(155+off-2,y,4,14,'59d9ef')
            d.box(155+off-1,y+3,1,9,'fff6df')
        d.egg(155,y,w+1,5,INK)
        d.egg(155,y-1,w,4,'ce7838')
        d.egg(155,y-2,w,3,GOLD)
        d.egg(155,y-3,w-1,2,'6afdfa')
    d.box(154,40,3,10,'85ffff')


def forge(d,p):
    for x in range(-7,200,14):
        d.box(x,R(15,53),11,71,p[3])
        for y in (56,70,75): d.box(x+2,y,8,2,'ed8445')
    for x,y,r in [(40,29,27),(14,55,21)]:
        g=Sheet(60,60)
        wheel(g,30,30,r,2,BRASS)
        d.paste(g,x-30,y-30)
    d.box(0,66,192,4,INK)
    for x in range(0,192,9): d.box(x,57,2,10,INK)
    d.box(0,56,192,2,INK)
    for x in (0,177):
        pipe(d,x,0,11,90,[INK,'f7a541','a1553f','7c3943'])
    d.box(0,9,192,4,INK)
    d.box(0,10,192,1,'a13a37')
    for x in (57,137): lantern(d,x,25)
    d.box(152,25,37,53,INK)
    d.egg(166,27,15,15,INK)
    d.egg(166,31,12,13,'b84c36')
    d.box(154,36,25,29,'b84c36')
    d.egg(166,45,11,13,'ff8026')
    d.egg(166,49,8,11,'ffee6a')
    d.box(156,49,13,10,'fff3aa')
    d.poly('ffad2f',164,50,149,65,138,68,159,69,172,50)
    d.line('fff198',167,49,153,66,141,67)
    d.box(126,67,57,20,INK)
    d.box(126,68,57,3,'ffa842')
    for x in range(25):
        d.box(R(17,174),R(31,96),2,2,'ffe16d')


def observatory(d,p):
    for i in range(77):
        x,y=R(0,191),R(1,56)
        d.dot(x,y,LIT)
        if i%10==1:
            d.box(x-2,y,5,1,GOLD)
            d.box(x,y-2,1,5,'fff690')
    planet(d,148,17,11)
    for i in range(14):
        x=i*16
        d.egg(x,67+R(-5,6),23,R(11,23),p[2])
    for x in (137,155,167,182): tower(d,x,R(43,65),p[3],GOLD)
    bridge(d,75,p[4],'896297')
    for x in [12,40,135,189]:
        d.poly(p[4],x-19,85,x+2,53,x+16,95)
    d.egg(32,39,23,24,INK)
    d.egg(32,39,21,22,'736398')
    d.egg(29,39,14,22,'ae90b4')
    d.box(6,35,53,38,INK)
    d.box(6,36,53,3,GOLD)
    d.box(9,40,46,23,'7c659c')
    for x in (12,22,32,42):
        d.box(x,45,6,13,INK)
        d.box(x+1,48,3,8,'ffc65b')
    for f in range(9):
        d.box(18+f*4,63+f*3,28,5,INK)
        d.box(19+f*4,63+f*3,27,2,'ffc185')
    for x,y in [(41,30),(42,27),(40,24)]:
        d.line(INK,x,y,x+25,y-12)
    d.line(GOLD,40,26,65,14)
    d.egg(65,14,3,5,INK)
    d.egg(66,14,2,4,GOLD)


def shed(d,p):
    for x in (12,55,98,141,184):
        pane(d,x,33,24,72,('211731','d78665','503050'),('4051a0','273869','2a4073','415688'))
        d.box(x-22,34,45,54,p[4])
        d.egg(x,49,19,20,p[4])
        d.box(x-24,28,6,61,p[3])
        d.box(x-23,28,1,61,'ae7068')
        lantern(d,x-22,39)
    d.box(0,24,192,4,INK)
    d.box(0,25,192,1,'b9847a')
    d.box(0,80,192,22,'694977')
    for x in [16,169]:
        d.box(x-14,51,26,27,INK)
        d.box(x-9,40,7,12,INK)
        d.box(x-11,42,11,3,'bf723b')
        d.egg(x,55,10,10,'a16b77')
        d.egg(x,55,8,8,INK)
        d.egg(x,55,5,5,'f39424')
        d.egg(x,55,3,3,LIT)
        d.box(x-14,68,28,2,GOLD)
        for dx in range(-14,16,5): d.line('94656d',x+dx,71,x+dx-2,76)
        for k in (-1,1): d.line(INK,x+k*8,79,x+k*20,101)


def plate(i):
    d=Sheet(192,102)
    p=SKIES[i].split()
    for y in range(0,102,3):
        d.box(0,y,192,3,mix(p[0],p[1],min(1,y/72)))
    [mine,aerodrome,glasshouse,forge,observatory,shed][i](d,p)
    return dais(d,PLINTH[i].split())


def dais(d,q):
    # Keep the upper light edge below the shadow in the actor preview.
    d.egg(96,96,76,14,q[0])
    d.egg(96,92,74,12,q[1])
    for x in range(26,168,16):
        d.box(x,92,2,10,q[0])
    d.egg(96,87,75,11,q[0])
    d.egg(96,86,73,10,q[2])
    d.egg(96,85,70,9,q[4])
    d.egg(96,85,68,8,q[3])
    for j in range(30):
        x=R(33,155)
        d.box(x,R(81,89),R(1,5),1,mix(q[2],q[3],.55))
    return d
