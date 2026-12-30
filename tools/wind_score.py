"""Five original Wind Court scores. The base, percussion and tailwind staves
are circular tapes of identical length, driven by one playback clock.
Each tune has an eight-bar head, a turn, a variation and a closing passage.
"""
import argparse
import numpy as np
import music as m
from rail_score import Part, voice
from score import decoded

# Each symbol is an eighth note. Hold the previous note with _ and rest on .
PORT=Part('zephyr',.167,62,[0,2,4,5,7,9,11],[
    (0,'4_2024'),(3,'5_753_'),(0,'2_4241'),(4,'1_..01'),
    (0,'2__404'),(5,'5_75_2'),(1,'1_3532'),(4,'1__.46'),
    (5,'7__959'),(2,'8_6462'),(3,'3_5754'),(0,'2_..02'),
    (1,'5_3123'),(5,'4_5205'),(4,'4_6121'),(4,'4__..3'),
    (0,'4.2024'),(3,'5_7530'),(0,'2_4210'),(4,'1__..1'),
    (2,'2_6424'),(5,'7_5952'),(1,'3_2187'),(4,'6___46'),
    (0,'7_4742'),(2,'4_6424'),(3,'7_5351'),(0,'2__012'),
    (1,'3_1532'),(4,'1_4216'),(0,'7__420'),(0,'0__..2')])
BOARD=Part('gambit',.191,60,[0,2,3,5,7,8,11],[
    (0,'7.4.24'),(3,'8_7.53'),(1,'1_3531'),(4,'6_..46'),
    (0,'7.9.74'),(5,'5_7532'),(4,'4__161'),(0,'0__..4'),
    (3,'5.8.75'),(5,'7__325'),(2,'4.9.42'),(6,'6___4.'),
    (3,'5_7531'),(0,'2.7.42'),(1,'3_1513'),(4,'4_61_6'),
    (0,'7_4.24'),(3,'8_7.53'),(1,'1_3534'),(4,'6_..46'),
    (0,'9.7.42'),(3,'5_7535'),(4,'4_1646'),(0,'7__..4'),
    (5,'5.7.95'),(3,'3_5753'),(0,'2_4742'),(6,'1__..1'),
    (3,'3.5.13'),(4,'4_6216'),(0,'7__420'),(0,'0___..')])
SILK=Part('silk',.198,62,[0,2,4,5,7,9,11],[
    (0,'2_47__54'),(5,'5__427__'),(1,'8_757_42'),(0,'2___..01'),
    (5,'2_52_145'),(1,'8__71542'),(4,'4__2_101'),(0,'0___..24'),
    (3,'5_797_54'),(0,'7__427_4'),(5,'5_254210'),(1,'1___..01'),
    (0,'2__47_42'),(1,'8_757__5'),(4,'4__24102'),(4,'1___..41'),
    (0,'2_474_54'),(5,'5__427__'),(1,'8_757542'),(0,'2___..01'),
    (5,'2_52_145'),(1,'8__75742'),(4,'4_241_21'),(0,'0___..45'),
    (0,'7_979_87'),(5,'5__24542'),(1,'1_5754_2'),(0,'2__4..01'),
    (3,'5__27_54'),(4,'4_241_21'),(0,'0__247_4'),(0,'0____..1')])
BELLS=Part('belfry',.232,57,[0,2,3,5,7,8,10],[
    (0,'0__42.'),(5,'5.42__'),(3,'3__02_'),(4,'1__.4.'),
    (0,'7__6.4'),(5,'5_37_5'),(6,'6__141'),(0,'2__...'),
    (2,'4__62.'),(6,'6.41_.'),(5,'5__7.5'),(3,'3__..3'),
    (1,'1_3210'),(0,'4__207'),(4,'6_4142'),(4,'1__...'),
    (0,'0__42.'),(5,'5.42_0'),(3,'3__24_'),(6,'1___16'),
    (0,'7_6472'),(5,'5_37_5'),(6,'6__14_'),(0,'2____.'),
    (3,'3__572'),(0,'4_274_'),(2,'2__649'),(5,'7__..5'),
    (3,'5.3203'),(4,'1_6214'),(0,'2__120'),(0,'0___..')])
