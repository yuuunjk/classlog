#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r15 — 튜닝: 2줄 칸 너비와 평가 내용 줄 수 (1368), 긴 내용 시험"""
import json, pathlib, threading, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8742
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")

LONG = "작품을 읽고 인물의 마음을 파악한 뒤 자신의 경험과 관련 지어 글과 그림으로 표현하기"

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: print("ERR", e))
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

    def geo(tag):
        d = pg.evaluate("""() => {
          const c = document.querySelector('#evDInfo'); const cr = c.getBoundingClientRect();
          return { cont: {w: Math.round(cr.width), l: Math.round(cr.left), r: Math.round(cr.right), h: Math.round(cr.height)},
            rows: [...c.querySelectorAll('.di-row')].map(rw => {
              const rr = rw.getBoundingClientRect();
              return {cls: rw.className, n: rw.dataset.n || null, w: Math.round(rr.width),
                cols: getComputedStyle(rw).gridTemplateColumns,
                cells: [...rw.children].map(el => { const r = el.getBoundingClientRect();
                  const v = el.querySelector('.v'); const lh = parseFloat(getComputedStyle(v).lineHeight);
                  return {k: el.querySelector('.k').textContent, x: Math.round(r.left), w: Math.round(r.width), h: Math.round(r.height),
                          lines: Math.round(r.height / lh), right: Math.round(r.right), vh: Math.round(v.getBoundingClientRect().height)}; })};
            }) };
        }""")
        print("###", tag, json.dumps(d, ensure_ascii=False))
        return d

    geo("e102 기본(영역·방법·내용)")

    # 긴 내용으로 바꿔 보기
    pg.evaluate("""(txt) => { const d = JSON.parse(localStorage.getItem('classlog.v2'));
        const r = (d.evals||[]).find(x=>x.id==='e102'); r.content = txt;
        localStorage.setItem('classlog.v2', JSON.stringify(d)); }""", LONG)
    pg.reload(wait_until="load"); pg.wait_for_timeout(1600)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(800); pg.click('[data-view="eval"]'); pg.wait_for_timeout(800)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(500)
    pg.evaluate("""() => { for (let i=0;i<6;i++){ const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc==='e102'); if(h){h.click();return;} const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false'); if(!s.length) break; s[0].click(); } }""")
    pg.wait_for_timeout(700)
    geo("e102 긴 내용")
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "tune_long_1368.png"))
    b.close()
srv.shutdown()
