"""Integer directional sprites for arrows, bolts, spent shafts and hoof dust."""
from argparse import ArgumentParser
from math import cos, sin, tau
from pathlib import Path
from PIL import Image
from landscape import Sheet

PATH=Path(__file__).resolve().parents[1]/'art'/'ordnance.png'
INK='291b34'
GOLD='ffc639'
FIRE='df5e25'
LIT='fffbdf'
WOOD='f1ac5b'
STEEL='92a2c6'


def dart(step,kind,red):
    d=Sheet(48,48)
    a=tau*step/32
    f,g=cos(a),sin(a)
    def xy(x,y):
        return 24+round(f*x-g*y),24+round(g*x+f*y)
    # Painter order matters. Solid stepped outline then the three clusters of color.
    def line(x,y,u,v,col):
        d.line(col,*xy(x,y),*xy(u,v))
    tail=('eb4453','ff9776') if red else ('1e7ec9','68f2ff')
    if kind==1: tail=(FIRE,GOLD)
    if kind==4:
        # Compact, muted shafts keep a 48-strong volley from becoming
        # opaque. Special golden arrows retain the original large head.
        line(-8,0,0,0,INK)
        line(-5,0,-1,0,'db7d3f' if red else 'd8ad68')
        line(-2,-1,0,0,LIT)
        line(-2,1,0,0,GOLD)
        d.dot(*xy(-7,0),tail[0])
        return d
    n=[9,10,19,6][kind]
    for x,y in [(1,0),(-1,0),(0,-1),(0,1)]:
        line(-n+x,y,x,y,INK)
        for s in [-1,1]:
            line(-n+x,y+s,-n+2+x,y,INK)
            line(-2+x,y+s,x,y,INK)
    line(-n,0,-1,0,WOOD)
    if kind==2:
        line(-n,-1,0,-1,INK)
        line(-n,1,0,1,INK)
        line(-n+1,0,-3,0,FIRE)
        line(-n+3,-1,-3,-1,GOLD)
        for s in [-1,1]:
            line(-n,s*2,-n+4,s,INK)
            line(-5,s*2,-1,s,INK)
            line(-5,s,-1,0,GOLD)
    line(-n,-1,-n+2,0,tail[1])
    line(-n,1,-n+2,0,tail[0])
    line(-2,1,0,0,STEEL if kind!=1 else FIRE)
    line(-2,-1,0,0,LIT)
    d.dot(*xy(-1,0),GOLD if kind in (1,2) else LIT)
    return d


def dust(frame):
    d=Sheet(24,14)
    for i,(x,y) in enumerate([(9,10),(15,10),(5,11),(20,9)]):
        k=frame-i%2
        if not 0<=k<6: continue
        r=[1,3,3,2,1,0][k]
        x=x-k
        y-=round(k*(.5+.29*i))
        d.egg(x,y,r,r,'9b5946')
        d.egg(x,y-1,r,max(0,r-1),'e7ae6c')
        if k in (1,2,3): d.box(x-1,y-r,2,1,'ffe59a')
    return d


def build():
    atlas=Sheet(768,976)
    for row in range(10):
        for i in range(32):
            cell=dart(i,row//2,row%2)
            x,y,u,v=cell.im.getbbox()
            assert x>0 and y>0 and u<48 and v<48
            assert cell.im.getpixel((24,24))[3]==255
            atlas.paste(cell,48*(i%16),row*96+48*(i//16))
    for i in range(7): atlas.paste(dust(i),24*i,960)
    return atlas.im


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    image=build()
    if parser.parse_args().check:
        with Image.open(PATH) as saved:
            assert image.size==saved.size and image.tobytes()==saved.tobytes()
        print("320 directional frames + 7 hoof beats match; heads pinned to the trajectory.")
    else:
        image.save(PATH,optimize=True)
