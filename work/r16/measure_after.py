#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16 — 고친 뒤 재기: 1줄 단원 / 2줄 평가 방법 시작선 비교(1368·1180·1024·901·800·412)"""
import json, pathlib, threading, time, http.server, socketserver, functools, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8752
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")

GEO = """() => {
  const c = document.querySelector('#evDInfo');
  if (!c) return null;
  const cells = [...c.querySelectorAll('.di')].map(el => {
    const r = el.getBoundingClientRect();
    const k = el.querySelector('.k'), v = el.querySelector('.v');
    const lh = parseFloat(getComputedStyle(v).lineHeight);
    const row = el.closest('.di-row');
    return {row: row.className, n: row.dataset.n || null, k: k.textContent, v: v.textContent,
            x: +r.left.toFixed(2), vx: +v.getBoundingClientRect().left.toFixed(2),
            y: +r.top.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2),
            right: +r.right.toFixed(2), vr: +v.getBoundingClientRect().right.toFixed(2),
            lines: Math.round(r.height / lh), kx: +k.getBoundingClientRect().left.toFixed(2),
            kw: +k.getBoundingClientRect().width.toFixed(2), koff: +(k.getBoundingClientRect().right - r.left > r.width ? 1 : 0)};
  });
  const cr = c.getBoundingClientRect();
  return {cont: {w: +cr.width.toFixed(2), l: +cr.left.toFixed(2), h: +cr.height.toFixed(2), r: +cr.right.toFixed(2)},
    cols: getComputedStyle(c).gridTemplateColumns, gap: getComputedStyle(c).gap,
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, cells};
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

    for eid in ("e102", "e100", "e101", "e103"):
        for w, h in ((1368, 855), (1180, 820), (1024, 768), (901, 700)):
            pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(650)
            pg.evaluate(PICK, eid); pg.wait_for_timeout(450)
            g = pg.evaluate(GEO)
            cells = g["cells"]
            r1 = [c for c in cells if c["row"].startswith("di-row r1")]
            r2 = [c for c in cells if c["row"].startswith("di-row r2")]
            key1 = r1[1]; key2 = [c for c in r2 if c["k"] == "평가 방법"]
            delta = (key2[0]["x"] - key1["x"]) if key2 else None
            dv = (key2[0]["vx"] - key1["vx"]) if key2 else None
            print("%s %4dx%-4d cont=%6.1f cols=%s" % (eid, w, h, g["cont"]["w"], g["cols"]))
            for c in cells:
                print("     %-5s x=%8.2f kx=%8.2f vx=%8.2f w=%7.2f right=%8.2f h=%5.1f lines=%d" %
                      (c["k"], c["x"], c["kx"], c["vx"], c["w"], c["right"], c["h"], c["lines"]))
            if delta is not None:
                verdict = "OK" if abs(delta) < 0.5 and abs(dv) < 0.5 else "XX"
                print("     Δ 단원↔평가 방법 x=%+.2f vx=%+.2f  %s   overflow=%s" % (delta, dv, verdict, g["sw"] > g["cw"] + 1))
        print()
    print("errs", errs[:3])
    b.close()
srv.shutdown()
