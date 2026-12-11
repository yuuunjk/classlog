#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r14 — 평가 상세 정보 줄의 ‘평가 영역’ 로컬 확인 (index.html 직접 서빙)
   · evDInfo 순서: 실시일 · 단원 · 평가 영역 · 평가 방법 · 평가 내용
   · 영역 없음/방법 없음에서 칸 차지(sp2) 확인 · 새 평가 등록 모달의 평가 영역 칸
   · 영구 보관본(.html) 평가 카드에 영역 · 1368×855 · 412×915 넘침/오류"""
import json, pathlib, subprocess, sys, threading, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = HERE / "out" / "testdb.json"
SHOT = HERE / "out"
PORT = 8731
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

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2, accept_downloads=True)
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
    pg.wait_for_timeout(800)

    pg.click('[data-view="eval"]')
    pg.wait_for_timeout(900)

    def set_sem(s):
        pg.click('#evSemSeg [data-sem="%s"]' % s)
        pg.wait_for_timeout(450)

    def pick(eid):
        found = pg.evaluate("""(id) => {
            /* 과목 접이식(아코디언)을 먼저 펼치고 카드를 찾음 */
            for (let i = 0; i < 6; i++) {
              const hit = [...document.querySelectorAll('#evCards [data-evc]')].find(x => x.dataset.evc === id);
              if (hit) { hit.click(); return true; }
              const shut = [...document.querySelectorAll('#evCards [data-evg]')]
                .filter(h => h.getAttribute('aria-expanded') === 'false');
              if (!shut.length) break;
              shut[0].click();
            }
            const hit = [...document.querySelectorAll('#evCards [data-evc]')].find(x => x.dataset.evc === id);
            if (hit) { hit.click(); return true; }
            return false;
        }""", eid)
        pg.wait_for_timeout(600)
        return found

    def dinfo():
        return pg.evaluate("""() => [...document.querySelectorAll('#evDInfo .di')].map(d => ({
            k: d.querySelector('.k').textContent, v: d.querySelector('.v').textContent,
            sp2: d.classList.contains('sp2')}))""")

    # e102 — 수행 · 영역·방법·내용 모두 (1학기)
    set_sem("1")
    chk("e102 카드 있음", pick("e102"))
    rows = dinfo()
    chk("e102 순서 실시일·단원·평가 영역·평가 방법·평가 내용",
        [r["k"] for r in rows] == ["실시일", "단원", "평가 영역", "평가 방법", "평가 내용"], [r["k"] for r in rows])
    chk("e102 평가 영역 값", len(rows) > 2 and rows[2]["v"] == "자료와 가능성", rows[2]["v"] if len(rows) > 2 else rows)
    chk("e102 영역 뒤 내용은 두 열(sp2)", rows[-1]["k"] == "평가 내용" and rows[-1]["sp2"], rows)

    # e100 — 단원 · 영역만(방법·내용 없음)
    set_sem("1")
    chk("e100 카드 있음", pick("e100"))
    rows = dinfo()
    chk("e100 단원평가도 영역 표시", [r["k"] for r in rows] == ["실시일", "단원", "평가 영역", "평가 내용"], [r["k"] for r in rows])
    chk("e100 영역 뒤 내용은 두 열(sp2)", rows and rows[-1]["k"] == "평가 내용" and rows[-1]["sp2"], rows)

    # e101 — 영역 없음 → 예전 그대로
    set_sem("1")
    chk("e101 카드 있음", pick("e101"))
    rows = dinfo()
    chk("e101 영역 없으면 칸 없음", "평가 영역" not in [r["k"] for r in rows], [r["k"] for r in rows])
    chk("e101 예전 순서 유지", [r["k"] for r in rows] == ["실시일", "단원", "평가 방법", "평가 내용"], [r["k"] for r in rows])

    # e120 — 영역·방법, 내용 없음
    set_sem("2")
    chk("e120 카드 있음", pick("e120"))
    rows = dinfo()
    chk("e120 영역+방법(내용 없음)", [r["k"] for r in rows] == ["실시일", "단원", "평가 영역", "평가 방법"], [r["k"] for r in rows])

    # e121 — 영역·방법 없음, 내용만 → sp2
    set_sem("2")
    chk("e121 카드 있음", pick("e121"))
    rows = dinfo()
    chk("e121 내용만 → 두 열(sp2)", len(rows) == 3 and rows[-1]["k"] == "평가 내용" and rows[-1]["sp2"], rows)

    # 새 평가 등록 모달 — 평가 영역 칸
    pg.click("#evNew")
    pg.wait_for_timeout(400)
    chk("모달에 평가 영역 칸 있음", pg.is_visible("#evmArea"))
    chk("모달 라벨에 평가 영역", "평가 영역" in pg.inner_text("#evModal .mbody"))
    pg.fill("#evmName", "6단원 비와 비율")
    pg.fill("#evmArea", "변화와 관계")
    pg.click("#evmType [data-et='perf']")
    pg.wait_for_timeout(200)
    pg.fill("#evmContent", "비율로 비교하기")
    pg.fill("#evmMethod", "관찰")
    pg.click("#evmSave")
    pg.wait_for_timeout(700)
    new_id = pg.evaluate("""() => { const b = [...document.querySelectorAll('#evCards [data-evc]')]
        .find(x => x.textContent.includes('6단원 비와 비율')); return b ? b.dataset.evc : null; }""")
    chk("등록된 평가 카드", bool(new_id), new_id)
    if new_id:
        pick(new_id)
        rows = dinfo()
        chk("새 평가 상세에 평가 영역", any(r["k"] == "평가 영역" and r["v"] == "변화와 관계" for r in rows), rows)
        saved = pg.evaluate("""(id) => { const d = JSON.parse(localStorage.getItem('classlog.v2')); return (d.evals||[]).find(r=>r.id===id); }""", new_id)
        chk("저장된 area", saved and saved.get("area") == "변화와 관계", saved and saved.get("area"))

    # 레이아웃 — 1368 안에서 넘침/높이
    set_sem("1")
    pick("e102")
    pg.wait_for_timeout(400)
    for w, h, tag in ((1368, 855, "1368×855"), (412, 915, "412×915"), (800, 1280, "800×1280")):
        pg.set_viewport_size({"width": w, "height": h})
        pg.wait_for_timeout(700)
        ov = pg.evaluate("""() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                                    box: (() => { const d = document.querySelector('#evDInfo'); const r = d.getBoundingClientRect();
                                                  return {l: r.left, r: r.right, h: r.height, lines: r.height}; })() })""")
        chk("%s 가로 넘침 0" % tag, ov["sw"] <= ov["cw"] + 1, ov)
        chk("%s 평가 정보 줄 높이 정상" % tag, 0 < ov["box"]["h"] < 200, ov["box"])
        if w == 1368:
            pg.screenshot(path=str(SHOT / "local_1368.png"))
        if w == 412:
            pg.screenshot(path=str(SHOT / "local_412.png"))

    # 영구 보관본(.html) — 내려받아 평가 카드에 영역이 들어가는지
    pg.set_viewport_size({"width": 1368, "height": 855})
    pg.wait_for_timeout(500)
    try:
        with pg.expect_download(timeout=25000) as dl:
            pg.evaluate("""() => { const b = document.querySelector('#stArchiveHtml'); if(b) b.click(); }""")
        path = dl.value.path()
        html = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
        chk("보관본에 평가 영역", "<b>영역</b> 자료와 가능성" in html, html.count("<b>영역</b>"))
        chk("보관본 영역 6건 이상", html.count("<b>영역</b>") >= 6, html.count("<b>영역</b>"))
    except Exception as e:
        chk("보관본 내려받기", False, repr(e)[:200])

    chk("콘솔 오류 0", not errs, errs[:4])
    b.close()

srv.shutdown()
print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
