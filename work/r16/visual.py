#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16 — 낮 화면 눈으로 보기: 1368 전체 + 정보 줄 확대"""
import json, pathlib, threading, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8754
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")
PICK = """(id) => { for (let i=0;i<6;i++){
    const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
    if(h){h.click();return true;}
    const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false');
    if(!s.length) break; s[0].click(); }
  const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
  if(h){h.click();return true;} return false; }"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto("http://127.0.0.1:%d/index.html" % PORT, wait_until="load"); pg.wait_for_timeout(1500)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(600)
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(700)
    pg.screenshot(path=str(OUT / "day_1368_full.png"))
    # 정보 줄 + 분석 카드까지 확대
    pg.evaluate("() => { const el = document.querySelector('#evDInfo'); const r = el.getBoundingClientRect(); window.scrollTo(0, window.scrollY + r.top - 120); }")
    pg.wait_for_timeout(300)
    box = pg.evaluate("""() => { const el = document.querySelector('.ev-main') || document.querySelector('#evDInfo').closest('.ev-detail, .ev-main') || document.querySelector('#evDInfo');
      const r = el.getBoundingClientRect(); return {x: Math.max(0, r.left), y: Math.max(0, r.top), w: Math.min(1368, r.width), h: Math.min(520, r.height)}; }""")
    clip = {"x": box["x"], "y": box["y"], "width": box["w"], "height": box["h"]}
    pg.screenshot(path=str(OUT / "day_1368_detail.png"), clip=clip)
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "day_1368_dinfo.png"))
    print("done")
    b.close()
srv.shutdown()
