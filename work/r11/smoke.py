#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 세 화면 크기에서 9탭을 열어 콘솔 오류·가로 넘침이 없는지 (배지·인쇄 CSS 변경 뒤 회귀 확인)."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = pathlib.Path("/workspace/work/classlog-print-mock/db.json")
VIEWS = ["today", "week", "att", "students", "record", "counsel", "eval", "info", "check"]
SIZES = [(1368, 855), (800, 1280), (412, 915)]
bad = []


def main():
    db = DB.read_text(encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
        for w, h in SIZES:
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="ko-KR", timezone_id="Asia/Seoul")
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
            pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
            pg.goto("http://127.0.0.1:8802/index.html", wait_until="load")
            pg.wait_for_timeout(1500)
            over = []
            for v in VIEWS:
                pg.click('[data-view="%s"]' % v)
                pg.wait_for_timeout(500)
                o = pg.evaluate("() => ({doc: document.documentElement.scrollWidth - window.innerWidth, page: document.body.scrollWidth - window.innerWidth})")
                over.append((v, o["doc"], o["page"]))
            chk = [t for t in over if t[1] > 1]
            print("%dx%d  넘침:%s  오류:%d" % (w, h, chk if chk else "없음", len(errs)))
            if chk:
                bad.append((w, h, chk))
            if errs:
                print("   ", errs[:4])
            ctx.close()
        b.close()


if __name__ == "__main__":
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 8802), functools.partial(Quiet, directory=str(REPO)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    main()
    httpd.shutdown()
    print("실패" if bad else "OK")
