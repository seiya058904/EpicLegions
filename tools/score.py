"""Coastal scores, synchronized combat stems and four short interface cues."""
from argparse import ArgumentParser
import subprocess
import numpy as np
import music as m

# One character per eighth, '.' is a rest and '_' carries a note.
# Degrees 0..6 ascend from the tonic, 7..9 continue in the next octave.
SEA=[
    (0,'2_427_'),(4,'6_412_'),(5,'3_2321'),(0,'0_2_..'),
    (3,'3_537_'),(1,'8_7653'),(4,'4__621'),(4,'1___04'),
    (0,'7_427_'),(2,'9_8764'),(5,'5_2354'),(1,'3___12'),
    (3,'3_575_'),(4,'4_126_'),(0,'7_2421'),(0,'0__..1')]
MIST=[
    (0,'4__20.'),(6,'1_342_'),(3,'3__5_4'),(0,'2__...'),
    (1,'1__3_1'),(3,'0_235_'),(5,'4__210'),(6,'1__...'),
    (0,'7__4_2'),(2,'4_679_'),(3,'8__754'),(6,'6__4_.'),
    (3,'5_432_'),(4,'1__6_4'),(0,'0_214_'),(0,'2__..0')]
CLOCK=[
    (0,'0.47_570'),(5,'5_790_5.'),(3,'3.58_675'),(4,'4___1_6.'),
    (0,'7.45.472'),(2,'4_642.12'),(5,'3_2357_5'),(4,'4__6.1.4'),
    (3,'8.757_53'),(5,'5_9_8_70'),(6,'6.461_3.'),(4,'4__1_6..'),
    (3,'5_3.8.75'),(0,'7_4.2_4.'),(4,'6_4.1_64'),(0,'7____...')]
SONGS=[
    ('sails',.177,[0,2,4,5,7,9,11],62,SEA),
    ('mist',.213,[0,2,3,5,7,9,10],64,MIST),
    ('clock',.159,[0,2,3,5,7,8,11],57,CLOCK)]
ALL=m.songs[1:]+SONGS


def tone(instrument,note,duration):
    if instrument not in ('fife','glass','box','clave','concertina','harbor'):
        return m.voice(instrument,note,duration)
    t=m.timeline(duration+(.5 if instrument in ('glass','box') else .14))
    f=440*2**((note-69)/12)
    p=m.TAU*t*f
    s=np.sin
    release=np.clip((duration+.13-t)/.13,0,1)**2
    if instrument=='fife':
        q=p+.19*s(m.TAU*5.7*t)*np.clip((t-.1)*4,0,1)
        return (s(q)+.24*s(2*q)+.075*s(q*3)+.024*m.noise(t))*np.minimum(1,t*88)*release*(.68+.32*np.exp(-8*t))
    if instrument=='concertina':
        q=p+.09*s(t*38)
        a=s(q)+.45*s(2.004*q)+.3*s(q*3)+.13*s(4*q)+.085*s(5*q)
        return a*np.minimum(1,t*28)*release*(.45+.23*np.exp(-4*t))
    if instrument in ('glass','box'):
        ringing=instrument=='glass'
        a=s(p)*np.exp(-t*(3 if ringing else 6))
        a+=.29*s(2.001*p)*np.exp(-t*6)+.095*s(p*4.23)*np.exp(-t*10)
        a+=m.noise(t)*.17*np.exp(-t*205)
        return a*np.minimum(1,t*640)*np.clip((duration+.5-t)/.46,0,1)**1.6
    if instrument=='clave':
        return (s(p)+.5*s(p*2.63)+.2*m.noise(t))*np.exp(-t*38)*release
    return (s(p*.995)+s(p*1.005)+.23*s(p*2))*release*np.minimum(1,t*12)*.5


