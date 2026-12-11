#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r15 — 재기: 1368/800/412에서 #evDInfo와 부모 폭, 지금 배치"""
import json, pathlib, threading, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8741
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto("http://127.0.0.1:%d/index.html" % PORT, wait_until="load"); pg.wait_for_timeout(1600)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(500)
    pg.evaluate("""() => { for (let i=0;i<6;i++){ const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc==='e102'); if(h){h.click();return;} const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false'); if(!s.length) break; s[0].click(); } }""")
    pg.wait_for_timeout(700)

    def dump(tag):
        d = pg.evaluate("""() => {
          const box = el => { if(!el) return null; const r = el.getBoundingClientRect(); return {x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height)}; };
          const info = document.querySelector('#evDInfo');
          return { main: box(document.querySelector('.ev-main')), grid: box(document.querySelector('.ev-grid')),
                   info: box(info),
                   kids: [...info.children].map(c => ({k: c.querySelector('.k').textContent, ...box(c)})),
                   cs: (() => { const s = getComputedStyle(info); return {cols: s.gridTemplateColumns, gap: s.gap, disp: s.display, fs: s.fontSize}; })(),
                   theme: document.documentElement.getAttribute('data-theme') };
        }""")
        print(tag, json.dumps(d, ensure_ascii=False, indent=1))
        return d

    for w, h in ((1368, 855), (800, 1280), (412, 915)):
        pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(800)
        d = dump("%dx%d" % (w, h))
        (OUT / ("measure_%d.png" % w)).parent.mkdir(exist_ok=True)
        pg.screenshot(path=str(OUT / ("measure_%d.png" % w)))
        if pg.query_selector("#evDInfo"):
            pg.query_selector("#evDInfo").screenshot(path=str(OUT / ("measure_dinfo_%d.png" % w)))
    print("errs", errs[:3])
    b.close()
srv.shutdown()
