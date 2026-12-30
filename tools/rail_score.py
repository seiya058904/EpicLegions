"""Three original rail scores with sample-aligned battle parts and station calls."""
import wave
from argparse import ArgumentParser
from collections import namedtuple
import numpy as np
import music as m
from score import tone, decoded

# Single digits represent degrees over a diatonic bass. '_' holds, '.' rests.
Part=namedtuple('Part','name tick key scale bars')
LINE=Part('local',.186,62,[0,2,4,5,7,9,10],[
    (0,'4.42_012'),(5,'5_20__12'),(3,'3_53.210'),(4,'1__..124'),
    (0,'7_4.2_47'),(6,'6_31_321'),(3,'0_353.21'),(4,'4___..46'),
    (5,'5_9.8_75'),(2,'4.62_464'),(3,'3__53210'),(0,'2___..12'),
    (1,'3_518_53'),(4,'4_261_46'),(0,'7_402_41'),(0,'0___..12')])
POST=Part('letters',.219,59,[0,2,3,5,7,9,10],[
    (0,'2__41_'),(4,'1_64__'),(3,'3_573_'),(0,'2__..0'),
    (2,'4_672_'),(6,'1_346_'),(3,'5__321'),(4,'4__...'),
    (2,'7__462'),(1,'8_531_'),(0,'7_424_'),(6,'6_1..4'),
    (3,'5__875'),(4,'4_614_'),(0,'2___01'),(0,'0__...')])
NIGHT=Part('orbit',.207,57,[0,2,3,5,7,8,10],[
    (0,'0_47__94'),(5,'5__32_02'),(3,'3_75__32'),(4,'1___..46'),
    (0,'7___9247'),(2,'6__43_21'),(5,'2_575_32'),(6,'1____.46'),
    (3,'5_37__85'),(2,'4__62_46'),(5,'5_297_52'),(0,'4___..02'),
    (1,'3_518_53'),(6,'6_318_64'),(0,'7__94_20'),(4,'1___..14')])
PARTS=[LINE,POST,NIGHT]


def voice(name,pitch,d):
    if name not in ('reedpipe','alto','puff','wheel','musicbox'):
        return tone(name,pitch,d)
    t=m.timeline(d+(.55 if name=='musicbox' else .18))
    s=np.sin
    x=m.TAU*t*440*2**((pitch-69)/12)
    gate=np.minimum(t*64,1)*np.clip((d+.16-t)/.16,0,1)**1.75
    if name=='reedpipe':
        # Narrow pulse harmonics with a short bright attack.
        p=x+.135*s(t*m.TAU*5.9)*np.minimum(t*4,1)
        a=s(p)+.34*s(2*p)+.11*s(3.005*p)+.09*s(5*p)+.046*s(6*p)
        return a*gate*(.56+.44*np.exp(-t*10))
    if name=='alto':
        p=x+.23*s(t*m.TAU*5.1)*np.minimum(t*3,1)
        a=s(p)+.25*s(2.001*p)+.22*s(2.998*p)+.095*s(4*p)+.035*s(6*p)
        return .77*a*np.minimum(t*14,1)*gate
    if name=='puff':
        steam=m.wood(7,m.noise(t))-m.wood(31,m.noise(t))*.33
        return steam*np.minimum(t*170,1)*np.exp(-24*t)*gate
    if name=='wheel':
        return (s(x)+.35*s(1.427*x)+.46*m.wood(4,m.noise(t)))*np.exp(-38*t)*gate
    return (s(x)+.36*s(2.01*x)*np.exp(-t*6)+.24*s(4.03*x)*np.exp(-t*12)+
            .037*m.noise(t)*np.exp(-t*90))*np.exp(-t*3.6)*np.minimum(t*195,1)*np.clip((d+.52-t)/.24,0,1)


