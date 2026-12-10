#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 — 개인 상담 기록이 A4 인쇄에서 제대로 나오는지.
① 컴퓨터: 숨은 프레임 인쇄 경로(새 창 안 뜸) ② 휴대폰 UA: 새 창 + 인쇄 단추
③ 새 창 문서를 A4 PDF 로 구워 쪽수·글자 잘림 확인."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
DB = OUT / "testdb.json"
UA_MOBILE = ("Mozilla/5.0 (Linux; Android 14; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/120.0.0.0 Safari/537.36")
ok, bad = [], []


def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else "  FAIL") + " " + name + ((" — " + str(extra)) if extra else ""))


def open_preview(pg):
    pg.click('[data-view="counsel"]'); pg.wait_for_timeout(500)
    if pg.is_visible("#counselStuSelect"):
        pg.select_option("#counselStuSelect", "12")
    else:
        pg.click('#counselStudents [data-cno="12"] .cn-av')
    pg.wait_for_timeout(400)
    pg.click("#counselStuBanner [data-cnsp]")
    pg.wait_for_timeout(1300)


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

            # ── 컴퓨터 ──
            ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul")
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1600)
            for k in "1004":
                sel = '#appLockKeypad [data-key="%s"]' % k
                if pg.query_selector(sel) and pg.is_visible(sel):
                    pg.click(sel); pg.wait_for_timeout(60)
            pg.wait_for_timeout(400)
            open_preview(pg)
            html = pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.documentElement.outerHTML")
            (OUT / "consult_student.html").write_text(html, encoding="utf-8")
            n_btn = pg.evaluate("() => document.querySelector('#cnSpFrame').contentDocument.querySelectorAll('.pbtn').length")
            chk("미리보기 문서에는 인쇄 단추가 없음", n_btn == 0, n_btn)
            # 컴퓨터 인쇄 — 새 창 없이 숨은 프레임
            before = len(ctx.pages)
            pg.click("#cnSpGo")
            pg.wait_for_timeout(2000)
            chk("컴퓨터는 새 창 없이 인쇄 경로", len(ctx.pages) == before, len(ctx.pages))
            chk("컴퓨터 인쇄에서 콘솔 오류 없음", not errs, errs[:3])
            ctx.close()

            # ── 휴대폰 ──
            ctx2 = b.new_context(viewport={"width": 412, "height": 915}, locale="ko-KR",
                                 timezone_id="Asia/Seoul", user_agent=UA_MOBILE)
            pg2 = ctx2.new_page()
            errs2 = []
            pg2.on("pageerror", lambda e: errs2.append(str(e)))
            pg2.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
            pg2.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg2.wait_for_timeout(1600)
            for k in "1004":
                sel = '#appLockKeypad [data-key="%s"]' % k
                if pg2.query_selector(sel) and pg2.is_visible(sel):
                    pg2.click(sel); pg2.wait_for_timeout(60)
            pg2.wait_for_timeout(400)
            open_preview(pg2)
            with ctx2.expect_page(timeout=8000) as pi:
                pg2.click("#cnSpGo")
            doc = pi.value
            doc.wait_for_load_state("load")
            doc.wait_for_timeout(900)
            info = doc.evaluate("""() => ({title: document.title,
                pbtn: document.querySelectorAll('.pbtn').length,
                recs: document.querySelectorAll('.rec').length,
                phys: document.querySelector('.head-r .nm').textContent})""")
            print("   새 창:", info)
            chk("휴대폰은 새 창으로 열림", True)
            chk("새 창에 🖨️ 인쇄 / PDF로 저장 단추", info["pbtn"] == 1)
            chk("새 창 문서에 기록 4건·실명", info["recs"] == 4 and "오세훈" in info["phys"], info)

            pdf = doc.pdf(format="A4", print_background=True)
            (OUT / "consult_student.pdf").write_bytes(pdf)
            d = pymupdf.open(stream=pdf, filetype="pdf")
            chk("A4 PDF 로 만들어짐 (1쪽 이상)", d.page_count >= 1, d.page_count)
            pg0 = d[0]
            txt = pg0.get_text()
            chk("1쪽에 제목·이름이 인쇄됨", "개인 상담 기록" in txt and "오세훈" in txt)
            chk("인쇄물에 인쇄 단추가 안 찍힘", "PDF로 저장" not in txt)
            pix = pg0.get_pixmap(dpi=150)
            pix.save(str(OUT / "shot_consult_a4.png"))
            # 쪽이 넘칠 때 머리카락 잘림 — 각 쪽 위 여백에 글자가 시작하는지
            r = pg0.get_text("blocks")
            chk("1쪽 첫 글자가 위 여백 안", bool(r) and r[0][1] < 60, r[0][:2] if r else None)
            ctx2.close()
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
