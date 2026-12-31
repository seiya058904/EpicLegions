"""Twelve native frames per secondary effect. Actor space stays open in the centre."""
from argparse import ArgumentParser
from math import cos, sin, pi, tau
from random import Random
from PIL import Image
from landscape import Sheet, OUT

SIZE=80
STEPS=12
ICE=['363aa0','4292e2','54e9ff','eaffff']
EMBER=['9e2944','fc5621','ffc529','fff1a0']


def shard(d,x,y,theta,h,w,p):
    u,v=round(h*cos(theta)),round(h*sin(theta))
    a,b=round(w*sin(theta)),-round(w*cos(theta))
    d.poly(p[0],x-u,y-v,x+a,y+b,x+u,y+v,x-a,y-b)
    d.poly(p[1],x-u,y-v,x,y,x+u,y+v,x-a,y-b)
    d.poly(p[2],x+a,y+b,x,y,x+u,y+v)
    d.line(p[3],x+u,y+v,x,y)


def sparks(d,t):
    for j in range(8):
        a=-.22-j*.29
        q=max(0,t-(j%3)*.06)
        if q==0 or q>.62+(j%4)*.11: continue
        def point(u):
            r=(1-(1-u)**2)*(28+j%3*5)
            return 40+round(r*cos(a)),56+round(r*sin(a)+16*u*u)
        x,y=point(q)
        d.line(EMBER[1],*point(max(0,q-.19)),x,y)
        d.line(EMBER[2],*point(max(0,q-.10)),x,y)
        d.dot(x,y,EMBER[3])
    if t<.29:
        h=round(10*(1-t/.29))
        d.line('fff8cc',40,56-h,40,56+h)
        d.line('fff8cc',40-h,56,40+h,56)


def sweep(d,t):
    for j in range(5):
        r=6+round(26*(1-(1-t)**3))
        a=t*3.7+j*tau/5
        for i in range(21):
            q=i/21
            w=max(0,round(5*sin(pi*q)*(1-t*1.1)))
            angle=a+q*.96
            length=r-9*q*(1-t)+sin(i*.42+j)*1.4
            x=40+round(cos(angle)*length)
            y=40+round(sin(angle)*length-5*t)
            if w<=0 and (i+j)%4: continue
            d.egg(x,y,w,w,EMBER[1])
            if w: d.egg(x,y+1,w-1,w-1,EMBER[2])
            if w>2: d.egg(x,y+1,w-2,w-2,EMBER[3])
    for j in range(15):
        a=j*2.4
        r=9+((j*31)%13+16)*t
        x=40+round(r*cos(a))
        y=45+round(r*sin(a)-11*t)
        d.box(x,y,1,1+j%2,EMBER[j%3+1])


def frost(d,t):
    for i in range(10):
        a=-.37-i*.26
        w=2+i%3
        u=max(0,(t-.06*(i%3))*1.2)
        x=40+round(cos(a)*u*31)
        y=63+round(sin(a)*u*(68+4*i)-4+50*u*u)
        if u<.96: shard(d,x,y,a+(1 if i%2 else -1)*u*2.7,max(2,round((w+3)*(1-u*.71))),round(w*(1-u*.8)),ICE)
    for j in range(5):
        x=24+j*8
        height=round((1+sin(j*.7))*(1-t)*10)
        if height>1: shard(d,x,65-height//2,-1.92+j*.25,height//2,2,ICE)


def electric(d,t):
    rng=Random(61+int(12*t)//2)
    for j in range(4):
        d.dot(40+round((j*2-3)*t*9),58-round(t*24)+j*2,ICE[j%2+2])
    for sign in (-1,1):
        x,y=40,64
        for j in range(7):
            dx=sign*(4+j%3)
            dy=rng.randint(-7,3)
            if j<2: dy=0
            if j<2+int(7*t) and j+4>round(9*t):
                d.line('7047bb',x,y+1,x+dx,y+dy+1)
                d.line(ICE[3 if t<.34 else 2],x,y,x+dx,y+dy)
                if j in (2,4):
                    d.line(ICE[2],x,y,x-sign*4,y-6,x+sign*1,y-9,x-sign*5,y-20)
                    d.dot(x-sign*5,y-20,'ffffff')
            x+=dx
            y+=dy


def step(d,t):
    for i in range(5):
        x=45-round((i*4+8)*t)
        h=round(sin(t*pi)*(i+3))
        y=65-h
        w=max(1,round(4*(1-t)))
        d.egg(x,y,w,w//2,'271b4365')
        d.box(x-w,y-1,w+1,1,'ffdc9ca2')
        if i%2==0: d.dot(x-1,y-2,'fff9cdba')


def vortex(d,t):
    # A pair of split ellipses under the downstroke of large wings.
    for j in range(2):
        r=6+round(t*28)-j*6
        if r<4: continue
        for i in range(96):
            a=i*tau/96
            if sin(3*a+t*4)<.16: continue
            d.dot(40+round(cos(a)*r),64+round(sin(a)*r*.19)-j*2,'e8fdffe0' if j==0 else 'bfdde49d')


def scatter(d,t):
    for i in range(9):
        a=i*2.399
        x=40+round(cos(a)*(12+t*23))
        y=55+round(sin(a)*(6+t*7)-32*t+7*t*t)
        p=3 if i%3==1 else 2
        d.line(EMBER[p],x-2,y+1,x,y-1,x+1,y-1)
        d.dot(x+1,y-2,'ffffff')


def arc(d,t):
    r=18+round(t*8)
    for i in range(30):
        q=i/30
        a=-2.2+t*2.5+q*1.24
        w=round(sin(q*pi)*(1-t)*2)
        x,y=40+round(cos(a)*r),56+round(sin(a)*r)
        if w or i%3==0:
            d.egg(x,y,w,w,'fff5b3' if q>.5 else 'ffae38')
            if w: d.dot(x,y,'ffffff')


PAINTERS=[sparks,sweep,frost,electric,step,vortex,scatter,arc]


def make():
    out=Sheet(SIZE*STEPS,SIZE*len(PAINTERS))
    for row,paint in enumerate(PAINTERS):
        frames=set()
        for i in range(STEPS):
            f=Sheet(SIZE,SIZE)
            paint(f,(i+.25)/STEPS)
            frames.add(f.im.tobytes())
            out.paste(f,SIZE*i,SIZE*row)
        assert len(frames)>=10,(paint.__name__,len(frames))
    return out


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    result=make()
    if parser.parse_args().check:
        with Image.open(OUT.parent/'fx/afterglow.png') as saved:
            assert result.im.tobytes()==saved.tobytes()
        print('96 secondary VFX frames match')
    else: result.im.save(OUT.parent/'fx/afterglow.png',optimize=True)
