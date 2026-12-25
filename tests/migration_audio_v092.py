"""Same-origin upgrade from real prior export to current build; no save reset."""
from pathlib import Path
import os,threading,http.server
from playwright.sync_api import sync_playwright
from audio_startup_v092 import INIT,wait_music,audio_count,start,difference
BASELINE=Path(os.environ["PW_LEGACY_DIR"]).resolve()
CANDIDATE=Path(os.environ["PW_WEB_DIR"]).resolve()
OUT=Path(os.environ.get("PW_AUDIO_QA_OUT","/tmp")).resolve();OUT.mkdir(parents=True,exist_ok=True)
active=BASELINE
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(active),**kw)
    def log_message(self,*a):pass
    def do_GET(self):
        if Path(self.translate_path(self.path)).name=="prologue.ogg":
            self.send_error(503);return
        super().do_GET()
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get("QA_CHROMIUM",p.chromium.executable_path),headless=True,args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        ctx=b.new_context(viewport={"width":1000,"height":560},has_touch=True,is_mobile=True)
        ctx.add_init_script(INIT)
        page=ctx.new_page();base=f"http://127.0.0.1:{srv.server_port}/"
        start(page,base);page.screenshot(path=str(OUT/"old-title.png"))
        page.touchscreen.tap(810,279);page.wait_for_timeout(5800);page.screenshot(path=str(OUT/"old-game.png"))
        assert difference(OUT/"old-title.png",OUT/"old-game.png")>8,"Old game did not start"
        page.wait_for_timeout(1000)
        active=CANDIDATE
        start(page,base+"?v=092")
        assert "painted-v092.pck" in page.content(),"Still serving prior page"
        page.screenshot(path=str(OUT/"candidate-title.png"))
        # A pre-update persisted save makes Continue available. Music URL still
        # 503; the original track should start from the new local package.
        page.touchscreen.tap(810,335);wait_music(page,1);page.wait_for_timeout(2500)
        page.screenshot(path=str(OUT/"candidate-continue.png"))
        assert difference(OUT/"candidate-title.png",OUT/"candidate-continue.png")>8,"Existing save resume failed"
        print("PASS previous export's save restored after same-origin update; background music running",flush=True)
        print("Current caches",page.evaluate("async()=>{let k=await caches.keys();return Promise.all(k.map(async n=>[n,(await (await caches.open(n)).keys()).map(r=>r.url.split('/').pop())]))}"),flush=True)
        page.wait_for_timeout(1500);ctx.set_offline(True)
        start(page,base+"?v=092");page.touchscreen.tap(810,335);wait_music(page,1)
        print("PASS updated save and original music survive offline reopen",flush=True)
        b.close()
finally:srv.shutdown()
