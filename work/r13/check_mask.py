#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r13 — 🖨️ 개인 상담 출력의 ‘다른 학생 이름 가리기(성○○)’.
① 끄면 본문에 다른 학생 실명 그대로 ② 켜면 출력 대상(12번 오세훈)은 머리말·본문 모두 실명,
   본문의 다른 학생만 성○○ ③ 기존 전체 보고서용 maskNames(모두 가리기)는 그대로
④ 1368·800·412 화면에서 팝업 넘침 0 · 콘솔 오류 0 ⑤ 스크린샷 저장."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
DB = OUT / "testdb.json"
SHOT = pathlib.Path("/workspace/downloads/classlog_v350r13_consult_mask_others.png")
ok, bad = [], []

OTHER_REAL = ["김민준", "장서준", "안유진", "남지안", "박서연"]
OTHER_MASK = ["김○○", "장○○", "안○○", "남○○", "박○○"]


def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else "  FAIL") + " " + name + ((" — " + str(extra)) if extra else ""))


def unlock(pg):
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(60)
    pg.wait_for_timeout(400)


def open_preview(pg):
    pg.click('[data-view="counsel"]'); pg.wait_for_timeout(600)
    if pg.is_visible("#counselStuSelect"):
        pg.select_option("#counselStuSelect", "12")
    else:
        pg.click('#counselStudents [data-cno="12"] .cn-av')
    pg.wait_for_timeout(400)
    pg.click("#counselStuBanner [data-cnsp]")
    pg.wait_for_timeout(1400)


def frame_text(pg):
    return pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.body.innerText")


def frame_html(pg):
    return pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.documentElement.outerHTML")


