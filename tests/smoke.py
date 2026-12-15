"""Soundboard tests with the real show file and sounds. Run: python3 tests/smoke.py"""
import functools, http.server, os, subprocess, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: bad.append(m)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):   # the real page plus a test-only hook into its private variables
        if self.path.split("?")[0] not in ("/", "/index.html"): return super().do_GET()
        t = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read().replace("requestAnimationFrame(tick);\n})();", "requestAnimationFrame(tick);\nwindow.ev=function(s){return eval(s);};\n})();").encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(t))); self.end_headers(); self.wfile.write(t)
srv = http.server.ThreadingHTTPServer(("localhost", 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f"http://localhost:{srv.server_address[1]}/"
before = open(os.path.join(ROOT, "index.html"), "rb").read(); subprocess.run([sys.executable, "build.py"], cwd=ROOT, stdout=subprocess.DEVNULL); check(open(os.path.join(ROOT, "index.html"), "rb").read() == before, "index.html matches app.html (build.py was run)")
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chromium", args=["--autoplay-policy=no-user-gesture-required"]); c = b.new_context(viewport={"width": 1180, "height": 820}); p = c.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e)))
    E = lambda js: p.evaluate("(s)=>window.ev(s)", js)
    def boot():
        p.goto(U); p.wait_for_function("()=>/ready|missing/.test(document.getElementById('loadmsg').textContent)", timeout=30000); p.click("#startBtn")
    boot(); check("ready" in E("$('loadmsg').textContent"), "every sound in the show file loads: " + E("$('loadmsg').textContent"))
    show = E("({n:SHOWCFG.cues.length, ids:allItems.map(function(c){return c.id}), bad:SHOWCFG.cues.filter(function(c){return c.action&&!byId[c.target]}).map(function(c){return c.id}), keys:SHOWCFG.extras.map(function(c){return (c.key||'').toLowerCase()}).filter(Boolean)})")
    check(len(set(show["ids"])) == len(show["ids"]), "cue names are unique"); check(not show["bad"], "every fade/stop cue points at a real cue " + str(show["bad"])); check(len(set(show["keys"])) == len(show["keys"]) and "f" not in show["keys"], "keyboard keys don't clash")
    p.click("#goBtn"); p.evaluate("()=>document.getElementById('goBtn').click()"); check(E("standby") == 1, "a double-tapped GO fires one cue")
    while E("standby") < show["n"]: p.wait_for_timeout(370); p.click("#goBtn")
    check(p.is_disabled("#goBtn"), f"GO runs the whole show, all {show['n']} cues"); p.click("#stopAllBtn"); p.wait_for_timeout(500); check(E("voices.length") == 0, "Stop all silences everything")
    loop = E("(SHOWCFG.extras.filter(function(c){return eff(c).loop})[0]||{}).id")
    if loop: p.click(f'.pad[data-id="{loop}"]'); p.wait_for_timeout(200); n = E("voices.length"); p.click(f'.pad[data-id="{loop}"]'); check(n == 1 and E("voices.every(function(v){return v.fading})"), "tapping a loop again fades it out"); p.click("#stopAllBtn"); p.wait_for_timeout(400)
    p.click("#topBtn"); p.keyboard.press("Space"); check(E("standby") == 1, "space bar = GO"); p.keyboard.press("Escape"); p.wait_for_timeout(400); check(E("voices.length") == 0, "Esc = stop all")
    p.click("#editBtn"); check(p.is_visible("#locker") or not E("passHash"), "Edit asks for the passcode"); p.keyboard.press("Escape")
    p.wait_for_function("()=>document.getElementById('offlineChip').textContent==='Saved for offline'", timeout=30000); c.set_offline(True); srv_off = U
    p.reload(); p.wait_for_function("()=>/ready|missing/.test(document.getElementById('loadmsg').textContent)", timeout=30000); check("ready" in p.inner_text("#loadmsg"), "the board and every sound work with no Wi-Fi"); c.set_offline(False)
    for w, h in ((1180, 820), (820, 1180)): p.set_viewport_size({"width": w, "height": h}); check(p.evaluate("()=>document.documentElement.scrollWidth-innerWidth") <= 1, f"fits an iPad at {w}x{h}")
    check(not errs, "no page errors " + str(errs[:3])); b.close()
print("\n%d failure(s)" % len(bad)); sys.exit(1 if bad else 0)
