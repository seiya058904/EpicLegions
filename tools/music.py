"""Original miniature scores for the three campaigns and a field recording substitute.
Run from the project root with Python, numpy and ffmpeg. Times are in eighth notes.
"""
import subprocess
import numpy as np
import wave
from pathlib import Path

SR=32000
TAU=2*np.pi
rng=np.random.default_rng(1357)
def timeline(d):
    return np.arange(round(SR*d))/SR

def noise(t):
    return rng.normal(0,1,len(t))

def wood(t,n):
    return np.convolve(n,np.ones(t)/np.sqrt(t),mode='same')

def voice(kind,note,d):
    release={'reed':.15,'horn':.19,'bow':.29,'pluck':.52,'bass':.10,'chime':.52}.get(kind,.13)
    t=timeline(d+release)
    f=440*2**((note-69)/12)
    x=TAU*t*f
    vibrato=np.sin(t*TAU*5.35)*np.minimum(t*4,1)*.28
    p=x+vibrato
    s=np.sin
    env=np.minimum(1,np.maximum(0,(d+release-t)/release))**1.6
    if kind=='reed':
        a=s(p+.13*s(p))+s(2*p)*.17+s(3*p)*.15+s(5*p)*.036
        wave=(a+.036*noise(t))*np.minimum(t*23,1)*(.59+.4*np.exp(-5*t))
    elif kind=='horn':
        a=0
        for k in range(1,7):
            a+=s(p*k*.998+0.02)*(.76**k)/k+s(p*k*1.002)*(.83**k)/k
        wave=a*np.minimum(t*18,1)*(.6+.28*s(t*12))
    elif kind=='bow':
        wave=0
        for off in (.994,1.002,1.007):
            wave+=sum(s(k*off*p+off*40)/k for k in range(1,8))*.28
        wave=wave*np.minimum(t*7,1)
    elif kind=='pluck':
        wave=sum(s(k*x*(1+.0004*k))*np.exp(-t*(3+2*k))/k**.85 for k in range(1,7))
        wave=(wave+wood(5,noise(t))*.09*np.exp(-150*t))*np.minimum(t*480,1)
    elif kind=='chime':
        wave=(s(x)*.67+s(2.005*x)*.18+s(3.012*x)*.09+s(4.19*x)*.05)*np.exp(-t*4)
    elif kind=='bass':
        wave=(s(x+.25*s(x))+s(x*2.01)*.18)*np.minimum(t*54,1)*np.exp(-t*1.95)
    elif kind=='drum':
        wave=(s(TAU*(t*f+4.8*(1-np.exp(-t*29))))+.33*wood(12,noise(t))*np.exp(-33*t))*np.exp(-11*t)
    elif kind=='snare':
        wave=(.5*wood(3,noise(t))+.62*s(x)*np.exp(-27*t))*np.exp(-15*t)
    elif kind=='tap':
        a=noise(t)
        wave=(a-np.roll(a,1))*.27*np.exp(-65*t)
    return wave*env

def save(name,a,loop=True,peak=.84):
    a=np.tanh(a)
    a=a/max(.06,np.max(np.abs(a)))*peak
    data=(a*32767).astype('<i2')
    if loop:
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','pipe:0',
                        '-c:a','libvorbis','-q:a','4','audio/'+name+'.ogg'],input=data.tobytes(),check=True)
    else:
        with wave.open('audio/'+name+'.wav','wb') as f:
            f.setparams((1,2,SR,0,'NONE','NONE'))
            f.writeframes(data.tobytes())

# Each tuple specifies a diatonic chord root and a compact melodic phrase.
# Capital letters sustain for 2 pulses. '-' is a rest.
songs=[
('banner',.213,[0,2,4,5,7,9,11],62,[
 (0,'EfgGe'),(4,'DbA-c'),(5,'bccEd-'),(3,'C-A-g'),(0,'gfeD-d'),(1,'Cdcb-a'),(4,'BdeD-'),(0,'C--a-b'),
 (0,'CegAe'),(2,'BgfEd'),(3,'eabC-b'),(0,'DaB-g'),(5,'abcedc'),(1,'Babcd-'),(4,'efgD-b'),(0,'C----')]),
('march',.176,[0,2,4,5,7,9,10],60,[
 (0,'CceG-'),(0,'gagEc-'),(3,'Ffefga'),(4,'G-De'),(5,'Aagbca'),(3,'GfeF-'),(1,'Dedf-d'),(4,'B--ab'),
 (0,'CegC-'),(4,'baGfd-'),(5,'eceda-'),(3,'C-efg'),(1,'FafDe'),(4,'fgab-g'),(0,'CeG-e'),(0,'C----')]),
('eclipse',.191,[0,2,3,5,7,8,10],62,[
 (0,'C-gf-'),(5,'efG-E'),(6,'DddF-'),(0,'ecG--'),(3,'ffgf-e'),(5,'C-cba'),(1,'BabaG'),(4,'D-dde'),
 (0,'GgfGe'),(6,'Ffed-c'),(5,'CeA-g'),(2,'EgG--'),(3,'AafFe'),(1,'D-fgf'),(4,'edbcD-'),(0,'C----')])]