def main():
    db = DB.read_text(encoding="utf-8")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--font-render-hinting=none"])
            ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                                timezone_id="Asia/Seoul", device_scale_factor=2)
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1800)
            unlock(pg)
            open_preview(pg)

            label = pg.inner_text("#cnStuPrintModal .cn-check.sm")
            chk("체크 이름표가 ‘다른 학생 이름 가리기(성○○)’", "다른 학생 이름 가리기" in label, label)
            chk("캐시 r13 (sw.js)", "classlog-v3.5.0-r13" in (REPO / "sw.js").read_text(encoding="utf-8"))

            # ── ① 끈 상태: 실명 그대로 ──
            t0 = frame_text(pg)
            chk("OFF — 머리말 12번 오세훈", "오세훈" in t0)
            for n in OTHER_REAL:
                chk("OFF — 본문에 %s 실명" % n, n in t0)
            (OUT / "consult_off.html").write_text(frame_html(pg), encoding="utf-8")

            # ── ② 켠 상태: 본인만 실명, 다른 학생은 성○○ ──
            pg.check("#cnSpMask")
            pg.wait_for_timeout(1400)
            t1 = frame_text(pg)
            h1 = frame_html(pg)
            (OUT / "consult_on.html").write_text(h1, encoding="utf-8")
            chk("ON — 머리말 12번 오세훈 실명", "오세훈" in t1)
            chk("ON — 머리말이 성○○로 바뀌지 않음", "오○○" not in t1, t1.split("\n")[1] if "\n" in t1 else t1[:60])
            for n in OTHER_REAL:
                chk("ON — 본문에서 %s 사라짐" % n, n not in t1)
            for n in OTHER_MASK:
                chk("ON — 본문에 %s" % n, n in t1)
            chk("ON — 본문에 나온 본인 이름도 실명 유지(2회 이상)", t1.count("오세훈") >= 3, t1.count("오세훈"))
            chk("ON — ‘오○○’ 같은 본인 가림 없음", "오○○" not in t1)
            for w in ("표시하도록", "주까지", "이어져", "가정에", "점검표", "모둠 발표"):
                chk("ON — 보통 낱말 ‘%s’ 그대로" % w, w in t1)
            sub = pg.inner_text("#cnSpSub")
            chk("ON — 팝업 머리에 실명 + 가림 표시", "오세훈" in sub and "다른 학생 이름 가림" in sub, sub)
            # 실제 문장 확인
            for line in t1.split("\n"):
                if "말리다" in line or "따로 불러" in line:
                    print("      · " + line.strip()[:110])

            # 스크린샷 — 미리보기 화면(모달 전체)
            pg.wait_for_timeout(300)
            pg.query_selector("#cnStuPrintModal .mcard").screenshot(path=str(SHOT))
            chk("스크린샷 저장", SHOT.exists(), SHOT)

            # ── ③ 다시 끄면 실명 복귀(기억값) ──
            pg.uncheck("#cnSpMask")
            pg.wait_for_timeout(1200)
            t2 = frame_text(pg)
            chk("OFF 복귀 — 김민준 다시 보임", "김민준" in t2)

            # ── ④ 전체 보고서용 가리기(모두 성○○)는 그대로 ──
            r = pg.evaluate("""() => {
              var names = Array.from(document.querySelectorAll('#counselStudents [data-cno]')).length;
              return CounselMask.maskNames('김민준과 장서준, 오세훈이 다퉜고 박서연(3반)도 있었음', ['김민준','장서준','오세훈','안유진']);
            }""")
            chk("전체 보고서 — 모두 가림(본인 포함)", "김○○" in r and "장○○" in r and "오○○" in r and "박○○" in r, r)
            r2 = pg.evaluate("""() => CounselMask.maskOthers('김민준과 장서준, 오세훈이 다퉜고 박서연(3반)도 있었음', '오세훈', ['김민준','장서준','오세훈','안유진'])""")
            chk("maskOthers — 본인만 남고 나머지 가림", r2 == "김○○과 장○○, 오세훈이 다퉜고 박○○(3반)도 있었음", r2)
            r3 = pg.evaluate("""() => CounselMask.maskOthers('김민과 김민준이 싸웠고 김민이 말렸다', '김민', ['김민','김민준'])""")
            chk("이름이 겹칠 때(김민 ⊂ 김민준) 긴 이름 먼저 가림", r3 == "김민과 김○○이 싸웠고 김민이 말렸다", r3)
            r4 = pg.evaluate("""() => CounselMask.maskOthers('3반 박서연과 통화. 표시하도록 안내하고 다음 주까지 누락이 이어져 확인.', '오세훈', ['김민준','오세훈'])""")
            chk("다른 반은 ‘3반 박서연’처럼 사람이 드러날 때만 가림", r4 == "3반 박○○과 통화. 표시하도록 안내하고 다음 주까지 누락이 이어져 확인.", r4)

            # ── 인쇄용 문서(숨은 프레임)도 같은 가림 ──
            pg.check("#cnSpMask")
            pg.wait_for_timeout(900)
            pg.evaluate("() => { window.print = function(){}; }")
            pg.click("#cnSpGo")
            pg.wait_for_timeout(1200)
            ptext = pg.evaluate("""() => [...document.querySelectorAll('iframe')]
                .filter(f => f.id !== 'cnSpFrame')
                .map(f => { try { return f.contentDocument.body.innerText; } catch(e){ return ''; } }).join('\\n')""")
            chk("인쇄 문서 — 대상 학생 실명", "오세훈" in ptext)
            chk("인쇄 문서 — 다른 학생 가림", ("김민준" not in ptext) and ("김○○" in ptext), ptext[:80])
            chk("인쇄 문서 — 보통 낱말 그대로", "표시하도록" in ptext)

            # ── 9탭 회귀 ──
            pg.click("#cnSpCancel")
            pg.wait_for_timeout(500)
            for v in ("today", "week", "att", "students", "record", "counsel", "eval", "admin", "check"):
                btn = pg.query_selector('[data-view="%s"]' % v)
                if not btn:
                    continue
                btn.click(); pg.wait_for_timeout(220)
            chk("9탭 둘러보기 콘솔 오류 0", not [e for e in errs if e], errs[:3])

            chk("1368 콘솔 오류 0", not [e for e in errs if e], errs[:3])
            chk("1368 가로 넘침 0", pg.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"))
            ctx.close()

            # ── ⑤ 화면 크기별 ──
            for w, h in ((800, 1280), (412, 915)):
                c = b.new_context(viewport={"width": w, "height": h}, locale="ko-KR", timezone_id="Asia/Seoul")
                q = c.new_page()
                e2 = []
                q.on("pageerror", lambda e: e2.append(str(e)))
                q.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
                q.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
                q.wait_for_timeout(1700)
                unlock(q)
                open_preview(q)
                q.check("#cnSpMask")
                q.wait_for_timeout(1200)
                tx = frame_text(q)
                box = q.evaluate("""() => { var m = document.querySelector('#cnStuPrintModal .mcard').getBoundingClientRect();
                    var c = document.querySelector('#cnStuPrintModal .cn-check.sm').getBoundingClientRect();
                    return {mw:m.width, mh:m.height, cw:c.width, ch:c.height, top:c.top, vw:innerWidth, vh:innerHeight}; }""")
                chk("%dx%d — 체크 이름표 보임" % (w, h), box["cw"] > 40 and box["ch"] > 10, box)
                chk("%dx%d — 팝업이 화면 안" % (w, h), box["mw"] <= w + 1 and box["top"] > 0 and box["mh"] <= box["vh"] + 1, box)
                chk("%dx%d — 가로 넘침 0" % (w, h), q.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"))
                chk("%dx%d — 가림 동작" % (w, h), "오세훈" in tx and "김민준" not in tx and "김○○" in tx)
                chk("%dx%d — 콘솔 오류 0" % (w, h), not e2, e2[:2])
                if w == 412:
                    q.query_selector("#cnStuPrintModal .mcard").screenshot(path=str(HERE / "out" / "shot_412_mask.png"))
                c.close()
            b.close()
    finally:
        srv.shutdown()

    print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
    if bad:
        print("FAIL:", bad)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
