"""Play the exported canvas through keys, clicks and observed pixels only."""
import io
import time
from PIL import Image


def play(page,folder,stages):
    # The same physical taps are used on a local export or the deployed site.
    page.set_viewport_size({'width':960,'height':540})
    page.wait_for_timeout(500)
    page.mouse.move(20,15)
    page.evaluate("""() => {
      let start = 0;
      window.pulses = [];
      function frame(t) {
        if (start && window.pulses.length < 24000) window.pulses.push(t-start);
        start = t;
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    }""")

    def tap(x,y):
        page.mouse.click(2*x,2*y)
        page.wait_for_timeout(260)

    def sample():
        buff=page.screenshot()
        image=Image.open(io.BytesIO(buff)).convert('RGB')
        if image.size!=(960,540): raise ValueError('Wrong window')
        def near(x,y,col):
            origin=image.getpixel((x*2+1,y*2+1))
            return max(abs(a-b) for a,b in zip(origin,bytes.fromhex(col)))<=3
        return near,buff

    def wait():
        # A real frame must show both the paper and victory / defeat banner.
        plan=[0,1,0,3,1,5,0,1,4,3,0,1,2,1] if attempts==0 else [0,1]
        index=0
        start=time.monotonic()
        page.mouse.move(20,15)
        page.evaluate('pulses.length=0')
        while time.monotonic()-start<240:
            near,buff=sample()
            if near(110,116,'fff0c1') and near(371,128,'fff0c1'):
                win=near(196,34,'273a78') and near(155,40,'273a78')
                if win or near(196,34,'9a3046'):
                    if not win or step%8==7:
                        (folder/f'stage-{step+1}-{attempts}.png').write_bytes(buff)
                    return win,index,round(time.monotonic()-start,2)
            while plan[index%len(plan)]>=min(6,2+step): index+=1
            k=plan[index%len(plan)]
            if near(110+58*k,217,'ffedbd'):
                page.keyboard.press(str(k+1))
                index+=1
            page.wait_for_timeout(655)
        raise ValueError(f'Battle {step+1} timed out')

    medals=0
    ranks=[1]*6
    attempts=0
    step=0
    table=(folder/'campaign.csv').open('w',encoding='ascii',buffering=1)
    table.write('stage,attempt,win,wall_seconds,raf_frames,raf_fps,raf_p99,raf_max,audio\n')
    while step<stages:
        chapter,level=divmod(step,8)
        if step==0:
            tap(240,211)
        elif attempts:
            tap(312,197)
        else:
            if level==0:
                tap(148,196)
                tap(95+chapter*58,18)
                tap(445,17)
            else:
                tap(220,200)
            # Three initial wins fund the front and rear ranks first.
            if min(ranks)<5:
                if step>=5: tap(462,47)
                for k in (1,0,3,2,5,4):
                    if k>=step+2 or ranks[k]>=5: continue
                    cost=ranks[k]+1
                    if medals<cost: continue
                    tap(286+k%3*63,78+(k//3)*49)
                    tap(349,188)
                    medals-=cost
                    ranks[k]+=1
            page.keyboard.press('Enter')
            page.wait_for_timeout(380)
        if step%8==0 or step%8==7:
            page.screenshot(path=folder/f'entry-{step+1}.png')
        win,_,seconds=wait()
        intervals=sorted(page.evaluate('pulses.slice(1)'))
        signal=max([0]+[a[2] for a in page.evaluate('level()')])
        fps=round(1000*len(intervals)/sum(intervals),2)
        p99=round(intervals[int(len(intervals)*.99)],2)
        table.write(f'{step+1},{attempts},{int(win)},{seconds},{len(intervals)},{fps},{p99},{max(intervals):.1f},{signal:.5f}\n')
        print('Web stage',step+1,'won',win,'elapsed',seconds,'RAF',fps,'p99',p99,'ranks',ranks,flush=True)
        if win:
            medals+=4+level//2+(chapter if chapter<3 else chapter-2)
            attempts=0
            step+=1
        else:
            attempts+=1
            if attempts>4: raise ValueError('Could not progress')
    table.close()
    print('Web campaign stages cleared',step,flush=True)
