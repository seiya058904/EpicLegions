"""Material and cloth direction for 58 characters. Called at pose construction."""
from math import sin, pi
from functools import lru_cache

# Two dyes per costume: a cool team cloth and the warmest metal/natural detail.
# Never replace the visor, paper white or near-black outlines with team colours.
DYES = {
    'guard':('2073df','ffbb43'), 'bow':('0aabaa','dc9846'), 'boar':('304db4','ff913c'),
    'mage':('6653eb','ff6433'), 'priest':('29adbd','ffd467'), 'titan':('2987ab','83eee5'),
    'pike':('1f76a6','d99b50'), 'owl':('5980e5','9deafd'), 'hawk':('1fa0da','ef8f36'),
    'engine':('4356b4','e9943e'), 'stag':('289a80','f5ce69'), 'dragon':('2a6adc','ffa32a'),
    'crab':('1762ac','ff703d'), 'bomb':('319db6','ffa12b'), 'harp':('1da9aa','ffd165'),
    'hook':('2d79b9','c79057'), 'bell':('2765ce','9de4fd'), 'whale':('146fcd','ffb13d'),
    'scarab':('137d9b','ffd15b'), 'fox':('4942b0','ff9b49'), 'mole':('38499c','e47c31'),
    'hive':('168cba','ffcb40'), 'sand':('67489c','ffd988'), 'lion':('2583e2','ff9325'),
    'frog':('069873','f4d853'), 'bat':('5840b0','df6957'), 'dart':('299765','efd045'),
    'fan':('368eac','ffa247'), 'rocket':('4572c5','ff7960'), 'ent':('289883','ffb538'),
    'layer':('215694','f0a249'), 'post':('3384bb','ffac47'), 'mirage':('5266d9','c685ec'),
    'welder':('204995','ff8130'), 'scope':('433e9d','f3c264'), 'mammoth':('264697','f99942'),
    'mouse':('0985da','ffc646'), 'ermine':('33a7c7','b9e6ff'), 'ram':('3567da','ffca67'),
    'tailor':('7863c6','ffa957'), 'mill':('2a7db3','ffca63'), 'bird':('2d78ce','ff9b22'),
    'gong':('405cca','ffd044'), 'plate':('3476ce','ff8643'), 'parasol':('3d57ae','ffa6a3'),
    'puppet':('5342a0','ff9448'), 'koi':('047dae','ff9b54'), 'dance':('2a65dc','ffc23e'),
    'sprout':('37ae8b','e9ce45'), 'turtle':('198585','eb9749'), 'bull':('603fa7','ff6725'),
    'king':('414aa9','ffd15f'), 'moth':('6a52d4','e781fb'), 'smith':('3552c7','ff8134'),
    'astral':('44338d','ffc460'), 'rook':('353390','ffe49b'), 'raven':('4f318f','ff9837'),
    'monarch':('4c39b2','ffcc58'),
}


def blend(a,b,f):
    return tuple(round(x+(y-x)*f) for x,y in zip(a,b))


@lru_cache(None)
def ramp(name,side):
    cloth,trim=[tuple(bytes.fromhex(c)) for c in DYES[name]]
    if side:
        cloth=blend((213,34,69),trim,.16)
        trim=blend(trim,(255,115,56),.24)
    ink=(31,13,42) if side else (16,18,46)
    silk=(255,204,161) if side else (181,255,255)
    return {
        '#':ink,'N':(21,10,37) if side else (10,13,37),
        'b':cloth,'d':blend(cloth,ink,.62),'c':blend(cloth,silk,.46),'a':blend(cloth,silk,.87),
        'g':trim,'h':blend(trim,(82,24,43),.58),'y':blend(trim,(255,255,197),.76),
        'S':blend((83,75,116),cloth,.13),'M':blend((157,160,194),cloth,.19),
        'L':blend((217,226,238),silk,.23),'W':(255,249,217),
        'e':(255,235,113) if not side else (255,167,98)
    }


def costume(a,name,state,i):
    a.colors=a.colors|ramp(name,a.enemy)
    # A short rippling train behind the carrier. Draw before arms and harness.
    # Only the free tip moves appreciably; the fastening follows the torso.
    if a.portrait or state in ('death','block'): return
    tails={
        'bow':(7,12),'mage':(7,13),'priest':(6,12),'owl':(9,14),
        'bomb':(8,13),'hook':(8,13),'fox':(8,14),'hive':(7,12),'sand':(7,14),
        'frog':(6,13),'bat':(8,13),'dart':(7,14),'fan':(6,14),'rocket':(6,12),
        'layer':(8,13),'welder':(8,14),'scope':(7,16),'ermine':(6,14),
        'tailor':(8,13),'gong':(8,15),'puppet':(8,15),'plate':(8,13),
        'king':(17,23),'smith':(15,19),'raven':(17,22)
    }
    if name not in tails: return
    neck,length=tails[name]
    running=state=='walk'
    lift=state in ('attack','charge')
    wave=i*2*pi/(8 if running or state=='charge' else 12 if lift else 6)
    x=-2-int(state=='hit')*2
    y=-neck-int(running and i%4==2)-int(state=='victory')*2
    n=length+(2 if running or lift else 0)
    for j in range(n):
        u=j/n
        dy=round((2.1 if running or lift else 1.25)*u*sin(wave-j*.52)+u*(-2 if running else 1))
        w=2 if j<n-4 else 1
        a.line(x-j,y+dy,x-j,y+dy+w,'#',1)
    for j in range(n):
        u=j/n
        dy=round((2.1 if running or lift else 1.25)*u*sin(wave-j*.52)+u*(-2 if running else 1))
        w=2 if j<n-4 else 1
        a.line(x-j,y+dy,x-j,y+dy+w,'b' if j%10<7 else 'd')
        a.p(x-j,y+dy,'a' if j==n-3 else 'g' if j>=n-4 else 'c')
        if j%11==6 and w==2: a.p(x-j,y+dy+1,'y')
