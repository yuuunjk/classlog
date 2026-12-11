#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r14 — 밤 모드에서 평가 영역 줄 색 대비 (로컬)"""
import json, pathlib, threading, time, http.server, socketserver, functools, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = HERE / "out" / "testdb.json"
OUT = HERE / "out"
PORT = 8733
ok, bad = [], []
def chk(n, c, e=""):
    (ok if c else bad).append(n); print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto("http://127.0.0.1:%d/index.html" % PORT, wait_until="load"); pg.wait_for_timeout(1500)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel): pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(700)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(700)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(500)
    pg.evaluate("""() => { for (let i=0;i<6;i++){ const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc==='e102'); if(h){h.click();return;} const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false'); if(!s.length) break; s[0].click(); } }""")
    pg.wait_for_timeout(600)
    pg.click("#nightToggle"); pg.wait_for_timeout(1200)
    d = pg.evaluate("""() => {
      const el = document.querySelector('#evDInfo .di .k'); let bg = '#000';
      let n = el; while (n) { const c = getComputedStyle(n).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') { bg = c; break; } n = n.parentElement; }
      const fg = getComputedStyle(el).color, vv = getComputedStyle(document.querySelector('#evDInfo .di .v')).color;
      return {k: el.textContent, fg, v: vv, bg};
    }""")
    def lum(c):
        c = c.strip(); import re
        m = re.findall(r'[\d.]+', c); r, g, bl = [float(x) / 255 for x in m[:3]]
        f = lambda u: (u / 12.92) if u <= 0.03928 else ((u + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(bl)
    def ratio(a, b):
        la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi + 0.05) / (lo + 0.05)
    chk("밤 모드 평가 영역 라벨 대비 4.5:1+", ratio(d["fg"], d["bg"]) >= 4.5, (d, round(ratio(d["fg"], d["bg"]), 2)))
    chk("밤 모드 평가 영역 값 대비 4.5:1+", ratio(d["v"], d["bg"]) >= 4.5, (d["v"], d["bg"], round(ratio(d["v"], d["bg"]), 2)))
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "dinfo_night_1368.png"))
    chk("콘솔 오류 0", not errs, errs[:3])
    b.close()
srv.shutdown()
print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad: print("FAIL:", bad); sys.exit(1)
