"""Optional, isolated WebGL smoke test with Python Playwright. No browser profile reused."""
import argparse
import contextlib
from functools import partial
import http.server
from pathlib import Path
import threading
import time
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
args=argparse.ArgumentParser()
args.add_argument('--site',default='')
args.add_argument('--local',default='build/v3/web')
args.add_argument('--browser',choices=('chromium','chrome','firefox'),default='chrome')
args.add_argument('--name',default='preview')
args.add_argument('--campaign',type=int,default=0,choices=range(49))
args.add_argument('--soak',type=int,default=0)
args.add_argument('--touch',action='store_true')
args.add_argument('--executable',default=None)
args=args.parse_args()
out=root/'build'/'output'/'playwright'/args.name
out.mkdir(parents=True,exist_ok=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass


@contextlib.contextmanager
def origin():
    if args.site:
        yield args.site
        return
    host=partial(Handler,directory=str(root/args.local))
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),host) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/'
        finally:
            server.shutdown()


# A parallel analyser observes the actual Web Audio output. No microphone,
# changes to game gain, WebGL parameters or engine state.
SCOPE="""(() => {
  window.taps = [];
  const wire = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function(...args) {
    const dest = args[0];
    if (dest instanceof AudioDestinationNode) {
      const tap = this.context.createAnalyser();
      tap.fftSize = 2048;
      wire.call(this,tap);
      window.taps.push(tap);
    }
    return wire.apply(this,args);
  };
  window.level = () => window.taps.map(tap=>{
    const a=new Float32Array(2048);
    tap.getFloatTimeDomainData(a);
    return [tap.context.state,tap.context.sampleRate,Math.max(...a.map(Math.abs))];
  });
})();"""


def test(browser,site):
    errors=[]
    context=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=1,has_touch=args.touch,locale='zh-CN')
    context.add_init_script(SCOPE)
    page=context.new_page()
    def event(message):
        line=message.text
        print(message.type,line[:300],flush=True)
        if message.type=='error' or 'SCRIPT ERROR' in line: errors.append(line)
    page.on('console',event)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda res:errors.append(res.url) if res.status>=400 else None)
    def snap(label):
        page.screenshot(path=out/(label+'.png'))
    def ready():
        page.wait_for_selector('body[data-started] canvas',state='visible',timeout=90000)
        page.wait_for_timeout(700)
    def hit(x,y):
        rect=page.locator('canvas').bounding_box()
        at=(rect['x']+rect['width']*x/480,rect['y']+rect['height']*y/270)
        if args.touch: page.touchscreen.tap(*at)
        else: page.mouse.click(*at)
        page.wait_for_timeout(330)
    def dimensions():
        return page.evaluate("""() => {
          const c=document.querySelector('canvas'),r=c.getBoundingClientRect();
          return [c.width,c.height,r.width*devicePixelRatio,r.height*devicePixelRatio,document.body.dataset.started];
        }""")
    try:
        start=time.monotonic()
        page.goto(site,wait_until='domcontentloaded',timeout=90000)
        print('Page',page.title(),'browser',browser.version,'at',site,flush=True)
        ready()
        print('Boot',round(time.monotonic()-start,3),'canvas',dimensions(),flush=True)
        snap('title')
        if args.campaign:
            import webtour
            webtour.play(page,out,args.campaign)
            if errors: raise ValueError(errors[:4])
            return
        hit(240,211)
        hit(114,235)
        hit(172,235)
        page.wait_for_timeout(1050)
        snap('opening')
        samples=[page.evaluate('level()') for _ in range(4)]
        print('Web Audio',samples,flush=True)
        if not any(state=='running' and peak>0.001 for row in samples for state,_,peak in row): errors.append('No measurable audio')
        hit(454,235)
        snap('paused')
        hit(239,127)
        snap('options')
        hit(238,174)
        print('Fullscreen',page.evaluate('Boolean(document.fullscreenElement)'),dimensions(),flush=True)
        if page.evaluate('Boolean(document.fullscreenElement)'): hit(238,174)
        hit(240,216)
        page.wait_for_timeout(2300)
        sibling=context.new_page()
        sibling.goto(site,wait_until='domcontentloaded',timeout=90000)
        sibling.wait_for_timeout(500)
        print('Other tab',sibling.locator('#notice').text_content(),flush=True)
        if page.evaluate('!!navigator.locks') and '标签页' not in sibling.locator('#notice').text_content(): errors.append('No second-tab lock')
        sibling.close()
        page.reload(timeout=90000)
        ready()
        snap('reload')
        print('Resume',dimensions(),flush=True)
        hit(240,94)
        page.wait_for_timeout(600)
        snap('playing')
        print('Audio after reload',page.evaluate('level()'),flush=True)
        if not any(state=='running' and peak>0.001 for state,_,peak in page.evaluate('level()')): errors.append('Resume audio failed')
        for w,h in [(960,540),(800,550),(390,844),(1440,810)]:
            page.set_viewport_size({'width':w,'height':h})
            page.wait_for_timeout(300)
            dims=dimensions()
            print(w,h,dims,flush=True)
            actual=max(1,min(w//480,h//270))
            if dims[:4]!=[480,270,480*actual,270*actual]: errors.append('Non-integer display')
            snap('size-'+str(w))
        hit(240,94)
        if args.soak:
            deadline=time.monotonic()+args.soak
            while time.monotonic()<deadline:
                page.keyboard.press('1')
                page.wait_for_timeout(950)
                page.keyboard.press('2')
                page.wait_for_timeout(950)
            snap('soak')
    except Exception:
        print('Diagnostic',page.locator('#notice').text_content(),errors[:5],flush=True)
        snap('error')
        raise
    finally:
        context.close()
    print('Browser errors=',len(errors),errors[:3])
    if errors: raise SystemExit(1)


if __name__=='__main__':
    with origin() as url,sync_playwright() as pw:
        options={'executable_path':args.executable} if args.executable else {}
        if args.browser=='chrome': options['channel']='chrome'
        b=(pw.firefox if args.browser=='firefox' else pw.chromium).launch(**options)
        try:
            test(b,url)
        finally:
            b.close()