CROWN=Part('regalia',.181,58,[0,2,4,5,7,9,10],[
    (0,'0_2.4__2'),(6,'6__4.121'),(3,'3_57_535'),(4,'4___..14'),
    (0,'7__427_4'),(3,'5_757_53'),(6,'6_414_21'),(0,'0___..02'),
    (5,'5_257_95'),(2,'4__26_46'),(3,'7__53578'),(0,'9___..74'),
    (1,'8__53531'),(3,'5_31_013'),(4,'4_246_12'),(4,'1___..44'),
    (0,'7_2.4_24'),(6,'6__4.121'),(3,'3_57_537'),(4,'4___..14'),
    (0,'7__429_7'),(5,'5_757_52'),(6,'6_414_21'),(0,'0___..24'),
    (3,'5__735_7'),(0,'9_7.4_24'),(6,'6__41462'),(5,'5___..57'),
    (1,'8__53121'),(4,'4_616_46'),(0,'7__942_4'),(0,'0____.04')])
PARTS=(PORT,BOARD,SILK,BELLS,CROWN)
LAYERS=('','-drums','-lift')

def validate():
    for song in PARTS:
        assert len(song.bars)==32
        size=len(song.bars[0][1])
        assert size in (6,8)
        for root,phrase in song.bars:
            assert len(phrase)==size,(song.name,phrase)
            assert phrase[0]!='_' and all(c in '._0123456789' for c in phrase)
            assert 0<=root<len(song.scale)

def instrument(name,pitch,d):
    if name not in ('pipe','cello','pizz','zither','bamboo','carillon','brass','lark','timpani','brush','rebec'):
        return voice(name,pitch,d)
    tail={'pizz':.31,'zither':.46,'carillon':1.25,'timpani':.23}.get(name,.18)
    t=m.timeline(d+tail)
    end=np.clip((d+tail-t)/tail,0,1)**1.65
    f=440*2**((pitch-69)/12)
    x=m.TAU*t*f
    s=np.sin
    env=np.exp
    sweep=np.minimum(t*4,1)**1.5*s(t*34)*.24
    if name in ('pipe','bamboo'):
        air=m.noise(t)
        # A triangle-edged, blown register with a short breath at every tongue.
        p=x+sweep-.0025*f*(1-env(-t*52))
        if name=='bamboo':
            p+=.19*s(t*38)
            return (s(p)+.16*s(2*p)+.19*s(3*p)+.04*s(5*p)+
                    .035*m.wood(3,air))*np.minimum(t*35,1)*(.74+.26*env(-t*13))*end
        return (s(p)+.12*s(2.001*p)+.052*s(3*p)+.035*s(4*p)+
                air*(.068*env(-t*34)+.012))*np.minimum(t*60,1)*(.62+.38*env(-t*9))*end
    if name=='rebec':
        p=x+.72*sweep-.0035*f*(1-env(-t*33))
        a=.73*s(p)+.27*s(2.003*p)+.15*s(2.996*p)+.14*s(4.004*p)+.056*s(6*p)
        a+=.17*s(1.007*p)+.026*m.wood(5,m.noise(t))*env(-t*4.2)
        return a*end*np.minimum(t*14,1)*(.73+.25*env(-t*6))
    if name=='cello':
        p=x+.7*sweep
        a=.62*s(p)+.38*s(2*p)+.35*s(3*p)+.13*s(5*p)+.09*s(6*p)
        a+=sum(s(k*(p*1.003+1))*.044 for k in (1,2,3,4,6))
        return (a+.025*m.wood(4,m.noise(t)))*end*np.minimum(t*23,1)*(.75+.25*env(-t*4))
    if name in ('pizz','zither'):
        fast=name=='pizz'
        p=x if fast else x+.33*sweep+.006*f*s(t*8)*np.minimum(1,t*5)
        a=sum(s(p*k*(1+.0004*k*k))*env(-t*(3+k*(1.3 if fast else .83)))/
              (k**(.9 if fast else .76)) for k in range(1,8))
        a+=.036*m.wood(3,m.noise(t))*env(-t*115)
        if not fast:
            a+=.23*s(p*.996+.25)*env(-t*3)+.19*s(2.011*p)*env(-t*5)
            a+=.17*s(p*5.067)*env(-t*5.3)+.063*s(p*7.116)*env(-t*10)
        return a*end*np.minimum(t*320,1)
    if name=='carillon':
        # A quiet minor third in the decay, over a very short brass attack.
        a=.33*s(x*.50)*env(-t*2)+.8*s(x)*env(-t*2.2)+.13*s(x*1.193)*env(-t*3.7)
        a+=.145*s(2.004*x)*env(-t*3.1)+.067*s(2.847*x)*env(-t*5)+.09*s(4.2*x)*env(-t*8)
        a+=.035*m.noise(t)*env(-t*54)
        return a*np.minimum(t*330,1)*end
    if name=='brass':
        p=x+.5*sweep-.006*f*(1-env(-t*42))
        a=s(p)+.48*s(2*p)+.19*s(3.001*p)+.11*s(4*p)+.075*s(5*p)+.04*s(6*p)
        return .77*a*np.minimum(t*56,1)*(.61+.48*env(-t*9))*end
    if name=='lark':
        p=x+.72*sweep
        return (s(p)+.2*s(1.996*p)+.043*s(3*p)+.011*m.noise(t))*np.minimum(1,t*11)*end
    if name=='timpani':
        p=x+6*(1-env(-t*33))
        return (s(p)+.45*s(p*1.497)+.21*s(p*2.45)+.16*m.wood(9,m.noise(t))*
                env(-t*28))*np.minimum(1,t*310)*env(-t*7.1)*end
    a=m.noise(t)
    return (a-m.wood(7,a)*.37)*np.minimum(t*144,1)*env(-t*23)*.47*end


