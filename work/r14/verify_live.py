#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r14 — 라이브(yuuunjk.github.io/classlog)에서 ‘평가 영역’ 실제 확인
   · 캐시 r14 · 화면 배지 v3.5.0 · 검사용 DB(영역이 든 평가)로 정보 줄 순서/값
   · 평가 등록 모달의 ‘평가 영역’ 칸 · 1368×855 · 412×915 스크린샷"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE / "out" / "testdb.json"
DL = pathlib.Path("/workspace/downloads")
LIVE = "https://yuuunjk.github.io/classlog/"
ok, bad = [], []


def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))


db = DB.read_text(encoding="utf-8")
DL.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto(LIVE + "?cb=r14", wait_until="load")
    pg.wait_for_timeout(4000)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)

    ver = pg.evaluate("""() => { const el = [...document.querySelectorAll('.hd-chip.blue')].find(x => /^v\\d/.test(x.textContent.trim())); return el ? el.textContent.trim() : '(없음)'; }""")
    chk("라이브 화면 배지 v3.5.0", ver == "v3.5.0", ver)
    cname = pg.evaluate("""async () => { const ks = await caches.keys(); return ks.join(','); }""")
    chk("라이브 캐시 r14", "classlog-v3.5.0-r14" in cname, cname)

    pg.click('[data-view="eval"]')
    pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]')
    pg.wait_for_timeout(600)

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
        pg.wait_for_timeout(650)
        return found

    chk("라이브 e102(영역 든 수행) 선택", pick("e102"))
    rows = pg.evaluate("""() => [...document.querySelectorAll('#evDInfo .di')].map(d => ({
        k: d.querySelector('.k').textContent, v: d.querySelector('.v').textContent,
        sp2: d.classList.contains('sp2')}))""")
    chk("라이브 순서 실시일·단원·평가 영역·평가 방법·평가 내용",
        [r["k"] for r in rows] == ["실시일", "단원", "평가 영역", "평가 방법", "평가 내용"], [r["k"] for r in rows])
    chk("라이브 평가 영역 값", len(rows) > 2 and rows[2]["v"] == "자료와 가능성", rows[2]["v"] if len(rows) > 2 else rows)
    chk("라이브 내용은 두 열", rows and rows[-1]["sp2"], rows[-1] if rows else rows)
    ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    chk("라이브 1368 가로 넘침 0", ov["sw"] <= ov["cw"] + 1, ov)

    # 1368 — 평가 탭 + 평가 정보 줄
    pg.screenshot(path=str(DL / "classlog_v350r14_eval_area_1368.png"))
    chk("스크린샷 1368", True, DL / "classlog_v350r14_eval_area_1368.png")

    # 1368 — 새 평가 등록 모달의 평가 영역 칸
    pg.click("#evNew")
    pg.wait_for_timeout(600)
    chk("라이브 모달 평가 영역 칸", pg.is_visible("#evmArea"))
    pg.query_selector("#evModal .mcard").screenshot(path=str(DL / "classlog_v350r14_eval_modal_1368.png"))
    pg.click("#evmCancel")
    pg.wait_for_timeout(400)

    # 412 — 휴대폰: 평가 상세 정보 줄이 보이게 스크롤
    pg.set_viewport_size({"width": 412, "height": 915})
    pg.wait_for_timeout(800)
    pg.evaluate("() => { const el = document.querySelector('#evDetail'); if(el) el.scrollIntoView({block:'start'}); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => window.scrollBy(0, -72)")   # 위 고정 머리에 제목이 가리지 않게
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(DL / "classlog_v350r14_eval_area_412.png"))
    chk("스크린샷 412", True, DL / "classlog_v350r14_eval_area_412.png")
    ov = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    chk("라이브 412 가로 넘침 0", ov["sw"] <= ov["cw"] + 1, ov)
    b2 = pg.evaluate("""() => { const d = document.querySelector('#evDInfo'); const r = d.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), lines: d.querySelectorAll('.di').length}; }""")
    chk("라이브 412 평가 정보 줄", b2["lines"] == 5 and 0 < b2["h"] < 200, b2)

    pg.click("#evNew")
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(DL / "classlog_v350r14_eval_modal_412.png"))
    pg.click("#evmCancel")
    pg.wait_for_timeout(300)

    chk("라이브 콘솔 오류 0", not errs, errs[:4])
    b.close()

print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
