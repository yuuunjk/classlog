#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 밤 모드 — 새로 만든 팝업·미리보기·번호 칩이 밤에도 읽히는지."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
DB = OUT / "testdb.json"
bad = []


def chk(n, c, e=""):
    ([] if c else bad).append(n)
    print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))


def lum(rgb):
    def f(c):
        c = c / 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = rgb
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def rgba(s):
    import re
    m = re.findall(r"[\d.]+", s)
    return tuple(int(float(x)) for x in m[:3])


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
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1500)
            for k in "1004":
                sel = '#appLockKeypad [data-key="%s"]' % k
                if pg.query_selector(sel) and pg.is_visible(sel):
                    pg.click(sel); pg.wait_for_timeout(60)
            pg.wait_for_timeout(400)
            pg.click("#nightToggle")
            pg.wait_for_timeout(1000)
            chk("밤 모드로 바뀜", pg.evaluate("() => document.documentElement.getAttribute('data-theme')") == "night")

            pg.click('[data-view="eval"]'); pg.wait_for_timeout(700)
            pg.click("#evMissBtn"); pg.wait_for_timeout(600)
            c = pg.evaluate("""() => {const q=s=>document.querySelector(s);
              const cs=e=>e?{bg:getComputedStyle(e).backgroundColor, fg:getComputedStyle(e).color}:null;
              return {card:cs(q('#evMissList .ev-pcard')), chip:cs(q('#evMissList .ev-pstu')),
                      k:cs(q('#evMissList .ev-prow.miss>.k')), go:cs(q('#evMissList .ev-pgo')),
                      unit:cs(q('#evMissList .ev-bdg.unit')), perf:cs(q('#evMissList .ev-bdg.perf'))};}""")
            print("   ", c)
            for key, pair in [("카드", ("card", "fg")), ("학생 칩", ("chip", "fg"))]:
                pass
            def ratio(a, b):
                la, lb = lum(rgba(a)), lum(rgba(b))
                hi, lo = max(la, lb), min(la, lb)
                return round((hi + .05) / (lo + .05), 2)
            for name, sel in [("카드 글자", "card"), ("학생 칩", "chip"), ("미실시 라벨", "k"), ("채점표 단추", "go"), ("단원 배지", "unit"), ("수행 배지", "perf")]:
                obj = c[sel]
                r = ratio(obj["bg"], obj["fg"])
                chk("밤 %s 대비 4.5:1 이상" % name, r >= 4.5, r)
            pg.screenshot(path=str(OUT / "shot_eval_night.png"))
            pg.click("#evMissDone"); pg.wait_for_timeout(300)

            pg.click('[data-view="info"]'); pg.wait_for_timeout(400)
            pg.click('[data-wt="seat"]'); pg.wait_for_timeout(800)
            chip = pg.evaluate("""() => {const e=document.querySelector('#seatNumModeBtn');const s=getComputedStyle(e);
                return {bg:s.backgroundColor, fg:s.color, b:getComputedStyle(e.querySelector('b')).color};}""")
            print("   번호 칩:", chip)
            chk("밤 번호 칩 대비 4.5:1", ratio(chip["bg"], chip["fg"]) >= 4.5, ratio(chip["bg"], chip["fg"]))
            chk("밤 번호 칩 숫자 대비 4.5:1", ratio(chip["bg"], chip["b"]) >= 4.5, ratio(chip["bg"], chip["b"]))
            pg.screenshot(path=str(OUT / "shot_seat_night.png"))

            pg.click('[data-view="counsel"]'); pg.wait_for_timeout(500)
            pg.click('#counselStudents [data-cno="12"] .cn-av'); pg.wait_for_timeout(400)
            btn = pg.evaluate("""() => {const e=document.querySelector('#counselStuBanner [data-cnsp]');const s=getComputedStyle(e);
                return {bg:s.backgroundColor, fg:s.color};}""")
            chk("밤 개인 상담 출력 단추 대비 4.5:1", ratio(btn["bg"], btn["fg"]) >= 4.5, (btn, ratio(btn["bg"], btn["fg"])))
            pg.click("#counselStuBanner [data-cnsp]"); pg.wait_for_timeout(1200)
            wr = pg.evaluate("""() => {const w=document.querySelector('#cnSpWrap');const s=getComputedStyle(w);
                return {bg:s.backgroundColor, iframe:getComputedStyle(document.querySelector('#cnSpFrame')).backgroundColor};}""")
            print("   미리보기 바탕:", wr)
            chk("밤 미리보기 바탕은 어둡게", lum(rgba(wr["bg"])) < .1, wr["bg"])
            chk("A4 종이는 흰 바탕 유지", wr["iframe"] == "rgb(255, 255, 255)", wr["iframe"])
            pg.screenshot(path=str(OUT / "shot_print_night.png"))
            chk("콘솔 오류 0", not errs, errs[:3])
            ctx.close(); b.close()
    finally:
        srv.shutdown()
    print("실패:", bad if bad else "없음")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
