#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 검사 — 보관본 인쇄 규칙이 실제로 그렇게 동작하는지 (화면↔인쇄, 탭 머리띠, 전체 인쇄)."""
import json, pathlib
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
HTML = (HERE / "out" / "archive.html").resolve()
OUT = HERE / "out"
ok, bad = [], []


def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else "  FAIL") + " " + name + ((" — " + str(extra)) if extra else ""))


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.goto(HTML.as_uri(), wait_until="load")
        pg.wait_for_timeout(800)

        disp = lambda sel: pg.evaluate("s => {const e=document.querySelector(s); return e?getComputedStyle(e).display:null;}", sel)

        print("— 화면 —")
        chk("화면: 표지 카드 보임", disp(".cov") != "none")
        chk("화면: 탭바 보임", disp(".tabbar") != "none")
        chk("화면: 검색·인쇄 도구줄 보임", disp(".toolbar") != "none")
        chk("화면: 머리띠 숨김", disp(".pband") == "none")
        chk("화면: 바닥글 숨김", disp(".pfoot") == "none")
        chk("화면: 기본 탭 머리띠 이름", pg.text_content("#pTabName").strip() == "일지·시간표", pg.text_content("#pTabName"))
        pg.click('.tab[data-tab="coun"]'); pg.wait_for_timeout(250)
        chk("탭을 바꾸면 머리띠 이름도 바뀜", pg.text_content("#pTabName").strip() == "상담" and pg.text_content("#pfTabName").strip() == "상담")
        pg.click('.tab[data-tab="eval"]'); pg.wait_for_timeout(250)
        chk("평가 탭 머리띠", pg.text_content("#pTabName").strip() == "평가")
        when = pg.text_content("#pWhen").strip()
        chk("인쇄 날짜 줄", "인쇄" in when and "영구 보관본" in when, when)

        print("— 인쇄 —")
        pg.emulate_media(media="print")
        pg.wait_for_timeout(250)
        hidden = {s: disp(s) for s in [".cov", ".tabbar", ".toolbar", ".mchips", ".search", ".pbtns"]}
        chk("인쇄: 표지·탭바·도구줄·검색·인쇄단추·월칩 모두 숨김",
            all(v == "none" for v in hidden.values()), hidden)
        chk("인쇄: 머리띠 보임", disp(".pband") == "flex")
        chk("인쇄: 바닥글 보임", disp(".pfoot") == "flex")
        cards = pg.evaluate("""() => {
          const list=[...document.querySelectorAll('#p-eval .card')];
          return {n:list.length, avoided:list.every(c=>getComputedStyle(c).breakInside==='avoid'||getComputedStyle(c).pageBreakInside==='avoid'),
                  bg:getComputedStyle(list[0]).backgroundColor, radius:getComputedStyle(list[0]).borderRadius,
                  fs:getComputedStyle(document.querySelector('#p-eval table.g')).fontSize};
        }""")
        chk("인쇄: 평가 카드가 쪽 경계에서 안 잘리게 설정", cards["avoided"], cards)
        chk("인쇄: 파스텔 카드 유지(크림 바탕·둥근 모서리)", cards["bg"] == "rgb(255, 253, 247)" and cards["radius"].startswith("9px"), cards["bg"])
        chk("인쇄: 점수표 글자 9px", cards["fs"] == "9px", cards["fs"])
        stats = pg.evaluate("""() => {const s=document.querySelector('#p-att .stat'); const c=document.querySelector('#p-att .stats');
           return {border:getComputedStyle(s).borderTopWidth, bg:getComputedStyle(s).backgroundColor, tone:getComputedStyle(c).gap};}""")
        chk("인쇄: 출결 요약이 알약 단추가 아닌 숫자 줄", stats["border"] == "0px" and stats["bg"] == "rgba(0, 0, 0, 0)", stats)

        # 인쇄물에서 가려지는 글자가 없는지 — 쪽마다 첫 줄이 머리띠와 겹치지 않는지
        pdf = OUT / "check_eval.pdf"
        pg.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        d = pymupdf.open(str(pdf))
        first = d[0].get_text().strip().split("\n")[:2]
        tops = [round(min([b[1] for b in pg.get_text]) if False else 0, 1)]
        chk("평가 인쇄 쪽수 6쪽", len(d) == 6, len(d))
        chk("첫 쪽 첫 줄 = 머리띠", first[0].startswith("6학년 2반 학급일지"), first)
        # 각 쪽 첫 글자의 y좌표가 머리띠 아래(≈40pt)에 있는지
        tops = []
        for i, page in enumerate(d):
            words = page.get_text("words")
            if words:
                words.sort(key=lambda w: (round(w[1], 1), w[0]))
                tops.append((i + 1, round(words[0][1], 1), words[0][4]))
        chk("모든 쪽 첫 글자가 종이 위쪽 여백 안(가려짐 없음)", all(y > 30 for _, y, _ in tops), tops)
        print("   쪽별 첫 글자:", tops[:6])
        d.close()

        print("— 전체 인쇄 —")
        pg.emulate_media(media="screen")
        pg.wait_for_timeout(150)
        # 헤드리스에서는 window.print() 가 곧바로 afterprint 를 불러 printall 이 풀리므로, 인쇄 창만 잠시 막아 둡니다
        pg.evaluate("() => { window.__printCalled = 0; window.print = () => { window.__printCalled++; }; }")
        pg.click("#pAll")
        pg.wait_for_timeout(600)
        cls = pg.evaluate("() => document.body.className")
        chk("전체 인쇄: 인쇄 창이 불림", pg.evaluate("() => window.__printCalled") == 1, pg.evaluate("() => window.__printCalled"))
        chk("전체 인쇄: body.printall", "printall" in cls, cls)
        chk("전체 인쇄: 머리띠 이름 = 전체 8탭", pg.text_content("#pTabName").strip() == "전체 8탭", pg.text_content("#pTabName"))
        pg.emulate_media(media="print")
        pg.wait_for_timeout(200)
        pdf2 = OUT / "check_printall.pdf"
        pg.pdf(path=str(pdf2), format="A4", print_background=True, prefer_css_page_size=True)
        d2 = pymupdf.open(str(pdf2))
        chk("전체 인쇄: 8탭 모두 인쇄(40쪽 이상)", len(d2) >= 40, len(d2))
        heads = []
        for i, page in enumerate(d2):
            t = page.get_text().strip().split("\n")
            heads.append((i + 1, t[0] if t else ""))
        # 각 탭 첫 쪽에 탭 제목(.ph)이 있는지
        joined = [h for _, h in heads]
        for name in ["📋 출결 기록", "🤠 학생기초자료", "✏️ 학생별 누가기록", "💬 상담 기록", "📊 평가 기록", "🗣️ 회의 · 업무 메모", "✅ 체크리스트"]:
            chk("전체 인쇄에 %s 있음" % name, any(name in j for j in joined))
        d2.close()
        pg.emulate_media(media="screen")
        pg.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
        pg.wait_for_timeout(300)
        chk("전체 인쇄 뒤 printall 풀림", "printall" not in pg.evaluate("() => document.body.className"))
        chk("전체 인쇄 뒤 머리띠 원래 탭으로", pg.text_content("#pTabName").strip() == "평가", pg.text_content("#pTabName"))
        chk("콘솔 오류 0", len(errs) == 0, errs[:4])
        print("\n통과 %d · 실패 %d" % (len(ok), len(bad)))
        if bad:
            print("실패:", bad)
        b.close()


main()
