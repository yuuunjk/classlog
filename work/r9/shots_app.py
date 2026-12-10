"""앱(비번 1004) → 평가 목록 ✓ 완료 배지 색 확인 (1368×855 태블릿 가로)"""
import json, os, threading, functools, http.server, socketserver, sys
socketserver.TCPServer.allow_reuse_address = True
ROOT = "/workspace/work/classlog-repo"
OUT = "/workspace/work/classlog-repo/work/r9"
PORT = 8813
sys.path.insert(0, OUT)
import seed
from playwright.sync_api import sync_playwright

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2)
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(seed.db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load")
    pg.wait_for_timeout(1200)
    for k in "1004":
        pg.click(f'#appLockKeypad [data-key="{k}"]')
        pg.wait_for_timeout(90)
    pg.wait_for_timeout(900)
    print("lock visible:", pg.evaluate("()=>{var l=document.getElementById('appLock');return l?getComputedStyle(l).display+'/'+l.getAttribute('aria-hidden'):'none'}"))
    pg.click('.tab[data-view="eval"]')
    pg.wait_for_timeout(800)
    # 평가 목록이 보이게 (도구줄·목록 화면)
    bd = pg.query_selector_all(".ev-st-bdg.done")
    print("done badges:", len(bd))
    if bd:
        el = bd[0]
        print("color:", pg.evaluate("e=>{const c=getComputedStyle(e);return [c.backgroundColor,c.color,c.borderColor].join(' | ')}", el))
    pg.screenshot(path=f"{OUT}/app_eval_badge_1368.png", full_page=False)
    b2 = pg.query_selector("#evCards")
    if b2:
        b2.screenshot(path=f"{OUT}/app_eval_list_1368.png")
    print("errors:", errs[:6])
    b.close()
srv.shutdown()
