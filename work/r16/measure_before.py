#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16 — 세로 정렬 재기: 현재(고치기 전) 1줄 단원 X vs 2줄 평가 방법 X"""
import json, pathlib, threading, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8751
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")

GEO = """() => {
  const c = document.querySelector('#evDInfo');
  if (!c) return null;
  const rows = [];
  for (const rw of c.querySelectorAll('.di-row')) {
    const cells = [];
    for (const el of rw.children) {
      const r = el.getBoundingClientRect();
      const k = el.querySelector('.k'), v = el.querySelector('.v');
      cells.push({k: k.textContent, x: +r.left.toFixed(2), vx: +v.getBoundingClientRect().left.toFixed(2),
                  w: +r.width.toFixed(2), h: +r.height.toFixed(2), right: +r.right.toFixed(2),
                  lines: Math.round(r.height / parseFloat(getComputedStyle(v).lineHeight))});
    }
    rows.push({cls: rw.className, n: rw.dataset.n, cols: getComputedStyle(rw).gridTemplateColumns,
               r: +rw.getBoundingClientRect().right.toFixed(2), cells});
  }
  const cr = c.getBoundingClientRect();
  return {cont: {w: +cr.width.toFixed(2), l: +cr.left.toFixed(2), h: +cr.height.toFixed(2)},
          sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, rows};
}"""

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
    for w in (1368, 1180, 1024, 901):
        pg.set_viewport_size({"width": w, "height": 855}); pg.wait_for_timeout(700)
        pg.evaluate(PICK, "e102"); pg.wait_for_timeout(500)
        g = pg.evaluate(GEO)
        print("== %d" % w)
        print("  cont", g["cont"] if False else json.dumps(g["cont"]))
        for r in g["rows"]:
            print("  ", r["cls"], r["n"], r["cols"], "r=%.1f" % r["r"])
            for c in r["cells"]:
                print("     %-6s x=%8.2f vx=%8.2f w=%7.2f right=%8.2f h=%5.1f lines=%d" % (c["k"], c["x"], c["vx"], c["w"], c["right"], c["h"], c["lines"]))
        if len(g["rows"]) > 1:
            r1 = g["rows"][0]["cells"][1]["x"]; r2 = g["rows"][1]["cells"][1]["x"]
            print("   Δ 단원↔평가 방법 x = %.2f" % (r2 - r1))
    print("errs", errs[:3])
    b.close()
srv.shutdown()