def originals():
    for title,beat,scale,key,bars in songs:
        out=np.zeros((round(beat*6*32*SR),2))
        def scale_note(i):
            return key+scale[i%7]+12*(i//7)
        def place(k,t,p,d,v,pan=0):
            a=voice(k,p,d*beat)*v
            start=round(beat*SR*t)
            stop=min(len(out)-start,len(a))
            if stop>0:
                a2=a[:,None]*np.array([1-pan,1+pan])
                out[start:start+stop]+=a2[:stop]
                if stop<len(a):
                    out[:len(a)-stop]+=a2[stop:]
        for i,(root,phrase) in enumerate(bars*2):
            b=i*6
            melody='reed' if title=='banner' or 8<=i<16 or 24<=i<32 else 'horn'
            chord=[root-7,root-5,root-3]
            if root>=4: chord=[root-10,root-7,root-5]
            for j,n in enumerate(chord):
                place('bow',b,scale_note(n),5.5,.058,[-.35,.38,.14][j])
            for j in range(6):
                p=chord[[0,2,1,2,0,1][j]]+(7 if j%3==1 else 0)
                place('pluck',b+j,scale_note(p),1.3,.155 if title=='banner' else .118,-.32)
                if title!='banner' or i>=16:
                    place('tap',b+j,0,.07,.16 if j%3==0 else .08,.34)
            r=root-14
            for at,n in [(0,r),(3,r+4),(5,r)]:
                place('bass',b+at,scale_note(n),2.5 if at==0 else .85,.245 if at==0 else .16)
            if title!='banner':
                for k in ([0,2,4] if i%4==3 else [0,4.5]):
                    place('drum',b+k,33,.9,.39 if k==0 else .22)
                place('snare',b+3,53,.7,.24,.12)
                if i%4==3:
                    for k in (4,4.5,5,5.5):
                        place('snare',b+k,55,.45,.105,-.18)
            t=0
            for char in phrase:
                length=2 if char.isupper() else 1
                if char!='-' and t<6:
                    p=scale_note('cdefgab'.index(char.lower())+7)
                    if char.lower() in 'ab':p-=12
                    if i<16 or i>=24 or title!='banner':
                        place(melody,b+t,p-(12 if melody=='horn' else 0),length*.79,.203,.07)
                    if i>=16 or i%4==3:
                        place('chime',b+t,p+(0 if i<24 else 12),length*.67,.077,.28)
                t+=length
        for dt,wet in ((.093,.11),(.171,.075),(.298,.045),(.407,.03)):
            out+=np.roll(out[:,::-1],round(dt*SR),axis=0)*wet
        save(title,out)

    for name,notes,step in [('coin',[83,95],.055),('confirm',[72,76,79],.06),('locked',[45,40],.08),
                             ('buy',[67,72,76,79,84],.083),('victory',[62,66,69,74,73,74,78,81,86],.126),
                             ('loss',[67,63,60,55,48],.23),('heal',[86,90,93],.093)]:
        a=timeline(len(notes)*step+1.25)*0.
        for j,n in enumerate(notes):
            k=round(SR*j*step)
            tone=voice('pluck' if name in ('loss','locked') else 'chime',n,step*1.8)
            a[k:k+len(tone)]+=tone
            if name=='victory':
                tone=voice('horn',n-12,step*(4 if j==len(notes)-1 else 1))
                a[k:k+len(tone)]+=tone*.93
        save(name,a[:np.where(abs(a)>.0004)[0][-1]+40],False)
    t=timeline(.65)
    save('bow',(wood(2,noise(t))*np.exp(-t*37)+np.sin(TAU*(357*t+5*np.exp(-t*30)))*np.exp(-t*17))*.6,False)
    save('clang',sum(np.sin(TAU*f*t)*np.exp(-t*d) for f,d in ((638,20),(1112,9),(2140,17),(3285,26))) * .15+noise(t)*np.exp(-t*80)*.45,False)
    t=timeline(18)
    a=np.array([wood(187,noise(t))*.48+wood(28,noise(t))*.23+noise(t)*.029 for i in range(2)]).T
    a*=(.4+.24*np.sin(t*TAU/6)+.14*np.sin(t*TAU/3.6))[:,None]
    for s in (2,2.29,10.6,10.84,11.1):
        k=round(s*SR)
        v=timeline(.18)
        a[k:k+len(v)]+=(np.sin(TAU*(1850*v+1900*v**2))*np.sin(v/.18*np.pi)**3*.42)[:,None]
    save('wind',a)


if __name__=="__main__":
    originals()