def arrange(part):
    name,beat,key,scale,bars=part
    m.rng=np.random.default_rng(2107+PARTS.index(part))
    width=len(bars[0][1])
    size=round(beat*width*len(bars)*m.SR)
    tracks=np.zeros((3,size,2))
    def note(i): return key+scale[i%7]+(i//7)*12
    def add(label,at,p,length,gain,pan=0,layer=0):
        assert 22<=p<=100,(label,p)
        raw=instrument(label,p,length*beat)
        origin=round((i*width+at)*beat*m.SR)%size
        pair=raw[:,None]*np.array([1-pan,1+pan])*gain
        span=min(size-origin,len(raw))
        tracks[layer,origin:origin+span]+=pair[:span]
        if span!=len(raw):
            tracks[layer,:len(raw)-span]+=pair[span:]
    for i,(root,phrase) in enumerate(bars):
        register=i//8
        cadence=(i+1)%4==0
        clean=(i+1)%8==0
        r=note(root)
        low=r-24
        bass=r-12
        third=note(root+2)-12
        fifth=note(root+4)-12
        near=third if third<note(4) else third-12
        upper=fifth if fifth<note(5) else fifth-12
        half=width//2
        if part is PORT:
            # 6/8. Swallow and accordion alternate, with a broken-beat bass.
            add('bass',0,low,1.87,.355)
            add('pizz',3,low+7,1.22,.324)
            if not clean:
                for j in [1.73,4.8]:
                    add('concertina',j,near,.83,.162,.24)
                    add('concertina',j+.04,upper,.74,.162,.31)
            if register%2 or cadence:
                for j,p in enumerate([bass,near,upper,r]):
                    add('pluck',j+.97,p,.85,.144,-.44)
            lead=['pipe','concertina','pipe','pipe'][register]
        elif part is BOARD:
            # Cello and celesta count a three-beat dance, each with a different accent.
            add('cello' if i%2==0 else 'bass',0,low,2.7,.346)
            for j in (2,4):
                add('pizz',j,near,.95,.182,.19)
                add('pizz',j+.06,upper,1.1,.182,.19)
                add('clave',j+.09,62+j,.32,.067,-.31)
            if register%2 or cadence:
                for j in (1,3,5):
                    add('musicbox',j,[0,r,0,upper+12,0,near+12][j],.93,.133,.42)
            lead=['musicbox','cello','box','musicbox'][register]
        elif part is SILK:
            # A held flute answers the thumb and finger attacks of the bridge zither.
            add('bass',0,low,4.91,.291)
            if not clean: add('bass',5,bass,1.55,.163)
            for j,p in enumerate([bass,bass+7,r,r+2,bass,r+2,bass+7,r]):
                if j in (1,5,7) and not i%2: continue
                add('zither',j+.06*(j%3),p,.95,.157 if j%2==0 else .101,.32*(-1)**j)
            if cadence:
                for j,p in enumerate((0,1,2,4,5,7)):
                    add('zither',6.05+.25*j,note(p),1.72,.087,.45)
            lead=['bamboo','zither','bamboo','bamboo'][register]
        elif part is BELLS:
            add('bass',0,low,3.83,.312)
            add('pizz',3,bass,1.7,.226)
            for t,p in ((0,bass),(.21,upper)):
                add('bow',t,p,5.37,.119,t*3-.43)
            if i%2==0:
                add('carillon',0,r+12,2.63,.192,.37)
            elif cadence:
                add('carillon',4,upper+24,1.96,.154,-.35)
                add('carillon',5,near+24,1.81,.118,.23)
            for j,p in enumerate([upper,near,bass,near]):
                if cadence or j%2==0: add('pizz',j+1.06,p,.82,.17,-.29)
            lead=['rebec','alto','carillon','rebec'][register]
        else:
            # A processional with a pickup on the fourth beat.
            for j,p in enumerate((low,low+7,low,bass)):
                if clean and j>1: continue
                add('bass',j*2,p,1.6,.308 if j%2==0 else .205)
                if j%2: add('brass',j*2,upper,1.18,.151,.29)
            for j,p in enumerate([near,upper]):
                add('bow',.15*j,p,6.62,.133,-.18+.42*j)
            if register%2==0:
                for j,p in enumerate([bass,upper,near,upper]):
                    add('pizz',j*2+1,p,.78,.155,.36)
            lead=['brass','alto','horn','brass'][register]
            if cadence or i in (0,16):
                add('brass',0,r+12,.72,.102,-.29)
                add('brass',.83,upper+12,.79,.1,.31)

        for j,c in enumerate(phrase):
            if not c.isdigit(): continue
            held=1
            while j+held<width and phrase[j+held]=='_': held+=1
            pitch=note(int(c))
            if part is SILK and lead=='bamboo' and held>=2:
                lower=note(int(c)-1)
                if int(c) in (0,4): lower=note(int(c)-2)
                add(lead,j-.18,lower,.21,.148,-.1)
            accent=1 if j%half==0 else .85
            length=held*(.77 if part is PORT or part is BOARD else .92)
            gain={'zither':.493,'horn':.372,'musicbox':.448,'box':.48,
                  'concertina':.415,'brass':.375,'carillon':.379}.get(lead,.368)
            add(lead,j,pitch-12 if lead=='cello' else pitch+12 if lead=='carillon' else pitch,length,gain*accent,-.089)
            if part is BOARD and lead=='cello':
                add('box',j+.085,pitch,1.2,.175,.38)
            if part is BELLS and lead=='rebec' and held>=2:
                add('cello',j+.12,pitch-12,length,.19,.27)
            if register==3 and held>=2:
                add('horn' if part is CROWN else 'alto',j+.074,pitch-12,held-.06,.154,.25)
        # A counter-rhythm low in the register. It can enter on any beat.
        pattern=(0,2,4) if part is BOARD else (0,half)
        for j in pattern:
            add('timpani' if part in (CROWN,BELLS) else 'drum',
                j,low if j==0 else low+7,1.61,.415 if j==0 else .288,-.04,1)
        for j in ((half-1,width-1) if part is CROWN else (1,half-1,half+1,width-1)):
            add('brush' if part in (BELLS,SILK) else 'snare',
                j,45,.78,.209 if j==width-1 else .126,.14,1)
        if part is BOARD:
            add('cello',0,bass,3.8,.23,-.09,1)
            for j,p in ((2,upper),(4,near)): add('musicbox',j,p+12,1.,.21,.21,1)
        elif part is CROWN:
            for j,p in enumerate((bass,upper,near,upper)):
                add('brass',j*2+.26,p,1.04,.232,.22,1)
                if cadence or j%2: add('snare',j*2+.68,55,.46,.102,-.16,1)
        else:
            for j,p in enumerate((bass,upper)):
                add('cello' if part is SILK else 'horn',j*half,p,half-.44,.235,.24,1)
            if part is BELLS: add('carillon',3,r+12,1.6,.17,.24,1)
        if cadence:
            for j in range(3):
                add('timpani' if part is CROWN else 'brush',width-1.5+j*.5,45-j*3,.62,.18,-.19,1)
        # The brief lift sits above both other lines. Repeated, high-register
        # broken chords allow a 5 s gust even if it starts inside a phrase.
        thread=('pipe','musicbox','zither','glass','lark')[PARTS.index(part)]
        chord=[near+12,upper+12,r,near+24,upper+12,near+12,r+12,upper+12]
        if i%2: chord.reverse()
        for j in range(width):
            if j==width-1 and not cadence: continue
            a=chord[j]
            if a<key+3: a+=12
            if a>key+19: a-=12
            add(thread,j+.045,a,.81 if part is not CROWN else 1.14,
                .157 if j%half else .21,.39*(-1)**j,2)
        add('lark' if part is not SILK else 'bamboo',0,upper+12,half-.12,.155,-.19,2)
        add('lark' if part is not SILK else 'bamboo',half,near+12,half-.24,.149,.23,2)
        if cadence:
            add('musicbox',width-1.5,r+12,.87,.21,-.26,2)
    for k,track in enumerate(tracks):
        for delay,gain in ((.071,.075),(.144,.064),(beat*1.5,.056),(beat*2.5,.032)):
            track+=np.roll(track[:,::-1],round(delay*m.SR),axis=0)*gain
        track[:96]*=np.linspace(0,1,96)[:,None]
        track[-96:]*=np.linspace(1,0,96)[:,None]
        m.save(name+LAYERS[k],track)


def check(part):
    size=round(len(part.bars[0][1])*len(part.bars)*part.tick*m.SR)
    tracks=[]
    levels=[]
    for key in LAYERS:
        y=decoded(part.name+key)
        assert len(y)==size and np.isfinite(y).all()
        level=np.sqrt(np.mean(y*y))
        assert .045<level<.34 and np.abs(y).max()<.99,(part.name,key,level,np.abs(y).max())
        assert abs(y[-1]-y[0]).max()<.06
        tracks.append(y)
        levels.append(round(float(level),3))
    peak=abs((tracks[0]+.447*tracks[1]+.282*tracks[2])*.266).max()
    print(part.name,'frames',size,'rms',levels,'mix peak',round(float(peak),3),flush=True)
    assert peak<.49


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('tunes',nargs='*')
    args=parser.parse_args()
    validate()
    assert all(key in [s.name for s in PARTS] for key in args.tunes)
    for part in PARTS:
        if args.tunes and part.name not in args.tunes: continue
        if not args.check: arrange(part)
        check(part)
