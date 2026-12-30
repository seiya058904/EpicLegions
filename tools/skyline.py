"""Small actors on the far side of the Wind Court, at native resolution."""
from argparse import ArgumentParser
from math import cos,sin,pi,tau,sqrt
from PIL import Image
import landscape as l
from court import INK, IVORY, MILK, GOLD, BRASS, WHEAT, Sheet, stamp, diamond, RUBY

WINE='662345'
RED='e93340'
WHITE='fffedd'
SEA='228add'
BLUE='223e8a'
LIGHT='8febf8'
MIST='e5cad8'


def vane(n,r=37):
    large=r>20
    d=Sheet(80,80) if large else Sheet(40,40)
    center=d.im.width//2
    # Sample the lattice of four cloth vanes in local blade coordinates.
    theta=n*pi/48
    u,v=cos(theta),sin(theta)
    for y in range(-r-1,r+2):
        for x in range(-r-1,r+2):
            a,b=(x*u+y*v),(-x*v+y*u)
            if abs(b)>abs(a): a,b=b,-a
            if a<0: a,b=-a,-b
            a,b=round(a),round(b)
            if a>r: continue
            if large:
                if a<10:
                    if abs(b)>1: continue
                    c=WINE
                elif b<-2 or b>6: continue
                elif a in (10,r) or b in (-2,6): c=WINE
                elif b in (-1,5) or a in (16,23,30): c='e9a566'
                elif b==0: c='fffefa'
                else: c='fff4c3'
            else:
                if a<5:
                    if b!=0: continue
                    c=WINE
                elif b<-1 or b>3: continue
                elif a in (5,r) or b in (-1,3): c=WINE
                else: c=MILK
            d.dot(x+center,y+center,c)
    for j,c in enumerate((INK,'bf5546',GOLD,'ffe887')):
        z=(6,5,3,2)[j] if large else (3,2,1,0)[j]
        d.egg(center,center,z,z,c)
    d.dot(center-1,center-1,WHITE)
    return d