def compose(song):
    title,beat,scale,key,bars=song
    size=8 if title=='clock' else 6
    n=round(beat*size*32*m.SR)
    pieces=[np.zeros((n,2)),np.zeros((n,2))]

    def pitch(degree):
        return key+scale[degree%7]+12*(degree//7)

    def put(voice,at,note,d,gain,pan=0,layer=0):
        track=pieces[layer]
        sound=tone(voice,note,d*beat)
        sample=sound[:,None]*np.array([1-pan,1+pan])*gain
        head=round(at*beat*m.SR)%n
        span=min(len(sample),n-head)
        track[head:head+span]+=sample[:span]
        if span<len(sample): track[:len(sample)-span]+=sample[span:]

    for i,(root,phrase) in enumerate(bars*2):
        at=i*size
        half=size//2
        chord=[root-7,root-5,root-3]
        if root>=4: chord=[root-10,root-7,root-5]
        # The combat layer stays on the same pulse and harmonic progression
        # as its companion, including the original two campaign scores.
        for step in [0,half]+([half+1,size-.5] if i%4==3 else [size-1]):
            put('drum',at+step,29 if step==0 else 36,1.1,.43 if step==0 else .26,-.1,1)
        for step in ([1,2,4,5] if size==6 else [1,2,3,5,6,7]):
            put('snare',at+step,56,.38,.096 if step%half!=half-1 else .22,.21,1)
        if i%4==3:
            for j in range(4):
                put('snare',at+size-1+j*.25,54,.22,.106+j*.025,.25,1)
        for step in [0,half+.5]:
            put('horn',at+step,pitch(root-7),1.83 if not step else 1.0,.19,-.23,1)
            put('horn',at+step,pitch(root-3),1.56 if not step else 1.0,.124,.25,1)
        if title in ('march','eclipse'): continue
        assert len(phrase)==size,phrase
        # A quiet six-beat answer for the fog, a bright whistle and accordion
        # for the fleet, or a winding eight-tooth escapement in the two ports.
        for j,p in enumerate(chord):
            put('bow' if title!='sails' else 'concertina',at,pitch(p),size-.6,.049 if title!='mist' else .071,[-.47,.48,.25][j])
        for step in [0,half]:
            put('bass',at+step,pitch(root-14+(4 if step else 0)),half-.25,.23 if not step else .164)
            if title=='sails':
                put('drum',at+step,35,.73,.285 if step==0 else .148,-.15)
                put('tap',at+step+2,0,.2,.131,.35)
                if i%4==3: put('snare',at+step+1.5,55,.6,.134,.24)
        for j in range(size):
            p=chord[([0,2,1,2,0,1,2,1] if i%2 else [1,0,2,1,2,0,1,2])[j]]
            if title=='clock':
                put('box',at+j,pitch(p+7*(j%2)),1.1,.109,(-.53 if j%2 else .43))
                put('clave',at+j,79 if j%2 else 73,.5,.079 if j%2 else .135,.4)
            elif title=='mist':
                put('pluck',at+j,pitch(p+7*(j%3==1)),1.74,.15,-.32)
                if j in (0,3): put('drum',at+j,31,1.3,.181,-.11)
            else:
                if j%3==1:
                    for q in chord: put('pluck',at+j,pitch(q),1.2,.128,-.29)
                else: put('pluck',at+j,pitch(p),1.83,.151,-.25)
        melody={'sails':('fife','concertina'),'mist':('harbor','fife'),'clock':('box','reed')}[title][(i//8)%2]
        for j,ch in enumerate(phrase):
            if not ch.isdigit(): continue
            length=1
            while j+length<size and phrase[j+length]=='_': length+=1
            p=pitch(int(ch)+(7 if title=='clock' else 0))
            if title!='clock' and i%4==3 and j==size-1: put('box',at+j-.5,p+7,.33,.093,.5)
            if title=='sails' and melody=='fife':
                put('fife',at+j,p+12,length*.83,.17,.16)
                put('concertina',at+j,p,length*.80,.11,-.17)
            else:
                put(melody,at+j,p,length*.84,.23 if melody!='box' else .254,.06)
            if i>=16 and j%half==0:
                put('glass' if title!='clock' else 'harbor',at+j,p+(-12 if title=='clock' else 12),length,.105,.34)
            if title=='mist' and j==0: put('glass',at+j,p+12,1.48,.143,.28)
    for layer,track in enumerate(pieces):
        if layer==0 and title in ('march','eclipse'): continue
        for delay,wet in ((.083,.096),(.147,.066),(.318,.04),(.481,.025)):
            track+=np.roll(track[:,::-1],round(delay*m.SR),axis=0)*wet
        name=title+('-drums' if layer else '')
        # Suppress abrupt percussion transients on the loop boundary.
        track[:96]*=np.linspace(.02,1,96)[:,None]
        track[-96:]*=np.linspace(1,.02,96)[:,None]
        m.save(name,track)
        print(name,n,'frames')


def accents():
    t=m.timeline(.26)
    crinkle=m.wood(3,m.noise(t))-m.wood(16,m.noise(t))*.17
    env=np.sin(np.pi*t/.26)**2*(.8+.18*np.sin(t*122)+.24*np.sin(t*394))
    m.save('page',crinkle*.33*env+tone('clave',82,.12)[:len(t)]*.28,False)
    bell=tone('glass',81,.74)+tone('glass',88,.74)*.4
    m.save('toll',bell+.46*tone('glass',69,.74),False)
    a=m.timeline(1.4)*0
    for i,n in enumerate((50,57,62,69)):
        k=round([0,.092,.19,.42][i]*m.SR)
        line=tone('horn',n,[.11,.11,.16,.65][i])
        a[k:k+len(line)]+=line*.72
    m.save('bugle',a,False)
    t=m.timeline(12)
    a=np.stack([m.wood(58,m.noise(t))*.29+m.wood(9,m.noise(t))*.102+m.wood(245,m.noise(t))*.32 for _ in range(2)],axis=1)
    for i in range(2):
        a[:,i]*=.09+.32*(.5+.5*np.sin(t*m.TAU/4.+i*.55))**2+.115*np.sin(t*m.TAU/3.)**2
    for k in (2.3,2.75,9.18):
        v=m.timeline(.55)
        line=np.sin(m.TAU*(1120*v+534*v**2-990*v**3))*(np.sin(np.pi*v/.55)**5)
        a[round(k*m.SR):round(k*m.SR)+len(line)]+=line[:,None]*[.035,.064]
    m.save('surf',a)


def decoded(name):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i','audio/'+name+'.ogg','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)


def check():
    for title,beat,_,_,_ in ALL:
        a=decoded(title)
        b=decoded(title+'-drums')
        expected=round(beat*(8 if title=='clock' else 6)*32*m.SR)
        assert len(a)==len(b)==expected,(title,len(a),len(b),expected)
        for clip in [a,b]:
            assert np.isfinite(clip).all() and .03<np.sqrt(np.mean(clip**2))<.4
            assert abs(clip).max()<1.0
            assert abs(clip[0]-clip[-1]).max()<.25
        print(title,len(a),'samples, peak',round(float(abs(a).max()),3),'seam',round(float(abs(a[0]-a[-1]).max()),3))
    print('Five aligned scores plus stems verified.')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if not args.check:
        for song in ALL: compose(song)
        accents()
    check()
