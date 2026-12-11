#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r15 — 데스크톱 좁은 폭(1024·1180·1368)에서 정보 줄 모습"""
import json, pathlib, threading, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[2]
DB = REPO / "work/r14/out/testdb.json"; OUT = pathlib.Path(__file__).resolve().parent / "out"
PORT = 8752
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for w, h in ((1024, 768), (1180, 820), (1368, 855)):
        ctx = b.new_context(viewport={"width": w, "height": h}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=2)
        pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
        pg.goto("http://127.0.0.1:%d/index.html" % PORT, wait_until="load"); pg.wait_for_timeout(1500)
        for k in "1004":
            sel = '#appLockKeypad [data-key="%s"]' % k
            if pg.query_selector(sel) and pg.is_visible(sel):
                pg.click(sel); pg.wait_for_timeout(80)
        pg.wait_for_timeout(700); pg.click('[data-view="eval"]'); pg.wait_for_timeout(800)
        pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(500)
        pg.evaluate("""() => { for (let i=0;i<6;i++){ const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc==='e102'); if(h){h.click();return;} const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false'); if(!s.length) break; s[0].click(); } }""")
        pg.wait_for_timeout(700)
        pg.query_selector("#evDInfo").screenshot(path=str(OUT / ("dinfo_%d.png" % w)))
        ctx.close()
    b.close()
srv.shutdown()
print("done")