def compose(part):
    name,beat,key,scale,bars=part
    size=len(bars[0][1])
    n=round(beat*size*32*m.SR)
    parts=[np.zeros((n,2)),np.zeros((n,2))]
    def note(degree):
        return key+scale[degree%7]+12*(degree//7)

    def play(instrument,offset,p,duration,gain,pan=0,layer=0):
        raw=voice(instrument,p,duration*beat)
        pair=raw[:,None]*np.array([1-pan,1+pan])*gain
        at=round((i*size+offset)*beat*m.SR)%n
        keep=min(n-at,len(raw))
        parts[layer][at:at+keep]+=pair[:keep]
        if keep<len(raw):
            parts[layer][:len(raw)-keep]+=pair[keep:]

    for i,(root,phrase) in enumerate(bars*2):
        assert len(phrase)==size,(i,phrase)
        turn=i//8
        half=size//2
        last=i%4==3
        bass=note(root)-24
        third=note(root+2)-12
        fifth=note(root+4)-12
        if fifth>note(5): fifth-=12
        # The accompaniment changes across A/B/A'/B'. Quieter bars leave
        # room for arrows and the exchange between lead and response.
        if part is LINE:
            for j,p in enumerate([bass,bass+7 if root<4 else bass-5]):
                play('bass',j*4,p,2.2,.36)
                if turn!=2 or i%2:
                    play('concertina',j*4+2,third,.73,.136,.25)
                    play('concertina',j*4+2,fifth,.85,.106,.28)
                play('puff',j*4+.12,30,1,.102+.014*j,-.26)
                play('wheel',j*4+1.48,47,.65,.084,.21)
                play('wheel',j*4+2,40,.72,.134,.18)
            if turn%2:
                for t,p in zip([.06,3.1,5.1,6.1],[bass+12,third,fifth,third]):
                    play('pluck',t,p,1.05,.13,-.49)
            lead=['reedpipe','fife','concertina','reedpipe'][turn]
        elif part is POST:
            play('bass',0,bass,4.4,.315)
            for j,p in enumerate([bass+12,fifth,third,fifth+12,third,fifth]):
                if not last or j<4:
                    play('pluck',j+.07*(j%3),p,.95,.20 if j in (0,3) else .125,(-1)**j*.34)
            if last:
                for j,p in enumerate((third,fifth,third+12)):
                    play('musicbox',3+j,p+12,1,.115,-.32+j*.32)
            if turn in (1,3):
                play('harbor',.1,third,4.9,.105,-.23)
                play('harbor',.2,fifth,4.6,.103,.25)
            lead=['alto','fife','musicbox','alto'][turn]
        else:
            play('bass',0,bass,3.7,.36)
            play('bass',4,bass+12 if last else bass,2.3,.25)
            for t,p in zip([0,.09,.21],[bass+12,third,fifth]):
                play('bow',t,p,5.5 if last else 7.25,.085,t*3-.3)
            for j,p in enumerate([fifth,third,bass+24,third+12,fifth+12,third+12,bass+24,third]):
                if turn!=0 or j%2==0:
                    play('box',j,p,1,.112,.4*(-1)**j)
            lead=['harbor','reedpipe','alto','reedpipe'][turn]
        for j,c in enumerate(phrase):
            if not c.isdigit(): continue
            held=1
            while j+held<size and phrase[j+held]=='_': held+=1
            pitch=note(int(c))
            play(lead,j,pitch,held*(.72 if part is LINE else .92),.359 if lead!='musicbox' else .48,-.095)
            if turn==3 and held>=2:
                play('harbor',j+.08,pitch-12,held-.2,.153,.21)
            if (part is POST and j==0 and turn!=2) or (part is NIGHT and j in (0,4)):
                play('musicbox',j+.07,pitch+12,1.5,.112,.34)
        # Drums and an answering part shadow the harmony in real time.
        play('drum',0,29,1.7,.43,-.07,1)
        play('drum',half,32,1.35,.28,.085,1)
        for j in (half-1,half+1,size-1):
            play('snare',j,51,.58,.206 if j==size-1 else .121,.2,1)
        if last:
            for j in (size-1.5,size-.5):
                play('snare',j,53,.4,.129,-.12,1)
        if part is LINE:
            play('horn',0,bass+12,1.76,.26,.27,1)
            play('reedpipe',4,fifth,.8,.174,.34,1)
            play('reedpipe',5.5,third,1.32,.17,.28,1)
        elif part is POST:
            play('alto',0,fifth,2.26,.186,.14,1)
            play('alto',3,third,2.58,.192,.1,1)
            play('glass',3,bass+24,.9,.11,-.41,1)
        else:
            for j,p in enumerate([bass+12,fifth,third,fifth]):
                play('horn',j*2,p,1.44,.244 if j==0 else .195,.22,1)
            play('drum',6.5,36,1,.214,-.18,1)
            if last: play('glass',6,third+12,1.78,.151,-.19,1)

    for k,track in enumerate(parts):
        for delay,gain in ((.095,.085),(.167,.066),(beat*1.5,.054),(beat*2.5,.03)):
            track+=np.roll(track[:,::-1],round(delay*m.SR),axis=0)*gain
        track[:96]*=np.linspace(0,1,96)[:,None]
        track[-96:]*=np.linspace(1,0,96)[:,None]
        m.save(name+('-drums' if k else ''),track)


def calls():
    # Two steam whistle breaths before the service, then the ticket bell.
    a=m.timeline(.88)*0
    for k,length in enumerate((.15,.41)):
        t=m.timeline(length+.13)
        slide=391.995*(t-.0024*(1-np.exp(-t*31)))
        phase=m.TAU*slide+.089*np.sin(t*37)
        gate=np.minimum(t*41,1)*np.clip((length+.13-t)/.13,0,1)**2
        chord=(np.sin(phase)+.29*np.sin(phase*1.495)+.12*np.sin(phase*2.006)+.13*m.wood(7,m.noise(t)))*gate
        at=round(.278*m.SR)*k
        a[at:at+len(t)]+=chord
    m.save('whistle',a,False)
    b=m.timeline(.82)*0
    for k,p in enumerate([74,81,86]):
        at=round(.093*m.SR)*k
        v=voice('musicbox',p,.078)
        b[at:at+len(v)]+=v*[1,.85,.61][k]
    m.save('ticket',b,False)


def check():
    for part in PARTS:
        n=round(part.tick*len(part.bars[0][1])*32*m.SR)
        a=decoded(part.name)
        b=decoded(part.name+'-drums')
        assert len(a)==len(b)==n
        for y in (a,b):
            assert np.isfinite(y).all() and abs(y).max()<.98
            assert .045<np.sqrt(np.mean(y**2))<.35
            assert abs(y[-1]-y[0]).max()<.075
        print(part.name,n,'samples',*[round(float(x),4) for x in
            [np.sqrt(np.mean(a*a)),np.sqrt(np.mean(b*b)),abs(a).max(),abs(b).max(),abs(a+.447*b).max()*.266]])
    for label in ('ticket','whistle'):
        with wave.open('audio/'+label+'.wav') as f:
            assert f.getframerate()==m.SR and f.getnchannels()==1
            data=np.frombuffer(f.readframes(f.getnframes()),'<i2')
            assert abs(data).max()<30000 and abs(data[-1])<100 and abs(data[0])<100
    print('Three synchronized rail scores and two calls verified.')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    if not parser.parse_args().check:
        for song in PARTS: compose(song)
        calls()
    check()
