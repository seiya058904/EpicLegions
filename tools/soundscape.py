"""Deterministic regional beds, short battle cues and an adaptive score pickup."""
import argparse
import subprocess
from pathlib import Path
import wave
import numpy as np
import music as m

ROOT=Path(__file__).resolve().parents[1]
SR=m.SR
AUDIO=ROOT/'audio'
TAU=m.TAU
BEDS=['rain','furnace','turbines','heights']
CUES=['fanfare','buckler','crackle','timbers','wings','muster']


def note(track,start,source,gain,pan):
    first=round(start*SR)
    n=min(len(source),len(track)-first)
    track[first:first+n]+=source[:n,None]*gain*np.sqrt([1-pan,1+pan])


def bed(name):
    t=m.timeline(12.)
    mix=np.zeros((len(t),2))
    for c in range(2):
        n=m.noise(t)
        roll=m.wood(84,n)
        spray=m.wood(5,n)
        swell=.55+.22*np.sin(TAU*t/4.+c)+.13*np.cos(TAU*t/3.+c)
        if name=='rain':
            mix[:,c]=(.42*spray+.18*n+.29*roll)*swell
        if name=='furnace':
            mix[:,c]=(.66*roll+.11*spray+.12*m.wood(230,n))*swell
        if name=='turbines':
            mix[:,c]=.22*roll+.08*spray+(.12*np.sin(TAU*51*t)+.05*np.sin(TAU*102*t))*swell
        if name=='heights':
            mix[:,c]=(.46*roll+.12*m.wood(32,n))*swell
    if name in ('rain','furnace'):
        for j in range(94 if name=='rain' else 49):
            d=m.timeline(.09)
            blip=m.rng.uniform(540,2600)
            drop=np.sin(TAU*blip*(d+3*d*d))*.8 if name=='rain' else m.wood(3,m.noise(d))*.83
            note(mix,m.rng.uniform(.1,11.83),drop*np.exp(-125*d),m.rng.uniform(.13,.64),m.rng.uniform(-.9,.9))
    if name=='turbines':
        for j in range(16):
            d=m.timeline(.35)
            wheel=m.wood(35,m.noise(d))*np.exp(-23*d)
            for delay in (0,.122):
                note(mix,.75*j+delay,wheel,.43 if delay else .65,j/12.-.6)
    if name=='heights':
        for j,pos in enumerate([1.4,1.58,4.1,8.4,8.69,9.02]):
            note(mix,pos,m.voice('chime',[95,102,107,102,90,95][j],.38),.14,.5*(-1)**j)
    # Crossfade the two independent edges of a long stochastic loop.
    n=round(SR*.32)
    alpha=np.linspace(0.,1.,n)[:,None]
    mix[:n]=mix[:n]*alpha+mix[-n:]*(1-alpha)
    return mix[:-n]


def cue(kind):
    if kind=='fanfare':
        out=m.timeline(2.)*0.
        # Open fifth and octave keep the pickup consonant in major and minor.
        for key,dt,d,gain in [(50,0.,.26,.45),(57,.13,.14,.36),(62,.26,.61,.4),
                               (69,.26,.53,.18),(74,.39,.33,.24),(81,.52,.28,.13)]:
            a=m.voice('horn' if key<70 else 'pluck',key,d)
            i=round(dt*SR)
            out[i:i+len(a)]+=a*gain
        return out[:round(1.48*SR)]
    t=m.timeline({'buckler':.52,'timbers':.99,'crackle':.59,'wings':.55,'muster':.62}[kind])
    n=m.noise(t)
    if kind=='buckler':
        return sum(.23*np.sin(TAU*f*t)*np.exp(-d*t) for f,d in [(198,22),(463,14),(1245,21),(3640,43)])+.31*n*np.exp(-118*t)
    if kind=='timbers':
        a=m.wood(108,n)*.54*np.exp(-5*t)
        for start in (0.,.09,.145,.24,.32,.363,.59,.7):
            u=t-start
            a+=(.72*m.wood(6,m.noise(t))+.47*np.sin(TAU*89*u))*np.exp(-np.abs(u)*33)*(u>0)
        return a
    if kind=='crackle':
        a=.12*m.wood(14,n)*np.exp(-11*t)
        for j in range(17):
            u=t-m.rng.uniform(.01,.46)
            a+=np.exp(-np.abs(u)*388)*.49*np.sin(TAU*m.rng.uniform(880,3580)*u)
        return a
    if kind=='wings':
        return (.19*m.wood(13,n)+.48*m.wood(61,n))*np.sin(t*np.pi/.55)**2*(.67+.33*np.sin(34*t))
    out=np.zeros_like(t)
    for j,dt in enumerate((0.,.083,.185,.315)):
        u=t-dt
        out+=np.exp(-np.abs(u)*26)*(u>=0)*(.5*np.sin(TAU*(87+j*8)*u)+.42*m.wood(9,m.noise(t)))
    return out


def verify(name,ext,channels):
    path=AUDIO/(name+'.'+ext)
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','f32le','-acodec','pcm_f32le','-'])
    a=np.frombuffer(raw,dtype='<f4').reshape(-1,channels)
    assert .35<len(a)/SR<12 and .014<np.sqrt(np.mean(a**2))<.6 and np.max(np.abs(a))<1.,name
    if ext=='ogg':
        assert len(a)==round(11.68*SR) and np.std(a[:,0]-a[:,1])>.05
    else:
        with wave.open(str(path),'rb') as inp: assert inp.getframerate()==SR and inp.getnchannels()==1
    print(name,round(len(a)/SR,3),'s peak',round(float(np.max(abs(a))),3))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    for name in BEDS+CUES:
        loop=name in BEDS
        if not args.check: m.save(name,bed(name) if loop else cue(name),loop,.6 if loop else .84)
        verify(name,'ogg' if loop else 'wav',2 if loop else 1)
