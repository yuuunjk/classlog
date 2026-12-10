#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 단원·수행 배지 2안(슬레이트·머스타드)이 낮·밤·톤에서 읽히고 겹치지 않는지 재고 캡처합니다."""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = pathlib.Path("/workspace/work/classlog-print-mock/db.json")
OUT = HERE / "out" / "badges"
OK, BAD = [], []


def chk(name, cond, extra=""):
    (OK if cond else BAD).append(name)
    print(("  OK  " if cond else "  FAIL") + " " + name + ((" — " + str(extra)) if extra else ""))


def lum(rgb):
    def f(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(fg, bg):
    a, b = lum(fg), lum(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def parse(s):
    n = [int(x) for x in s[s.find("(") + 1:s.find(")")].split(",")[:3]]
    return tuple(n)


def probe(pg):
    return pg.evaluate("""() => {
      const out = {};
      const unit = document.querySelector('.ev-srow .ev-bdg.unit');
      const perf = document.querySelector('.ev-srow .ev-bdg.perf');
      const big  = document.getElementById('evBadge');
      const g = el => { if(!el) return null; const c = getComputedStyle(el); const r = el.getBoundingClientRect();
        return {tx:el.textContent.trim(), bg:c.backgroundColor, fg:c.color, bd:c.borderTopColor, rad:c.borderTopLeftRadius,
                x:Math.round(r.x), w:Math.round(r.width), h:Math.round(r.height)}; };
      out.unit = g(unit); out.perf = g(perf); out.big = g(big);
      // 겹침·잘림: 줄 안에서 배지 오른쪽 끝이 줄 오른쪽 끝을 넘지 않는지
      out.fits = [...document.querySelectorAll('.ev-srow')].map(r => {
        const rb = r.getBoundingClientRect();
        const bs = [...r.querySelectorAll('.ev-bdg, .ev-st-bdg')].map(b => b.getBoundingClientRect());
        return {over: bs.some(b => b.right > rb.right + 1), clipped: r.scrollWidth > r.clientWidth + 1};
      });
      return out;
    }""")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    db = DB.read_text(encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--disable-gpu"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2,
                            locale="ko-KR", timezone_id="Asia/Seoul")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
        pg.goto("http://127.0.0.1:8801/index.html", wait_until="load")
        pg.wait_for_timeout(1500)
        for k in "1234":
            sel = f'#appLockKeypad [data-key="{k}"]'
            if pg.query_selector(sel) and pg.is_visible(sel):
                pg.click(sel); pg.wait_for_timeout(60)
        pg.wait_for_timeout(800)
        pg.click('[data-view="eval"]')
        pg.wait_for_timeout(900)
        pg.click("#evSemSeg [data-sem='2']")
        pg.wait_for_timeout(600)

        print("— 낮(옐로우) —")
        d = probe(pg)
        chk("단원 배지 = 슬레이트 채움", d["unit"]["bg"] == "rgb(55, 66, 79)", d["unit"])
        chk("단원 배지 모서리 6px", d["unit"]["rad"] == "6px", d["unit"]["rad"])
        chk("수행 배지 = 머스타드 채움", d["perf"]["bg"] == "rgb(239, 199, 94)", d["perf"])
        chk("수행 배지 알약(999px)", d["perf"]["rad"] == "999px", d["perf"]["rad"])
        cu = ratio(parse(d["unit"]["fg"]), parse(d["unit"]["bg"]))
        cp = ratio(parse(d["perf"]["fg"]), parse(d["perf"]["bg"]))
        chk("단원 대비 4.5:1 이상", cu >= 4.5, round(cu, 2))
        chk("수행 대비 4.5:1 이상", cp >= 4.5, round(cp, 2))
        chk("줄 안에서 배지 넘침·잘림 0", all((not f["over"]) and (not f["clipped"]) for f in d["fits"]),
            [f for f in d["fits"] if f["over"] or f["clipped"]][:3])
        chk("상세 머리 큰 배지도 같은 색", d["big"] and d["big"]["bg"] in ("rgb(55, 66, 79)", "rgb(239, 199, 94)"), d["big"])
        # 목록 캡처(고른 평가 카드 포함)
        pg.mouse.move(680, 120); pg.wait_for_timeout(250)
        box = pg.evaluate("""() => {const l=document.querySelector('.ev-list').getBoundingClientRect();
            return {x:l.x, y:l.y, width:l.width, height:l.height};}""")
        pg.screenshot(path=str(OUT / "day_list.png"), clip=box)
        pg.screenshot(path=str(OUT / "day_full.png"))
        head = pg.evaluate("""() => {const h=document.querySelector('.ev-dhead, .ev-main .ev-dtitle').parentElement.getBoundingClientRect();
            return {x:h.x, y:h.y, width:h.width, height:Math.min(h.height, 190)};}""")
        pg.screenshot(path=str(OUT / "day_detail.png"), clip=head)

        print("— 밤 —")
        pg.click("#nightToggle")
        pg.wait_for_timeout(1200)
        n = probe(pg)
        chk("밤: 단원 배지 슬레이트 채움 고정", n["unit"]["bg"] == "rgb(57, 67, 79)", n["unit"])
        chk("밤: 수행 배지 머스타드 고정", n["perf"]["bg"] == "rgb(199, 162, 76)", n["perf"])
        nu = ratio(parse(n["unit"]["fg"]), parse(n["unit"]["bg"]))
        np_ = ratio(parse(n["perf"]["fg"]), parse(n["perf"]["bg"]))
        chk("밤: 단원 대비 4.5:1 이상", nu >= 4.5, round(nu, 2))
        chk("밤: 수행 대비 4.5:1 이상", np_ >= 4.5, round(np_, 2))
        chk("밤: 두 배지가 서로 다른 색", n["unit"]["bg"] != n["perf"]["bg"])
        chk("밤: 줄 안에서 배지 넘침·잘림 0", all((not f["over"]) and (not f["clipped"]) for f in n["fits"]))
        pg.mouse.move(680, 120); pg.wait_for_timeout(250)
        pg.screenshot(path=str(OUT / "night_list.png"), clip=box)
        pg.screenshot(path=str(OUT / "night_full.png"))

        print("— 낮으로 돌아와 다른 톤(핑크) —")
        pg.click("#nightToggle"); pg.wait_for_timeout(900)
        pg.evaluate("""() => { const b=document.querySelector('[data-view="settings"]'); if(b) b.click(); }""")
        pg.wait_for_timeout(700)
        tp = pg.evaluate("""() => {
          const c=[...document.querySelectorAll('.theme-card, [data-theme]')].find(e=>/핑크/.test(e.textContent));
          if(!c) return null; c.click(); return c.textContent.trim().slice(0,12);
        }""")
        pg.wait_for_timeout(1000)
        pg.click('[data-view="eval"]'); pg.wait_for_timeout(800)
        pk = probe(pg)
        chk("핑크 톤에서도 두 배지가 보임", pk["unit"] and pk["perf"], (pk["unit"] or {}).get("bg"))
        print("   핑크 톤 색:", (pk["unit"] or {}).get("bg"), (pk["perf"] or {}).get("bg"))
        pg.screenshot(path=str(OUT / "pink_full.png"))
        print("   톤 클릭:", tp)
        print("errors:", errs[:5])
        b.close()

    print("\n통과 %d · 실패 %d" % (len(OK), len(BAD)))
    if BAD:
        print("실패:", BAD)


if __name__ == "__main__":
    import functools, http.server, socketserver, threading
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 8801), functools.partial(Quiet, directory=str(REPO)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    main()
    httpd.shutdown()
