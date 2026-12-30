"""The four title glyphs, drawn as chunky custom 16-unit lettering."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image, ImageDraw

image=Image.new('RGBA',(221,63))
pen=ImageDraw.Draw(image)
ink='#271b34'
copper='#9a4535'
honey='#ffae39'
light='#fff7d3'
points=set()
def box(x,y,w,h):
    for a in range(x,x+w):
        for b in range(y,y+h):
            points.add((a+offset,b))

# 史
offset=0
box(1,3,14,2); box(1,5,2,4); box(13,5,2,4); box(1,7,14,2)
box(7,0,2,11); box(6,10,2,2)
for x,y in [(1,10),(3,11),(5,12),(7,12),(9,13),(12,14)]:
    box(x,y,3,2)
box(4,12,3,2); box(0,14,4,2); box(2,13,3,2)
# 诗
offset=18
box(1,0,2,2); box(2,1,2,2); box(0,5,4,2); box(2,6,2,9)
box(3,12,2,2); box(4,11,1,2)
box(6,2,9,2); box(9,0,2,6); box(5,5,11,2)
box(5,8,11,2); box(12,7,2,9); box(10,14,4,2)
box(6,11,2,2); box(7,12,2,2)
# 军
offset=36
box(0,0,16,2); box(0,1,2,3); box(14,1,2,3)
box(2,4,12,2); box(5,2,2,3); box(4,5,2,2); box(3,6,2,2); box(2,7,2,2)
box(2,8,12,2); box(7,6,2,10); box(0,11,16,2)
# 团
offset=54
box(0,0,16,2); box(0,1,2,15); box(14,1,2,15); box(0,14,16,2)
box(3,5,10,2); box(9,3,2,10); box(7,11,4,2)
for x,y in [(7,7),(6,8),(5,9),(4,10),(3,11)]: box(x,y,2,2)
def stamp(dx,dy,margin,color):
    for x,y in points:
        a,b=x*3+5+dx,y*3+4+dy
        pen.rectangle((a-margin,b-margin,a+2+margin,b+2+margin),fill=color)
stamp(0,5,4,ink); stamp(0,0,4,ink)
stamp(0,4,0,copper); stamp(0,2,0,honey)
for x,y in points:
    a,b=5+3*x,4+3*y
    pen.rectangle((a,b,a+2,b+2),fill=light if y<9 else ('#ffe18a' if y==9 else '#ffca4e'))
    if (x,y-1) not in points: pen.line((a,b,a+2,b),fill='#ffffff')
if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    path=Path(__file__).resolve().parents[1]/'art'/'wordmark.png'
    if args.check:
        with Image.open(path) as saved:
            assert saved.size==image.size and saved.tobytes()==image.tobytes()
    else: image.save(path)
    print("Four hand-shaped logotype glyphs verified.")