def balloon(d,x,y,r,p,mode=0):
    # A ribbed envelope, each panel narrower towards its far limb.
    height=round(r*.95)
    for j in range(-height,height+1):
        f=j/height
        z=round(sqrt(max(0,1-f*f))*r)
        if z==0: z=2
        d.box(x-z-1,y+j,2*z+3,1,p[0])
        for a in range(-z,z+1):
            if abs(j)==height or abs(a)==z: continue
            t=a/max(1,z)
            swatch=1
            if mode==1: swatch=(int((t+1)*3.5)+int((f+1)*4.5))%2
            elif abs(t)<.18 or .48<abs(t)<.78: swatch=0
            tone=2 if t>.70 or f>.38 else (1 if t>.36 or f>-.32 else 0)
            cloth=(p[3-tone],(WHITE,'ffedbe','fcb28b')[tone])[swatch]
            d.dot(x+a,y+j,cloth)
    d.box(x-3,y-height-1,7,1,p[0])
    d.box(x-r//3,y+height-2,2*(r//3)+1,3,p[0])
    d.box(x-r//3+1,y+height-2,2*(r//3)-1,2,GOLD)


def regatta(n):
    d=Sheet(80,88)
    palette=(WINE,'b12343',RED,'ff6140')
    balloon(d,40,28,27,palette)
    for s in [-1,1]:
        d.line(INK,40+s*10,52,40+s*10,74)
        d.line(INK,40+s*18,47,40+s*12,73)
        for j in range(14):
            y=57+round(2*sin(n*pi/4-j*.42))+(1 if s>0 else -1)
            h=9-max(0,j-10)
            d.box(40+s*(18+j),y,1,h,WINE)
            if j<13: d.box(40+s*(18+j),y+1,1,h-2,RED)
        diamond(d,40+s*24,61+round(2*sin(n*pi/4-6*.42))+(1 if s>0 else -1),2,WHITE)
    stamp(d,32,59,"""
.....#####.....
...##aabbc##...
..#aaabbbbbb#..
.#bbbbbbbbbbc#.
.#bcc#######c#.
.#cc#NNNNNNNN#.
.#cc#NyNNNNyN#.
.#cc#NyNNNNyN#.
.#cc#NNNNNNNN#.
..#bb########..
..##cccccccc#..
.#bbybbbbbybb#.
.#ccybbbbbycc#.
.###########...
""",dict(a=LIGHT,b=SEA,c=BLUE,y=GOLD,N=INK,**{'#':INK}))
    z=[0,0,1,2,3,4,3,1][n]
    for s in (-1,1):
        x=40+s*(9+(2 if s>0 else 0))
        y=72-(z*2 if s>0 else 0)
        d.line(INK,40+s*5,70,x,y)
        d.line(SEA,40+s*5,69,x,y-1)
        d.egg(x,y,3,3,INK)
        d.egg(x,y,2,2,WHITE)
    d.box(26,73,29,5,INK)
    d.box(27,74,27,2,GOLD)
    d.box(29,77,23,8,INK)
    d.box(30,77,21,7,BRASS[1])
    for j in (0,1,2):
        for k in range(4): d.box(30+k*5+j%2*2,78+j*2,4,1,'ffc754')
    return d


def tiny(n):
    d=Sheet(36,56)
    colors=[(BLUE,'1267ad','459ce9','7bdde7'),(WINE,'be3044',RED,'f66343'),
            ('913b4a','ff9635','ffce34','fff585'),('332956','7a4790','cf68be','ff96b5')]
    balloon(d,18,17,14,colors[n],int(n in [0,3]))
    for s in [-1,1]:
        d.line(WINE,18+7*s,29,18+4*s,39)
    d.box(12,38,13,7,INK)
    d.box(13,39,11,5,'b06a4b')
    d.box(13,39,11,2,GOLD)
    return d

def crane(frame):
    d=Sheet(80,56)
    y=29+round(1.3*cos(tau*frame/12))
    # Shoulder, leading edge, four outer primaries and the last short feather.
    # The upstroke folds in at the wrist while the other wing pitches back.
    keys=[
        (37,-10,33,-18,25,-25,13,-19,22,-6),
        (37,-10,32,-18,24,-26,12,-20,22,-6),
        (35,-10,29,-15,17,-21,10,-14,22,-5),
        (34,-7,25,-9,12,-11,9,-4,22,0),
        (33,-2,24,-1,9,1,10,7,22,6),
        (37,4,26,8,17,14,19,20,33,13),
        (40,6,34,12,27,23,37,24,44,12),
        (39,6,35,11,29,22,38,22,41,11),
        (35,2,33,6,24,15,32,18,40,9),
        (37,-6,29,-5,17,6,21,11,32,6),
        (35,-10,30,-9,16,-5,14,0,26,0),
        (39,-8,36,-16,23,-19,14,-13,23,-4)]
    def wing(f,far):
        ax,ay,bx,by,cx,cy,dx,dy,ex,ey=keys[f]
        def pt(u,v):
            if far:
                return 48-round((42-u)*.43)+max(0,v//2),y+round(v*.89)-4
            return u,y+v
        outer,face=('604563','d8b2bd') if far else ('41294c',IVORY)
        shadow='986783' if far else 'e2bdbb'
        # Curved feather fan. Separate the tips with actual negative space.
        outline=[pt(45,-3),pt(ax,ay),pt(bx,by),pt(cx,cy)]
        tips=[]
        for j in range(1,6):
            u=(j-1)/4
            x1=round(dx+(ex-dx)*u-4*sin(pi*u))
            y1=round(dy+(ey-dy)*u)
            notch=pt(round(x1*.69+13),round(y1*.83))
            tip=pt(x1,y1)
            outline.extend([notch,tip])
            tips.append(tip)
        outline.extend([pt(35,3),pt(42,3)])
        if 5<=f<=9:
            # Lead with the outer tip below the horizon. Reversing the contour
            # at this point prevents the primaries from crossing the forearm.
            rx,ry,wx,wy=[(34,8,16,15),(43,9,32,22),(44,8,35,21),
                         (41,5,30,18),(37,3,23,11)][f-5]
            outline=[pt(45,-3),pt(rx,ry),pt(wx+6,wy-1)]
            tips=[]
            for j in range(6):
                u=wx+5-3*j
                v=wy-round((j/5)**2*9)
                outline.extend([pt(u,v),pt(u+1,v-4)])
                tips.append(pt(u,v))
            outline.extend([pt(30,1),pt(36,-1)])
        d.poly(face,*outline)
        d.line(outer,*outline[:-1])
        d.line(shadow,*outline[-3:])
        for x1,y1 in tips[:4]:
            d.line(outer,x1,y1,x1+2,y1)
        for j in range(3):
            f1=(j+1)/4.
            u=round((cx+dx)*.22+21-5*f1)
            v=round((cy*(1-f1)+ey*f1)*.7)
            d.line(shadow,pt(u,v),pt(u+3,v+(1 if v<0 else -1)))
    wing((frame-1)%12,True)
    for j in range(2):
        d.line(INK,33,y+3,12,y+9+j*3,3,y+11+j*3)
        d.line('795267',34,y+4,12,y+10+j*3,3,y+12+j*3)
    d.poly(INK,42,y-5,31,y-5,17,y+2,27,y+3,15,y+6,33,y+6,45,y+5,54,y,62,y-10,70,y-11,62,y-15,57,y-13,49,y-6)
    d.poly(IVORY,42,y-4,32,y-4,20,y+1,30,y+2,19,y+5,33,y+5,45,y+4,53,y-1,62,y-11,68,y-12,62,y-14,57,y-12,49,y-5)
    d.line(MIST,25,y+4,45,y+3,54,y-4)
    d.egg(62,y-13,6,4,INK)
    d.egg(62,y-13,5,3,IVORY)
    d.box(60,y-17,5,2,RED)
    d.box(64,y-14,2,2,INK)
    d.poly(INK,67,y-15,78,y-13,67,y-11)
    d.box(67,y-14,8,1,'f59119')
    wing(frame,False)
    return d


def flyer(n,crow=False):
    d=Sheet(40,28)
    p=('#',INK,'473062','745682',GOLD) if crow else ('#','603958',IVORY,'f9cfbc',INK)
    y=14
    h=round(9*sin(tau*n/12))
    k=round(4*sin(tau*n/12+.62))
    d.line(p[1],13,y+2,3,y+5)
    d.line(p[1],15,y+2,5,y+6)
    d.egg(19,y,8,3,p[1])
    d.egg(19,y-1,6,2,p[2])
    d.poly(p[1],21,y-1,27,y-5,30,y-5,24,y+2)
    d.line(p[2],22,y,28,y-4)
    d.egg(30,y-5,4,3,p[1])
    d.egg(30,y-5,3,2,p[2])
    d.line(GOLD if crow else p[1],34,y-5,38,y-5)
    d.dot(31,y-6,p[4])
    if not crow: d.box(29,y-8,3,1,RED)
    for off,color in [(1,p[1]),(0,p[2])]:
        d.poly(color,23,y-1,18,y-k-2-off,8-off,y-h-1-off,10-off,y-h+3+off,17,y+1+off)
    for j in range(3):
        d.line(p[1],8-j,y-h+j*2,12-j,y-h+j*2+1)
    d.line(p[3],12,y-h+1,18,y-k,21,y-1)
    return d


def scarf(n):
    d=Sheet(144,48)
    for x in range(144):
        t=x/144
        a=(t*3.1+n/12)*tau
        size=round(5+7*t+3*sin(a+.8)*t)
        v=round(43-27*t*t+19*sin(a)*t*(1-t))
        v=min(45,max(size+1,v))
        if x<10: v=round(41+x*.2)
        d.box(x,max(0,v-size),1,size+2,RUBY[0])
        d.box(x,v-size+1,1,size,RUBY[1 if cos(a)>.42 else 2])
        d.box(x,v-size+1,1,2,RUBY[3])
        d.box(x,v-1,1,2,BRASS[1])
        d.dot(x,v-1,GOLD)
        if x%13==2: d.dot(x,v-2,WHITE)
    return d


def bell(n):
    d=Sheet(48,40)
    t=tau*n/16
    shift=round(6*sin(t))
    x=24+shift
    d.line(INK,24,1,x,24)
    d.egg(24,6,7,4,WINE)
    d.egg(24,6,6,3,GOLD)
    d.egg(24,6,3,2,'302751')
    d.box(23,1,3,6,BRASS[1])
    d.box(23,1,1,6,GOLD)
    for h in range(9,30):
        f=round(shift*(h-8)/21)
        r=round(7+6*((h-8)/21)**3.6)
        d.box(24+f-r-1,h,2*r+3,2,INK)
        d.box(24+f-r,h,2*r+1,1,BRASS[1])
        d.box(24+f-r+1,h,2*r-3,1,BRASS[2])
        d.box(24+f-r+2,h,4,1,BRASS[3])
        if h in [12,25]: d.box(24+f-r,h,r*2+1,1,BRASS[0])
    d.egg(x,30,15,4,INK)
    d.egg(x,30,14,3,GOLD)
    d.egg(x,31,12,3,WINE)
    h=round(4*sin(t-.75))
    d.egg(x+h,33,4,4,INK)
    d.egg(x+h,33,3,3,BRASS[1])
    d.egg(x+h-1,32,2,2,BRASS[2])
    return d

def diadem():
    d=Sheet(152,62)
    for y,h,col in [(43,16,WINE),(43,15,'e07624'),(42,14,GOLD),(42,12,'9c3f39')]:
        d.egg(76,y,63,h,col)
    d.egg(76,42,59,10,(0,0,0,0))
    for s in (-1,1):
        for a,c in ((2,WINE),(1,'dd7020'),(0,GOLD)):
            pts=[(0,5),(25,29),(41,13),(58,29),(71,17),(63,46),(48,41),(24,39),(0,38)]
            d.poly(c,*[(76+s*x,y+a) for x,y in pts])
        d.line(WHITE,76,5,76+25*s,29,76+41*s,13,76+58*s,29,76+71*s,17)
        d.line('ed8720',76,34,76+40*s,37,76+63*s,43)
        for x,y,r in [(71,16,4),(41,13,5)]:
            diamond(d,76+x*s,y,r,WINE)
            diamond(d,76+x*s,y,r-1,GOLD)
            diamond(d,76+x*s,y-1,2,WHITE)
        for k,c in [(8,WINE),(7,'9c2343'),(6,'f03762'),(3,'ff8180')]:
            diamond(d,76+40*s,29,k,c)
        diamond(d,74+40*s,27,2,WHITE)
    for y,r,c in [(28,21,WINE),(27,20,GOLD),(27,17,'fffa9c'),(27,15,BLUE),(27,13,'165bc0')]:
        diamond(d,76,y,r,c)
    d.poly(SEA,76,14,89,27,76,40,63,27)
    d.poly(LIGHT,76,14,76,27,63,27)
    d.poly('5bcaff',76,14,76,27,89,27)
    d.poly(BLUE,76,40,76,27,89,27)
    diamond(d,71,22,3,WHITE)
    diamond(d,76,6,5,WINE)
    diamond(d,76,5,4,GOLD)
    d.box(75,4,2,2,WHITE)
    return d


def fire(n):
    d=Sheet(32,42)
    for j in range(5):
        t=n*tau/8+j
        x=16+5*(j%3-1)
        y=34-j
        h=round(11+(5 if j>2 else 0)+6*cos(t))
        f=round(4*sin(t*2))
        c=['9f1d23','e52c14','ff6719','ffab23','ffd133'][j]
        d.egg(x,y,7,6,c)
        d.poly(c,x-6,y,x-4,y-h//2,x+f,y-h,x+3,y-h//2,x+6,y)
    d.egg(16,36,6,4,'fff398')
    d.poly('fff398',12,36,17,26,21,36)
    d.egg(17,37,4,2,WHITE)
    for j in range(3):
        phase=(j*3+n)%8
        d.box(17+round(6*sin(j*5+n*.42)),24-3*phase,1,2,GOLD)
    return d


def build():
    board=Sheet(960,572)
    poses=0
    def group(name,count,x,y,across,fn):
        nonlocal poses
        marks=set()
        for j in range(count):
            src=fn(j)
            w,h=src.im.size
            left,top=x+w*(j%across),y+h*(j//across)
            assert left+w<=960 and top+h<=572,(name,j)
            assert board.im.crop((left,top,left+w,top+h)).getbbox() is None,(name,j)
            board.paste(src,left,top)
            marks.add(src.im.tobytes())
            poses+=1
        assert len(marks)>=count//2,(name,len(marks))
    group('flour',24,0,0,12,vane)
    group('small',24,0,160,24,lambda n:vane(n,17))
    group('basket',8,0,200,8,regatta)
    group('tiny',4,640,200,4,tiny)
    group('crane',12,0,288,12,crane)
    group('flock',12,0,344,12,flyer)
    group('crows',12,480,344,12,lambda n:flyer(n,True))
    group('silk',12,0,372,6,scarf)
    group('clapper',16,0,468,16,bell)
    group('crown',1,0,508,1,lambda _:diadem())
    group('fire',8,160,508,8,fire)
    return board,poses


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--proof')
    args=parser.parse_args()
    sheet,n=build()
    if args.check:
        with Image.open(l.OUT/'skyline.png') as old:
            assert sheet.im.size==old.size and sheet.im.tobytes()==old.tobytes()
    else: sheet.save('skyline')
    if args.proof:
        out=Image.new('RGB',sheet.im.size,'#6f8dac')
        out.paste(sheet.im,(0,0),sheet.im)
        out.save(args.proof)
    print(n,'Wind Court background cels checked')
