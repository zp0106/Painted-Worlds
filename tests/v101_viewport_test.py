"""Browser regression for iOS standalone landscape viewport recovery.
Chromium simulates the WebKit-reported 932x430 screen / 932x371 viewport.
This tests application behavior, not a physical iOS OS-reserved strip.
"""
from pathlib import Path
import os, http.server, threading
from functools import partial
from playwright.sync_api import sync_playwright

WEB=Path(os.environ['PW_WEB_DIR']).resolve()
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 27_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.3 Mobile/15E148 Safari/604.1'
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def copyfile(self,source,out):
        try: super().copyfile(source,out)
        except (BrokenPipeError,ConnectionResetError): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'

try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ['QA_CHROMIUM'],headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        def open_case(width,height,standalone=True,ios=True):
            c=b.new_context(viewport={'width':width,'height':height},screen={'width':932,'height':430},user_agent=UA if ios else None,is_mobile=ios,has_touch=ios)
            c.add_init_script(f"Object.defineProperty(navigator,'standalone',{{get:()=>{str(standalone).lower()}}});Object.defineProperty(screen,'width',{{get:()=>932}});Object.defineProperty(screen,'height',{{get:()=>430}});window.__resizeCount=0;window.addEventListener('resize',()=>window.__resizeCount++);localStorage.setItem('painted-worlds-install-guide-seen','1');")
            pg=c.new_page();pg.goto(url,wait_until='domcontentloaded');return c,pg
        def canvas_matches(pg):
            pg.wait_for_function("""()=>{let c=document.querySelector('#canvas');if(!c)return false;let r=c.getBoundingClientRect();return Math.abs(r.width-innerWidth)<=1&&Math.abs(r.height-innerHeight)<=1&&Math.abs(c.width-innerWidth*devicePixelRatio)<=2&&Math.abs(c.height-innerHeight*devicePixelRatio)<=2;}""",timeout=90000)
        c,pg=open_case(932,371)
        errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
        hint=pg.locator('#pw-viewport-recovery')
        assert hint.count()==1, 'Missing recovery UI: no detection or guidance for iOS landscape shortfall'
        hint.wait_for(state='visible',timeout=10000)
        assert '竖屏' in hint.inner_text()
        assert hint.evaluate("el=>getComputedStyle(el).pointerEvents")=='none'
        canvas_matches(pg)
        pg.wait_for_function("!document.getElementById('status')",timeout=90000)
        pg.evaluate("localStorage.setItem('viewport-test-save','preserved')")
        before=pg.evaluate('window.__resizeCount')
        pg.evaluate("window.dispatchEvent(new Event('pageshow'))")
        pg.wait_for_timeout(1500)
        assert pg.evaluate('window.__resizeCount')>before
        pg.set_viewport_size({'width':430,'height':932})
        hint.wait_for(state='hidden',timeout=4000)
        pg.set_viewport_size({'width':932,'height':430})
        canvas_matches(pg)
        pg.wait_for_timeout(1400)
        assert not hint.is_visible()
        assert pg.evaluate("localStorage.getItem('viewport-test-save')")=='preserved'
        assert not errors,errors
        # Return to a short landscape viewport without restarting: detect again.
        pg.set_viewport_size({'width':932,'height':371})
        hint.wait_for(state='visible',timeout=4000)
        pg.set_viewport_size({'width':932,'height':430})
        hint.wait_for(state='hidden',timeout=4000)
        canvas_matches(pg)
        print('PASS iOS standalone abnormal viewport: recovery guidance, actual canvas reflow, repeated shrink/resume, persistence')
        c.close()
        for label,w,h,standalone,ios in [('healthy',932,430,True,True),('Safari tab',932,371,False,True),('desktop',932,371,True,False),('portrait',430,932,True,True),('narrow inset',932,411,True,True)]:
            c,pg=open_case(w,h,standalone,ios)
            pg.wait_for_timeout(1400)
            assert not pg.locator('#pw-viewport-recovery').is_visible(),label
            print('PASS no false recovery hint:',label)
            c.close()
        b.close()
finally:
    srv.shutdown()
