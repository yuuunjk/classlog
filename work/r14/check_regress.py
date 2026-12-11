#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r14 — 9탭 둘러보기 회귀 + 새 평가 등록 모달 모습 (로컬)"""
import json, pathlib, threading, time, http.server, socketserver, functools, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = HERE / "out" / "testdb.json"
OUT = HERE / "out"
PORT = 8732
ok, bad = [], []


def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))


Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer):
    allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.4)
db = DB.read_text(encoding="utf-8")
URL = "http://127.0.0.1:%d/index.html" % PORT

VIEWS = ["today", "week", "att", "students", "record", "counsel", "eval", "teacher", "check"]

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1500)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(700)

    for w, h, tag in ((1368, 855, "1368×855"), (800, 1280, "800×1280"), (412, 915, "412×915")):
        pg.set_viewport_size({"width": w, "height": h})
        pg.wait_for_timeout(400)
        for v in VIEWS:
            pg.evaluate("(v) => { const b = document.querySelector('[data-view=\"' + v + '\"]'); if(b) b.click(); }", v)
            pg.wait_for_timeout(320)
            ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
            chk("%s %s 넘침 0" % (tag, v), ov["sw"] <= ov["cw"] + 1, ov)
        pg.click('[data-view="eval"]')
        pg.wait_for_timeout(500)

    # 평가 탭 1368 — 페이지 높이 = 화면 높이(r8 고정) 유지
    pg.set_viewport_size({"width": 1368, "height": 855})
    pg.wait_for_timeout(600)
    hgt = pg.evaluate("() => ({sh: document.documentElement.scrollHeight, ih: window.innerHeight})")
    chk("1368 평가 탭 화면 높이 고정", hgt["sh"] <= hgt["ih"] + 2, hgt)

    # 상세 정보 줄 → 모달 스크린샷
    def set_sem(s):
        pg.click('#evSemSeg [data-sem="%s"]' % s); pg.wait_for_timeout(400)

    def pick(eid):
        found = pg.evaluate("""(id) => {
            for (let i = 0; i < 6; i++) {
              const hit = [...document.querySelectorAll('#evCards [data-evc]')].find(x => x.dataset.evc === id);
              if (hit) { hit.click(); return true; }
              const shut = [...document.querySelectorAll('#evCards [data-evg]')].filter(h => h.getAttribute('aria-expanded') === 'false');
              if (!shut.length) break;
              shut[0].click();
            }
            const hit = [...document.querySelectorAll('#evCards [data-evc]')].find(x => x.dataset.evc === id);
            if (hit) { hit.click(); return true; }
            return false; }""", eid)
        pg.wait_for_timeout(550)
        return found

    set_sem("1")
    chk("e102 선택", pick("e102"))
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "dinfo_1368.png"))
    pg.click("#evNew"); pg.wait_for_timeout(500)
    pg.query_selector("#evModal .mcard").screenshot(path=str(OUT / "modal_1368.png"))

    # 밤 모드 색 대비
    pg.click("#evmCancel"); pg.wait_for_timeout(400)
    pg.evaluate("() => { const b=[...document.querySelectorAll('[data-theme], #nightBtn, #modeBtn')]; }")
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "dinfo_1368_check.png"))

    chk("콘솔 오류 0", not errs, errs[:4])
    b.close()

srv.shutdown()
print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
