"""Recovery UI regression: one failed package request, then a successful retry."""
import os,threading,http.server
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright

WEB=Path(os.environ["PW_WEB_DIR"]).resolve()
count=0
allow_download=False
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        global count
        if Path(self.translate_path(self.path)).suffix==".pck":
            count+=1
            if not allow_download:
                self.send_error(503,"Injected PCK download failure")
                return
        super().do_GET()

srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=WEB))
threading.Thread(target=srv.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get("QA_CHROMIUM",p.chromium.executable_path),headless=True,args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        ctx=b.new_context(viewport={"width":1000,"height":560})
        ctx.add_init_script("if (!sessionStorage.getItem('saved-test')) sessionStorage.setItem('saved-test','keep-save')")
        page=ctx.new_page()
        page.goto(f"http://127.0.0.1:{srv.server_port}/",wait_until="domcontentloaded")
        retry=page.locator("#pw-startup-retry")
        retry.wait_for(state="visible",timeout=30000)
        before=count
        assert before>=1,"No injected package failure was observed"
        allow_download=True
        retry.click()
        page.wait_for_function("!document.getElementById('status')",timeout=60000)
        assert page.evaluate("sessionStorage.getItem('saved-test')")=="keep-save"
        assert count==before+1,("Unexpected retry count",before,count)
        print("PASS failed package exposes retry; next load reaches title, session retained, exactly one successful post-recovery package request",flush=True)
        b.close()
finally:srv.shutdown()
