#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 화면 크기별 점검 — 1368×855 · 800×1280 · 412×915 에서
① 자리배치 도구 줄이 한 줄인지(줄 높이) ② 팝업·미리보기 가로 넘침 ③ 콘솔 오류."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
DB = OUT / "testdb.json"
SIZES = [(1368, 855), (800, 1280), (412, 915)]
bad = []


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
            for w, h in SIZES:
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                    locale="ko-KR", timezone_id="Asia/Seoul")
                pg = ctx.new_page()
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
                pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
                pg.wait_for_timeout(1600)
                for k in "1004":
                    sel = '#appLockKeypad [data-key="%s"]' % k
                    if pg.query_selector(sel) and pg.is_visible(sel):
                        pg.click(sel); pg.wait_for_timeout(60)
                pg.wait_for_timeout(500)
                rows = {}

                # 자리배치 — 2 자리 위치 도구 줄 높이
                pg.click('[data-view="info"]'); pg.wait_for_timeout(400)
                pg.click('[data-wt="seat"]'); pg.wait_for_timeout(800)
                pg.click('[data-stab="2"]'); pg.wait_for_timeout(400)
                tools = pg.evaluate("""() => {const t=document.querySelector('#seatEditbar');
                  const pane=document.querySelector('.stab-pane[data-pane="2"]');
                  const btns=[...pane.querySelectorAll('button')];
                  const tops=[...new Set(btns.map(e=>Math.round(e.getBoundingClientRect().top)))];
                  return {h: Math.round(t.getBoundingClientRect().height), lines: tops.length,
                          paneW: Math.round(pane.getBoundingClientRect().width),
                          chip: (()=>{const c=document.querySelector('#seatNumModeBtn'); const r=c.getBoundingClientRect();
                                  return {w:Math.round(r.width), top:Math.round(r.top), right:Math.round(r.right)};})()};}""")
                rows["seat"] = tools
                if w == 1368:
                    pg.screenshot(path=str(OUT / "shot_seat_1368.png"))
                # 번호 전환
                pg.click("#seatNumModeBtn"); pg.wait_for_timeout(500)
                if w == 412:
                    pg.screenshot(path=str(OUT / "shot_seat_412.png"))
                pg.click("#seatNumModeBtn"); pg.wait_for_timeout(300)

                # 평가 팝업
                pg.click('[data-view="eval"]'); pg.wait_for_timeout(600)
                pg.click("#evMissBtn"); pg.wait_for_timeout(500)
                ev = pg.evaluate("""() => {const c=document.querySelector('#evMissModal .mcard');
                   return {w: Math.round(c.getBoundingClientRect().width), h: Math.round(c.getBoundingClientRect().height),
                           over: document.documentElement.scrollWidth - window.innerWidth,
                           cards: document.querySelectorAll('#evMissList .ev-pcard').length};}""")
                rows["eval"] = ev
                if w in (412, 800):
                    pg.screenshot(path=str(OUT / ("shot_eval_%d.png" % w)))
                pg.click("#evMissDone"); pg.wait_for_timeout(300)

                # 개인 상담 출력
                pg.click('[data-view="counsel"]'); pg.wait_for_timeout(500)
                if pg.is_visible("#counselStuSelect"):
                    pg.select_option("#counselStuSelect", "12")
                else:
                    pg.click('#counselStudents [data-cno="12"] .cn-av')
                pg.wait_for_timeout(400)
                pg.click("#counselStuBanner [data-cnsp]"); pg.wait_for_timeout(1200)
                pr = pg.evaluate("""() => {const c=document.querySelector('#cnStuPrintModal .mcard');
                   const f=document.querySelector('#cnSpFrame'); const r=f.getBoundingClientRect();
                   const wr=document.querySelector('#cnSpWrap').getBoundingClientRect();
                   return {w: Math.round(c.getBoundingClientRect().width), h: Math.round(c.getBoundingClientRect().height),
                           frameW: Math.round(r.width), wrapW: Math.round(wr.width),
                           over: document.documentElement.scrollWidth - window.innerWidth};}""")
                rows["print"] = pr
                if w in (412, 800):
                    pg.screenshot(path=str(OUT / ("shot_print_%d.png" % w)))
                pg.click("#cnSpCancel"); pg.wait_for_timeout(200)

                print("%dx%d" % (w, h), json.dumps(rows, ensure_ascii=False))
                if errs:
                    print("   오류:", errs[:4])
                    bad.append((w, h, errs[:2]))
                for k, v in rows.items():
                    if v.get("over", 0) > 1:
                        bad.append((w, h, "overflow " + k))
                ctx.close()
            b.close()
    finally:
        srv.shutdown()
    print("이상:", bad if bad else "없음")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
