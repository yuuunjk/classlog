#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r13 — 라이브(yuuunjk.github.io/classlog)에서 ‘다른 학생 이름 가리기’ 실제 확인.
   · 캐시 r13 · 화면 배지 v3.5.0 · 검사용 DB로 12번 오세훈 개인 상담 출력 ON/OFF
   · 라이브 스크린샷 저장"""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE / "out" / "testdb.json"
LIVE = "https://yuuunjk.github.io/classlog/"
SHOT = HERE / "out" / "live_mask.png"
ok, bad = [], []


def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))


db = DB.read_text(encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto(LIVE + "?cb=r13", wait_until="load")
    pg.wait_for_timeout(3500)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(70)
    pg.wait_for_timeout(600)

    ver = pg.evaluate("""() => { const el = [...document.querySelectorAll('.hd-chip.blue')].find(x => /^v\d/.test(x.textContent.trim())); return el ? el.textContent.trim() : '(없음)'; }""")
    chk("라이브 화면 배지 v3.5.0", ver == "v3.5.0", ver)
    pg.click('[data-view="counsel"]'); pg.wait_for_timeout(800)
    if pg.is_visible("#counselStuSelect"):
        pg.select_option("#counselStuSelect", "12")
    else:
        pg.click('#counselStudents [data-cno="12"] .cn-av')
    pg.wait_for_timeout(500)
    pg.click("#counselStuBanner [data-cnsp]")
    pg.wait_for_timeout(1800)
    chk("라이브 이름표", "다른 학생 이름 가리기" in pg.inner_text("#cnStuPrintModal .cn-check.sm"))
    t0 = pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.body.innerText")
    chk("라이브 OFF — 실명 그대로", "오세훈" in t0 and "김민준" in t0 and "박서연" in t0, t0.split("\n")[0][:40])
    pg.check("#cnSpMask")
    pg.wait_for_timeout(1600)
    t = pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.body.innerText")
    chk("라이브 ON — 12번 오세훈 실명", "오세훈" in t)
    chk("라이브 ON — 다른 학생 실명 0", all(n not in t for n in ["김민준", "장서준", "안유진", "남지안", "박서연"]))
    chk("라이브 ON — 김○○·장○○·안○○·남○○·박○○", all(n in t for n in ["김○○", "장○○", "안○○", "남○○", "박○○"]))
    chk("라이브 ON — 보통 낱말 그대로", "표시하도록" in t and "주까지" in t)
    pg.uncheck("#cnSpMask")
    pg.wait_for_timeout(1300)
    tb = pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.body.innerText")
    chk("라이브 다시 OFF — 실명 복귀", "김민준" in tb and "김○○" not in tb)
    pg.check("#cnSpMask")
    pg.wait_for_timeout(1300)
    pg.query_selector("#cnStuPrintModal .mcard").screenshot(path=str(SHOT))
    chk("라이브 스크린샷", SHOT.exists(), SHOT)
    chk("라이브 콘솔 오류 0", not errs, errs[:3])
    # 캐시 확인 — 서비스워커가 등록하는 캐시 이름
    cname = pg.evaluate("""async () => { const ks = await caches.keys(); return ks.join(','); }""")
    chk("라이브 캐시 r13", "classlog-v3.5.0-r13" in cname, cname)
    b.close()

print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    raise SystemExit(1)
