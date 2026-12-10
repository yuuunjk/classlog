#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 로컬 검사 — ① 개인별 상담 출력 미리보기 ② 평가별 미실시·재시험 명단 ③ 자리배치 번호 전환."""
import functools, http.server, json, pathlib, socketserver, threading, re
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
DB = OUT / "testdb.json"
PORT = 8803
ok, bad = [], []


def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else "  FAIL") + " " + name + ((" — " + str(extra)) if extra else ""))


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
            ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2,
                                locale="ko-KR", timezone_id="Asia/Seoul")
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
            pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);localStorage.removeItem('classlog.counsel.stuprint.v1');}catch(e){}" % json.dumps(db))
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1800)

            # 앱 잠금이 떠 있으면 1004
            for k in "1004":
                sel = '#appLockKeypad [data-key="%s"]' % k
                if pg.query_selector(sel) and pg.is_visible(sel):
                    pg.click(sel); pg.wait_for_timeout(80)
            pg.wait_for_timeout(600)

            print("— ② 평가별 미실시·재시험 명단 —")
            pg.click('[data-view="eval"]')
            pg.wait_for_timeout(700)
            tool = pg.evaluate("() => [document.querySelector('#evMissToolCnt').textContent, document.querySelector('#evRetToolCnt').textContent]")
            print("   도구 줄:", tool)
            pg.click("#evMissBtn")
            pg.wait_for_timeout(500)
            sub = pg.text_content("#evMissSub")
            ncards = pg.eval_on_selector_all("#evMissList .ev-pcard", "els=>els.length")
            segs = pg.evaluate("() => ['evAllSegN','evMissSegN','evRetSegN'].map(i=>document.querySelector('#'+i).textContent)")
            missN = pg.eval_on_selector_all("#evMissList .ev-prow.miss", "els=>els.length")
            retN = pg.eval_on_selector_all("#evMissList .ev-prow.ret", "els=>els.length")
            chips = pg.eval_on_selector_all("#evMissList .ev-pstu", "els=>els.slice(0,3).map(e=>e.textContent.trim())")
            print("   sub:", sub)
            print("   seg:", segs, "카드", ncards, "미실시줄", missN, "재시험줄", retN, "칩", chips)
            chk("팝업 제목", pg.text_content("#evmissTitle").strip() == "평가별 미실시 · 재시험 명단")
            chk("평가별 카드가 그려짐", ncards > 0, ncards)
            chk("세그 3개(전체·미실시·재시험)", len(segs) == 3 and all(x.isdigit() for x in segs), segs)
            chk("미실시 카드에 학생 칩", missN > 0 and len(chips) > 0, chips)
            chk("카드마다 채점 현황", "채점" in pg.text_content("#evMissList"))
            pg.screenshot(path=str(OUT / "shot_eval_pending_1368.png"))
            # 분류 필터
            pg.click('#evMissSeg [data-emv="retest"]')
            pg.wait_for_timeout(300)
            only_ret = pg.eval_on_selector_all("#evMissList .ev-prow.miss", "els=>els.length")
            chk("‘재시험’으로 걸러면 미실시 줄이 안 보임", only_ret == 0, only_ret)
            pg.click('#evMissSeg [data-emv="all"]')
            pg.wait_for_timeout(250)
            # 학생 칩 → 채점표로
            first = pg.query_selector("#evMissList .ev-pstu")
            who = first.text_content().strip()
            first.click()
            pg.wait_for_timeout(600)
            closed = pg.evaluate("() => !document.querySelector('#evMissModal').classList.contains('open')")
            filt = pg.evaluate("() => (document.querySelector('#evFilters .fchip.on')||{}).textContent")
            rown = pg.eval_on_selector_all("#evRost .ev-row", "els=>els.length")
            chk("학생 칩을 누르면 팝업이 닫히고 채점표로", closed and filt and "미실시" in filt, (who, filt, rown))

            print("— ① 개인별 상담 기록 출력 —")
            pg.click('[data-view="counsel"]')
            pg.wait_for_timeout(600)
            pg.click('#counselStudents [data-cno="12"] .cn-av')
            pg.wait_for_timeout(500)
            has_btn = pg.eval_on_selector_all("#counselStuBanner [data-cnsp]", "els=>els.length")
            chk("학생을 고르면 ‘개인 상담 출력’ 단추", has_btn == 1, has_btn)
            pg.click("#counselStuBanner [data-cnsp]")
            pg.wait_for_timeout(1400)
            info = pg.evaluate("""() => {
              const f = document.querySelector('#cnSpFrame');
              const d = f.contentDocument;
              const recs = d.querySelectorAll('.rec');
              return {open: document.querySelector('#cnStuPrintModal').classList.contains('open'),
                      title: d.querySelector('h1') ? d.querySelector('h1').textContent : null,
                      who: d.querySelector('.head-r .nm') ? d.querySelector('.head-r .nm').textContent : null,
                      meta: [...d.querySelectorAll('.meta .v')].slice(0,2).map(e=>e.textContent),
                      recs: recs.length,
                      first: recs[0] ? recs[0].innerText.replace(/\\n/g,' | ').slice(0,120) : null,
                      cnt: document.querySelector('#cnSpCnt').textContent,
                      empty: d.querySelectorAll('.empty').length};
            }""")
            print("   ", info)
            chk("미리보기 팝업이 열림", info["open"])
            chk("문서 제목 ‘개인 상담 기록’", info["title"] == "개인 상담 기록")
            chk("학생 12번 오세훈 실명으로", "오세훈" in (info["who"] or "") and "12번" in (info["who"] or ""), info["who"])
            chk("상담 4건이 들어감", info["recs"] == 4, info["recs"])
            chk("네 칸 내용이 보임", info["first"] and "경위" in info["first"], info["first"])
            chk("사진·빈 안내 없음", info["empty"] == 0)
            # 미리보기 크기(스케일)
            box = pg.evaluate("""() => {const f=document.querySelector('#cnSpFrame'); const r=f.getBoundingClientRect();
              const w=document.querySelector('#cnSpWrap'); return {w:Math.round(r.width), h:Math.round(r.height), wrap:Math.round(w.clientWidth)};}""")
            chk("미리보기가 팝업 폭에 맞게 줄어듦", box["w"] <= box["wrap"] + 2, box)
            pg.screenshot(path=str(OUT / "shot_consult_print_1368.png"))
            # 이름 가리기
            pg.check("#cnSpMask")
            pg.wait_for_timeout(900)
            who2 = pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.querySelector('.head-r .nm').textContent")
            chk("이름 가리기 → 성○○", "오○○" in who2, who2)
            pg.uncheck("#cnSpMask")
            pg.wait_for_timeout(600)
            # 기간 — 이번 달
            pg.click('#cnSpRange [data-spr="month"]')
            pg.wait_for_timeout(900)
            info2 = pg.evaluate("""() => ({n: document.querySelector('#cnSpFrame').contentDocument.querySelectorAll('.rec').length,
                                          empty: document.querySelector('#cnSpFrame').contentDocument.querySelectorAll('.empty').length,
                                          cnt: document.querySelector('#cnSpCnt').textContent})""")
            chk("이번 달로 바꾸면 기간 밖 기록이 빠짐", info2["n"] == 0 and info2["empty"] == 1, info2)
            pg.click('#cnSpRange [data-spr="all"]')
            pg.wait_for_timeout(700)
            pg.click("#cnSpCancel")
            pg.wait_for_timeout(300)

            print("— ③ 자리배치 모둠 안 번호 ↔ 출석번호 —")
            pg.click('[data-view="info"]')
            pg.wait_for_timeout(600)
            pg.click('[data-wt="seat"]')
            pg.wait_for_timeout(900)
            pg.click('[data-stab="2"]')
            pg.wait_for_timeout(500)
            bt = pg.evaluate("""() => {const b=document.querySelector('#seatNumModeBtn'); return b? {txt:b.textContent.trim(), hidden:b.offsetParent===null} : null;}""")
            print("   단추:", bt)
            chk("‘번호 전환’ 단추가 2 자리 위치에 있음", bt and not bt["hidden"])
            sno = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].slice(0,8).map(e=>e.textContent)")
            chk("기본은 모둠 안 번호(1~5)", sno and all(int(x) <= 5 for x in sno if x.isdigit()), sno)
            pg.click("#seatNumModeBtn")
            pg.wait_for_timeout(700)
            sno2 = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].slice(0,20).map(e=>e.textContent)")
            lbl2 = pg.text_content("#seatNumModeLb")
            sno_all = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].map(e=>e.textContent)")
            chk("한 번 누르면 출석번호(반 번호)", lbl2.strip() == "출석번호" and "27" in sno_all and "1" in sno_all and sno_all != sno, (lbl2, sno_all[:6]))
            chk("모둠 안 번호 데이터는 그대로", pg.evaluate("() => JSON.parse(localStorage.getItem('classlog.v2')).seating.cur.desks.filter(d=>d.n!=null).length") >= 27)
            pg.screenshot(path=str(OUT / "shot_seat_classnum_1368.png"))
            pg.click("#seatNumModeBtn")
            pg.wait_for_timeout(600)
            sno3 = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].slice(0,8).map(e=>e.textContent)")
            chk("다시 누르면 모둠 안 번호로 복귀", sno3 == sno, (sno3, sno))
            # 새로고침해도 기억
            pg.click("#seatNumModeBtn"); pg.wait_for_timeout(400)
            pg.reload(wait_until="load"); pg.wait_for_timeout(1500)
            pg.click('[data-view="info"]'); pg.wait_for_timeout(500)
            pg.click('[data-wt="seat"]'); pg.wait_for_timeout(900)
            lbl3 = pg.text_content("#seatNumModeLb").strip()
            chk("새로고침해도 고른 번호 모드 유지", lbl3 == "출석번호", lbl3)
            sno4 = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].slice(0,20).map(e=>e.textContent)")
            sno4all = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].map(e=>e.textContent)")
            chk("새로고침 뒤에도 출석번호로 보임", "27" in sno4all, sno4all[:6])
            pg.click("#seatNumModeBtn"); pg.wait_for_timeout(500)

            print("— 배지 색 —")
            pg.click('[data-view="eval"]'); pg.wait_for_timeout(700)
            cols = pg.evaluate("""() => {
              const u=document.querySelector('#evCards .ev-bdg.unit'), p=document.querySelector('#evCards .ev-bdg.perf');
              const cs=e=>e?{bg:getComputedStyle(e).backgroundColor, fg:getComputedStyle(e).color, br:getComputedStyle(e).borderRadius}:null;
              return {unit:cs(u), perf:cs(p)};
            }""")
            print("   ", cols)
            chk("수행 = 진한 슬레이트(#37424F) 채움", cols["perf"] and cols["perf"]["bg"] == "rgb(55, 66, 79)", cols["perf"])
            chk("단원 = 머스타드(#EFC75E) 채움", cols["unit"] and cols["unit"]["bg"] == "rgb(239, 199, 94)", cols["unit"])
            chk("단원은 모서리 6px", cols["unit"] and cols["unit"]["br"] == "6px", cols["unit"])
            pg.screenshot(path=str(OUT / "shot_eval_badges_1368.png"))

            print("— 콘솔 오류 —")
            chk("콘솔 오류 0", len(errs) == 0, errs[:5])
            ctx.close()
            b.close()
    finally:
        srv.shutdown()

    print("\n통과 %d · 실패 %d" % (len(ok), len(bad)))
    if bad:
        print("실패:", bad)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
