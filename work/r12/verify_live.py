#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 라이브 검증 — yuuunjk.github.io/classlog 에 r12 가 실제로 올라갔는지,
세 기능 + 배지 색이 라이브에서 도는지 확인하고 요청받은 스크린샷 4장을 저장합니다."""
import json, pathlib, time, urllib.request
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "live"
DL = pathlib.Path("/workspace/downloads")
DB = HERE / "out" / "testdb.json"
URL = "https://yuuunjk.github.io/classlog/"
ok, bad = [], []


def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else "  FAIL") + " " + name + ((" — " + str(extra)) if extra else ""))


def wait_live(needle, timeout=600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(URL + "sw.js?" + str(int(time.time())), timeout=20) as r:
                body = r.read().decode("utf-8", "replace")
            if needle in body:
                print("라이브 sw.js 에 %s 확인 (%.0fs)" % (needle, time.time() - t0))
                return True
        except Exception as e:
            print("  ...", e)
        time.sleep(10)
    return False


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DL.mkdir(exist_ok=True)
    if not wait_live("classlog-v3.5.0-r12"):
        print("!! 라이브에 r12 가 아직 없습니다")
        return 1
    db = DB.read_text(encoding="utf-8")

    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2,
                            locale="ko-KR", timezone_id="Asia/Seoul", service_workers="block")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);localStorage.removeItem('classlog.counsel.stuprint.v1');}catch(e){}"
                           % json.dumps(db))
        pg.goto(URL + "?v=r12live", wait_until="load")
        pg.wait_for_timeout(2600)
        for k in "1004":
            sel = '#appLockKeypad [data-key="%s"]' % k
            if pg.query_selector(sel) and pg.is_visible(sel):
                pg.click(sel); pg.wait_for_timeout(70)
        pg.wait_for_timeout(800)

        chips = pg.eval_on_selector_all(".hd-chip", "els=>els.map(e=>e.textContent.trim())")
        print("   버전 칩:", chips)
        chk("라이브 화면 버전 v3.5.0", "v3.5.0" in chips, chips)

        # ── 평가 탭 · 배지 색 ──
        pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
        cols = pg.evaluate("""() => {
          const cs=e=>e?{bg:getComputedStyle(e).backgroundColor, fg:getComputedStyle(e).color, br:getComputedStyle(e).borderRadius}:null;
          return {unit:cs(document.querySelector('#evCards .ev-bdg.unit')), perf:cs(document.querySelector('#evCards .ev-bdg.perf'))};}""")
        print("   배지:", cols)
        chk("라이브 수행 배지 = 슬레이트 네이비", cols["perf"] and cols["perf"]["bg"] == "rgb(55, 66, 79)", cols["perf"])
        chk("라이브 단원 배지 = 머스타드", cols["unit"] and cols["unit"]["bg"] == "rgb(239, 199, 94)", cols["unit"])
        pg.screenshot(path=str(DL / "classlog_v350r12_eval_badges_1368.png"))
        pg.screenshot(path=str(OUT / "eval_badges.png"))

        # ── 평가별 명단 팝업 ──
        pg.click("#evMissBtn"); pg.wait_for_timeout(800)
        info = pg.evaluate("""() => ({sub: document.querySelector('#evMissSub').textContent,
            cards: document.querySelectorAll('#evMissList .ev-pcard').length,
            chips: [...document.querySelectorAll('#evMissList .ev-pstu')].slice(0,4).map(e=>e.textContent.trim()),
            rows: document.querySelectorAll('#evMissList .ev-prow.miss').length,
            seg: [...document.querySelectorAll('#evMissSeg button')].map(b=>b.dataset.emv)})""")
        print("   팝업:", info)
        chk("라이브 팝업 = 평가별 카드", info["cards"] >= 3 and info["rows"] >= 3, info["cards"])
        chk("라이브 팝업 분류 3개", info["seg"] == ["all", "miss", "retest"], info["seg"])
        chk("라이브 팝업에 학생 칩", len(info["chips"]) >= 3, info["chips"])
        chk("라이브 팝업 머리 줄", "평가" in info["sub"] and "미실시" in info["sub"], info["sub"])
        pg.screenshot(path=str(DL / "classlog_v350r12_eval_pending_modal.png"))
        pg.screenshot(path=str(OUT / "eval_pending.png"))
        first = pg.query_selector("#evMissList .ev-pstu")
        who = first.text_content().strip()
        first.click(); pg.wait_for_timeout(800)
        jumped = pg.evaluate("() => ({closed: !document.querySelector('#evMissModal').classList.contains('open'), filter: (document.querySelector('#evFilters .fchip.on')||{}).textContent})")
        chk("라이브에서 학생 칩 → 채점표", jumped["closed"] and jumped["filter"] and "미실시" in jumped["filter"], (who, jumped))

        # ── 자리배치 번호 전환 ──
        pg.click('[data-view="info"]'); pg.wait_for_timeout(600)
        pg.click('[data-wt="seat"]'); pg.wait_for_timeout(1100)
        pg.wait_for_timeout(3000)   # 앞 단계 토스트가 사라진 뒤에 찍기
        chipTxt = pg.text_content("#seatNumModeBtn").strip()
        before = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].slice(0,6).map(e=>e.textContent)")
        chk("라이브 자리배치에 번호 전환 칩", chipTxt == "🔢 모둠원 번호", chipTxt)
        chk("기본은 모둠원 번호", all(int(x) <= 5 for x in before if x.isdigit()), before)
        pg.screenshot(path=str(DL / "classlog_v350r12_seat_num_toggle_group.png"))
        pg.click("#seatNumModeBtn"); pg.wait_for_timeout(1000)
        after = pg.evaluate("() => [...document.querySelectorAll('#seatPlan .seat-desk .sno')].map(e=>e.textContent)")
        lbl = pg.text_content("#seatNumModeLb").strip()
        chk("클릭 한 번에 출석번호", lbl == "출석번호" and "27" in after, (lbl, after[:6]))
        chk("모둠원 번호 데이터 보존", pg.evaluate("() => JSON.parse(localStorage.getItem('classlog.v2')).seating.cur.desks.filter(d=>d.n!=null).length") >= 27)
        pg.screenshot(path=str(DL / "classlog_v350r12_seat_num_toggle.png"))
        pg.screenshot(path=str(OUT / "seat_toggle.png"))
        pg.click("#seatNumModeBtn"); pg.wait_for_timeout(600)

        # ── 개인 상담 출력 ──
        pg.click('[data-view="counsel"]'); pg.wait_for_timeout(700)
        pg.click('#counselStudents [data-cno="12"] .cn-av'); pg.wait_for_timeout(600)
        chk("라이브 상담 머리에 개인 상담 출력 단추", pg.eval_on_selector_all("#counselStuBanner [data-cnsp]", "e=>e.length") == 1)
        pg.click("#counselStuBanner [data-cnsp]"); pg.wait_for_timeout(1800)
        pr = pg.evaluate("""() => {const d=document.querySelector('#cnSpFrame').contentDocument;
            return {open: document.querySelector('#cnStuPrintModal').classList.contains('open'),
                    title: d.querySelector('h1') ? d.querySelector('h1').textContent : null,
                    who: d.querySelector('.head-r .nm').textContent,
                    recs: d.querySelectorAll('.rec').length,
                    firstPart: d.querySelector('.rec .pt dt') ? d.querySelector('.rec .pt dt').textContent : null};}""")
        print("   미리보기:", pr)
        chk("라이브 개인 상담 미리보기", pr["open"] and pr["title"] == "개인 상담 기록")
        chk("라이브 미리보기 4건·실명", pr["recs"] == 4 and "오세훈" in pr["who"] and pr["firstPart"] == "경위", pr)
        pg.screenshot(path=str(DL / "classlog_v350r12_consult_print_preview.png"))
        pg.screenshot(path=str(OUT / "consult_preview.png"))
        pg.click("#cnSpCancel"); pg.wait_for_timeout(300)

        cache = pg.evaluate("async () => { try{ return await caches.keys(); }catch(e){ return []; } }")
        print("   캐시:", cache)
        chk("라이브 콘솔 오류 0", not errs, errs[:3])
        ctx.close(); b.close()

    print("\n통과 %d · 실패 %d" % (len(ok), len(bad)))
    if bad:
        print("실패:", bad)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
