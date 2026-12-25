"""Web audio regression (real browser + Godot export; fails on V0.9.1).

Simulates an unavailable standalone music URL. Music must still start, be
toggleable, and restart after the same-origin existing game is reopened offline.
Instrument only the browser's audio output APIs; do not modify the game.
"""
from pathlib import Path
from collections import Counter
from functools import partial
import gzip, http.server, json, os, threading, time
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageStat

WEB=Path(os.environ["PW_WEB_DIR"]).resolve()
OUT=Path(os.environ.get("PW_AUDIO_QA_OUT","/tmp")).resolve()
OUT.mkdir(exist_ok=True,parents=True)
COUNTS=Counter()
GZIP=gzip.compress((WEB/"painted-v020.wasm").read_bytes(),compresslevel=6)
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def copyfile(self,source,output):
        try:
            while chunk:=source.read(131072):
                output.write(chunk)
                time.sleep(len(chunk)/2000000)
        except (BrokenPipeError,ConnectionResetError): pass
    def do_GET(self):
        name=Path(self.translate_path(self.path)).name
        COUNTS[name]+=1
        if name=="prologue.ogg":
            # Reproduce unavailable deferred soundtrack while all effects work.
            self.send_error(503,"Injected standalone soundtrack failure")
            return
        if name.endswith(".wasm") and "gzip" in self.headers.get("Accept-Encoding",""):
            self.send_response(200)
            self.send_header("Content-Type","application/wasm")
            self.send_header("Content-Encoding","gzip")
            self.send_header("Content-Length",str(len(GZIP)))
            self.end_headers()
            try:
                for offset in range(0,len(GZIP),131072):
                    part=GZIP[offset:offset+131072];self.wfile.write(part);time.sleep(len(part)/2000000)
            except (BrokenPipeError,ConnectionResetError): pass
            return
        super().do_GET()

INIT="""(() => {
    window.__pwAudioStarts=[]; window.__pwAudioStops=[];
    if (!window.AudioBufferSourceNode) return;
    const start=AudioBufferSourceNode.prototype.start,stop=AudioBufferSourceNode.prototype.stop;
    AudioBufferSourceNode.prototype.start=function(...args){
      const duration=this.buffer?.duration||0;
      const ret=start.apply(this,args);
      window.__pwAudioStarts.push({duration,loop:this.loop,state:this.context.state,t:performance.now()});
      return ret;
    };
    AudioBufferSourceNode.prototype.stop=function(...args){
      const ret=stop.apply(this,args);
      window.__pwAudioStops.push({duration:this.buffer?.duration||0,t:performance.now()});
      return ret;
    };
})();"""

def audio_count(page):
    return page.evaluate("window.__pwAudioStarts.filter(x=>x.duration>30 && x.loop && x.state==='running').length")

def wait_music(page,min_count,timeout=8000):
    page.wait_for_function("(n) => window.__pwAudioStarts.filter(x=>x.duration>30 && x.loop && x.state==='running').length>=n",arg=min_count,timeout=timeout)

def start(page,url):
    t=time.monotonic()
    page.goto(url,wait_until="domcontentloaded",timeout=45000)
    page.wait_for_function("!document.getElementById('status')",timeout=90000)
    return time.monotonic()-t

def difference(a,b):
    return sum(ImageStat.Stat(ImageChops.difference(Image.open(a).convert("RGB"),Image.open(b).convert("RGB"))).mean)

