#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16 — 라이브(yuuunjk.github.io/classlog)에서 단원 ↔ 평가 방법 세로 정렬 0px 확인
   · 캐시 classlog-v3.5.0-r16 · 화면 배지 v3.5.0
   · 1368×855: 1줄 단원 / 2줄 평가 방법 시작선 0px (영역+방법 있는 모든 평가)
   · 412×915·800×1280: 세로 한 열 그대로
   · 스크린샷: downloads/classlog_v350r16_eval_align_1368.png · _412.png
"""
import json, pathlib, sys, re
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE.parent / "r14" / "out" / "testdb.json"
DL = pathlib.Path("/workspace/downloads")
LIVE = "https://yuuunjk.github.io/classlog/"
ok, bad = [], []


def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else " FAIL ") + n + ((" — " + str(e)) if e else ""))


db = DB.read_text(encoding="utf-8")
DL.mkdir(parents=True, exist_ok=True)

GEO = """() => {
  const c = document.querySelector('#evDInfo');
  if (!c) return null;
  const cells = [...c.querySelectorAll('.di')].map(el => {
    const r = el.getBoundingClientRect();
    const k = el.querySelector('.k'), v = el.querySelector('.v');
    const lh = parseFloat(getComputedStyle(v).lineHeight);
    const row = el.closest('.di-row');
    return {row: (row.className||'').trim(), n: row.dataset.n || null, k: k.textContent, v: v.textContent,
            x: +r.left.toFixed(2), vx: +v.getBoundingClientRect().left.toFixed(2), kx: +k.getBoundingClientRect().left.toFixed(2),
            y: +r.top.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2),
            right: +r.right.toFixed(2), vr: +v.getBoundingClientRect().right.toFixed(2),
            lines: Math.round(r.height / lh)};
  });
  const cr = c.getBoundingClientRect();
  return {cont: {w: +cr.width.toFixed(2), l: +cr.left.toFixed(2), h: +cr.height.toFixed(2), r: +cr.right.toFixed(2)},
    cols: getComputedStyle(c).gridTemplateColumns, gap: getComputedStyle(c).gap,
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, cells};
}"""

PICK = """(id) => { for (let i=0;i<6;i++){
    const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
    if(h){h.click();return true;}
    const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(h=>h.getAttribute('aria-expanded')==='false');
    if(!s.length) break; s[0].click(); }
  const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
  if(h){h.click();return true;} return false; }"""


def rows_of(g):
    r1 = [c for c in g["cells"] if c["row"].startswith("di-row r1")]
    r2 = [c for c in g["cells"] if c["row"].startswith("di-row r2")]
    return r1, r2


with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto(LIVE + "?cb=r16", wait_until="load")
    pg.wait_for_timeout(4500)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(1000)

    ver = pg.evaluate("""() => { const el = [...document.querySelectorAll('.hd-chip.blue')].find(x => /^v\\d/.test(x.textContent.trim())); return el ? el.textContent.trim() : '(없음)'; }""")
    chk("라이브 화면 배지 v3.5.0", ver == "v3.5.0", ver)
    cname = pg.evaluate("""async () => { const ks = await caches.keys(); return ks.join(','); }""")
    chk("라이브 캐시 classlog-v3.5.0-r16", "classlog-v3.5.0-r16" in cname, cname)
    chk("라이브에 r16 코드", pg.evaluate("""() => document.documentElement.outerHTML.includes('grid-area:1/2/1/-1')"""))

    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(600)

    # ---- 1368: 영역+방법 있는 평가 모두 0px ----
    for eid, sem in (("e102", "1"), ("e120", "2")):
        pg.click('#evSemSeg [data-sem="%s"]' % sem); pg.wait_for_timeout(600)
        chk("라이브 %s 선택" % eid, pg.evaluate(PICK, eid)); pg.wait_for_timeout(700)
        g = pg.evaluate(GEO); r1, r2 = rows_of(g)
        m = [c for c in r2 if c["k"] == "평가 방법"]
        chk("라이브 %s 두 줄" % eid, len(r1) == 2 and len(r2) >= 2, [c["k"] for c in g["cells"]])
        chk("라이브 %s 단원↔평가 방법 시작 0px" % eid,
            bool(m) and abs(m[0]["x"] - r1[1]["x"]) < 0.5 and abs(m[0]["kx"] - r1[1]["kx"]) < 0.5
            and abs(m[0]["vx"] - r1[1]["vx"]) < 0.5,
            (r1[1]["x"], m[0]["x"] if m else None, r1[1]["vx"], m[0]["vx"] if m else None))
        chk("라이브 %s 2줄 오른쪽 끝까지" % eid, abs(r2[-1]["right"] - g["cont"]["r"]) <= 1, (r2[-1]["right"], g["cont"]["r"]))
        chk("라이브 %s 칸 겹침·값 넘침 없음" % eid,
            all(c["vr"] <= c["right"] + 1 for c in r2) and all(r2[i]["right"] <= r2[i + 1]["x"] for i in range(len(r2) - 1)),
            [(c["k"], c["x"], c["right"], c["vr"]) for c in r2])
        chk("라이브 %s 첫 줄 한 높이" % eid, len({round(c["y"], 1) for c in r2}) == 1, [(c["k"], c["y"]) for c in r2])
        print("   칸 너비", [(c["k"], c["w"]) for c in r2], "cols", g["cols"])

    # e102로 스크린샷 (1368)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(600)
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(700)
    g = pg.evaluate(GEO)
    chk("라이브 1368 가로 넘침 0", g["sw"] <= g["cw"] + 1, (g["sw"], g["cw"]))
    pg.screenshot(path=str(DL / "classlog_v350r16_eval_align_1368.png"))
    chk("스크린샷 1368", (DL / "classlog_v350r16_eval_align_1368.png").exists(), DL / "classlog_v350r16_eval_align_1368.png")

    # ---- 영역 없는 조합: 자연스럽게 채움 ----
    for eid, want in (("e101", ["실시일", "단원", "평가 방법", "평가 내용"]),
                      ("e103", ["실시일", "단원", "평가 내용"]),
                      ("e100", ["실시일", "단원", "평가 영역", "평가 내용"])):
        pg.evaluate(PICK, eid); pg.wait_for_timeout(600)
        gg = pg.evaluate(GEO); r1, r2 = rows_of(gg)
        chk("라이브 %s 구성 %s" % (eid, "/".join(want)), [c["k"] for c in gg["cells"]] == want, [c["k"] for c in gg["cells"]])
        chk("라이브 %s 구멍 없이 왼쪽부터" % eid, abs(r2[0]["x"] - r1[0]["x"]) < 0.5, (r1[0]["x"], r2[0]["x"]))
        chk("라이브 %s 줄 오른쪽 끝까지" % eid, abs(r2[-1]["right"] - gg["cont"]["r"]) <= 1, (r2[-1]["right"], gg["cont"]["r"]))

    # ---- 412 세로 한 열 ----
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(600)
    pg.set_viewport_size({"width": 412, "height": 915}); pg.wait_for_timeout(1000)
    pg.evaluate("() => { const el = document.querySelector('#evDetail'); if(el) el.scrollIntoView({block:'start'}); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => window.scrollBy(0, -72)"); pg.wait_for_timeout(400)
    g4 = pg.evaluate(GEO)
    cells = g4["cells"]
    chk("라이브 412 한 열(모두 같은 x)", len({c["x"] for c in cells}) == 1, [(c["k"], c["x"]) for c in cells])
    chk("라이브 412 위에서 아래로", [c["k"] for c in cells] == ["실시일", "단원", "평가 영역", "평가 방법", "평가 내용"], [c["k"] for c in cells])
    chk("라이브 412 세로 간격 3px", all(abs(cells[i + 1]["y"] - (cells[i]["y"] + cells[i]["h"]) - 3) < 0.8
                                       for i in range(len(cells) - 1)), [(c["k"], c["y"], c["h"]) for c in cells])
    chk("라이브 412 가로 넘침 0", g4["sw"] <= g4["cw"] + 1, (g4["sw"], g4["cw"]))
    pg.screenshot(path=str(DL / "classlog_v350r16_eval_align_412.png"))
    chk("스크린샷 412", (DL / "classlog_v350r16_eval_align_412.png").exists(), DL / "classlog_v350r16_eval_align_412.png")

    # ---- 800 ----
    pg.set_viewport_size({"width": 800, "height": 1280}); pg.wait_for_timeout(900)
    g8 = pg.evaluate(GEO)
    cells8 = g8["cells"]
    chk("라이브 800 한 열", len({c["x"] for c in cells8}) == 1, [(c["k"], c["x"]) for c in cells8])
    chk("라이브 800 가로 넘침 0", g8["sw"] <= g8["cw"] + 1, (g8["sw"], g8["cw"]))

    # ---- 밤 모드 ----
    pg.set_viewport_size({"width": 1368, "height": 855}); pg.wait_for_timeout(800)
    pg.click("#nightToggle"); pg.wait_for_timeout(1500)
    gn = pg.evaluate(GEO); r1, r2 = rows_of(gn)
    m = [c for c in r2 if c["k"] == "평가 방법"]
    chk("라이브 밤 모드 단원↔평가 방법 0px", bool(m) and abs(m[0]["x"] - r1[1]["x"]) < 0.5 and abs(m[0]["vx"] - r1[1]["vx"]) < 0.5,
        (r1[1]["x"], m[0]["x"], r1[1]["vx"], m[0]["vx"]))
    d = pg.evaluate("""() => {
      const el = document.querySelector('#evDInfo .di-row.r2 .di .k'), vv = document.querySelector('#evDInfo .di-row.r2 .di .v');
      let bg = null, n = el;
      while (n) { const c = getComputedStyle(n).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') { bg = c; break; } n = n.parentElement; }
      return {theme: document.documentElement.getAttribute('data-theme'), fg: getComputedStyle(el).color, v: getComputedStyle(vv).color, bg};
    }""")

    def lum(c):
        mm = re.findall(r"[\d.]+", c); r_, g_, bl = [float(x) / 255 for x in mm[:3]]
        f = lambda u: (u / 12.92) if u <= 0.03928 else ((u + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r_) + 0.7152 * f(g_) + 0.0722 * f(bl)

    def ratio(a, c):
        la, lb = lum(a), lum(c); hi, lo = max(la, lb), min(la, lb); return (hi + 0.05) / (lo + 0.05)

    chk("라이브 밤 모드", d["theme"] == "night", d["theme"])
    chk("라이브 밤 모드 라벨 대비 4.5:1+", ratio(d["fg"], d["bg"]) >= 4.5, round(ratio(d["fg"], d["bg"]), 2))
    chk("라이브 밤 모드 값 대비 4.5:1+", ratio(d["v"], d["bg"]) >= 4.5, round(ratio(d["v"], d["bg"]), 2))
    pg.screenshot(path=str(DL / "classlog_v350r16_eval_align_1368_night.png"))

    chk("라이브 콘솔 오류 0", not errs, errs[:4])
    b.close()

print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