def verify(engine="chromium"):
    global COUNTS
    COUNTS=Counter()
    srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(WEB)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            if engine=="webkit":
                b=p.webkit.launch(headless=True)
            else:
                b=p.chromium.launch(executable_path=os.environ.get("QA_CHROMIUM",p.chromium.executable_path),headless=True,args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
            ua="Mozilla/5.0 (iPhone; CPU iPhone OS 15_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6 Mobile/15E148 Safari/604.1" if engine=="webkit" else None
            ctx=b.new_context(viewport={"width":1000,"height":560},device_scale_factor=1,has_touch=True,is_mobile=True,user_agent=ua)
            ctx.add_init_script(INIT)
            page=ctx.new_page();errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            url=f"http://127.0.0.1:{srv.server_port}/"
            cold=start(page,url)
            if os.environ.get("PW_BENCHMARK_ONLY"):
                page.wait_for_function("navigator.serviceWorker.controller !== null",timeout=12000)
                page.wait_for_timeout(1400)
                first=COUNTS["painted-v020.wasm"]
                warm=start(page,url)
                print(json.dumps({"browser":engine,"cold_s":round(cold,2),"warm_s":round(warm,2),"cold_wasm":first,"warm_wasm":COUNTS["painted-v020.wasm"]-first},ensure_ascii=False),flush=True)
                ctx.close();b.close();return
            if page.locator("#pw-install-guide").is_visible():
                page.locator("#pw-guide-skip").click()
            page.screenshot(path=str(OUT/f"{engine}-title.png"))
            page.touchscreen.tap(810,279)
            page.wait_for_timeout(5800)
            page.screenshot(path=str(OUT/f"{engine}-game.png"))
            assert difference(OUT/f"{engine}-title.png",OUT/f"{engine}-game.png")>8,"New game did not transition"
            page.touchscreen.tap(35,527)
            page.wait_for_timeout(500);page.touchscreen.tap(210,205);page.wait_for_timeout(500)
            print(engine,"cold",round(cold,2),"requests",dict(COUNTS),"audio nodes",page.evaluate("window.__pwAudioStarts"),flush=True)
            # Actual long looping source; short effects can still be heard when
            # music fails, so an effect or a successful fetch is not a pass.
            wait_music(page,1)
            assert audio_count(page)==1,"Multiple background loops started"
            assert COUNTS["prologue.ogg"]==0,"Standalone soundtrack still fetched"
            print("PASS actual looping background source while independent request is blocked",flush=True)
            # In-game toggle must stop a source that is already playing, not
            # just change a preference before any playback starts.
            page.touchscreen.tap(956,36);page.wait_for_timeout(450)
            page.touchscreen.tap(372,242);page.wait_for_timeout(450)
            assert page.evaluate("window.__pwAudioStops.filter(x=>x.duration>30).length")==1,"Playing soundtrack was not stopped"
            page.touchscreen.tap(372,242);wait_music(page,2)
            assert audio_count(page)==2,"Re-enable did not start exactly one replacement source"
            page.touchscreen.tap(735,365);page.wait_for_timeout(400)
            print("PASS in-game music off actually stops audio and on starts exactly one loop",flush=True)
            # Test title settings on existing save; avoids scene-overlay positions.
            page.evaluate("navigator.serviceWorker.ready")
            page.wait_for_timeout(1800)
            first_wasm=COUNTS["painted-v020.wasm"]
            warm=start(page,url)
            page.touchscreen.tap(810,389);page.wait_for_timeout(450)
            page.touchscreen.tap(372,231);page.wait_for_timeout(450) # OFF
            assert audio_count(page)==0,"Muted setting started music"
            page.touchscreen.tap(372,231);page.wait_for_timeout(500) # ON
            wait_music(page,1)
            print("PASS music settings off/on in existing game",flush=True)
            page.touchscreen.tap(505,380);page.wait_for_timeout(400)
            page.touchscreen.tap(810,335);page.wait_for_timeout(2000)
            assert audio_count(page)==1,"Continue doubled background music"
            print("PASS continue existing save",flush=True)
            assert COUNTS["painted-v020.wasm"]==first_wasm,(first_wasm,dict(COUNTS))
            page.wait_for_timeout(1000);ctx.set_offline(True)
            offline=start(page,url)
            page.touchscreen.tap(810,335)
            wait_music(page,1)
            print("PASS offline reopening existing save and background music",flush=True)
            print(json.dumps({"browser":engine,"cold_s":round(cold,2),"warm_s":round(warm,2),"offline_s":round(offline,2),"wasm_requests":COUNTS["painted-v020.wasm"],"music_url_requests":COUNTS["prologue.ogg"],"errors":errors},ensure_ascii=False),flush=True)
            assert not errors,errors
            ctx.close();b.close()
    finally:
        srv.shutdown()

if __name__=="__main__":
    verify(os.environ.get("QA_BROWSER","chromium"))
