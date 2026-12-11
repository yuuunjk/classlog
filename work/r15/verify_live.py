#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r15 — 라이브(yuuunjk.github.io/classlog)에서 평가 정보 두 줄 배치 실제 확인
   · 캐시 classlog-v3.5.0-r15 · 화면 배지 v3.5.0
   · 1368×855: 1줄 실시일·단원 / 2줄 평가 영역·평가 방법·평가 내용
   · 412×915: 세로 한 열 · 넘침 0
   · 스크린샷: downloads/classlog_v350r15_eval_1line_1368.png · _412.png"""
import json, pathlib, sys, re
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE.parent / "r14" / "out" / "testdb.json"
DL = pathlib.Path("/workspace/downloads")
LIVE = "https://yuuunjk.github.io/classlog/"
ok, bad = [], []


def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))


db = DB.read_text(encoding="utf-8")
DL.mkdir(parents=True, exist_ok=True)

GEO = """() => {
  const c = document.querySelector('#evDInfo');
  if (!c) return null;
  const cr = c.getBoundingClientRect();
  const rows = [];
  for (const rw of c.querySelectorAll('.di-row')) {
    const rr = rw.getBoundingClientRect();
    const cells = [];
    for (const el of rw.children) {
      const r = el.getBoundingClientRect();
      const k = el.querySelector('.k'), v = el.querySelector('.v');
      const lh = parseFloat(getComputedStyle(v).lineHeight);
      cells.push({k: k.textContent, v: v.textContent, x: Math.round(r.left), y: Math.round(r.top),
        w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right),
        vr: Math.round(v.getBoundingClientRect().right), lines: Math.round(r.height / lh)});
    }
    rows.push({cls: rw.className, n: rw.dataset.n || null, r: Math.round(rr.right),
      cols: getComputedStyle(rw).gridTemplateColumns, cells: cells});
  }
  return {cont: {w: Math.round(cr.width), l: Math.round(cr.left), r: Math.round(cr.right), h: Math.round(cr.height)},
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, rows: rows};
}"""

PICK = """(id) => { for (let i=0;i<6;i++){
    const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
    if(h){h.click();return true;}
    const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false');
    if(!s.length) break; s[0].click(); }
  const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
  if(h){h.click();return true;} return false; }"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto(LIVE + "?cb=r15", wait_until="load")
    pg.wait_for_timeout(4000)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)

    ver = pg.evaluate("""() => { const el = [...document.querySelectorAll('.hd-chip.blue')].find(x => /^v\\d/.test(x.textContent.trim())); return el ? el.textContent.trim() : '(없음)'; }""")
    chk("라이브 화면 배지 v3.5.0", ver == "v3.5.0", ver)
    cname = pg.evaluate("""async () => { const ks = await caches.keys(); return ks.join(','); }""")
    chk("라이브 캐시 classlog-v3.5.0-r15", "classlog-v3.5.0-r15" in cname, cname)
    chk("라이브에 r15 코드", pg.evaluate("""() => document.documentElement.outerHTML.includes('di-row r1')"""))

    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(600)
    chk("라이브 e102 선택", pg.evaluate(PICK, "e102")); pg.wait_for_timeout(700)

    g = pg.evaluate(GEO)
    labels = [[c["k"] for c in r["cells"]] for r in g["rows"]]
    chk("라이브 1368 두 줄", len(g["rows"]) == 2, [r["cls"] for r in g["rows"]])
    chk("라이브 1줄 실시일·단원", labels[0] == ["실시일", "단원"], labels[0])
    chk("라이브 2줄 평가 영역·평가 방법·평가 내용", labels[1] == ["평가 영역", "평가 방법", "평가 내용"], labels[1])
    chk("라이브 2줄 세 칸 같은 높이·한 줄씩",
        len({c["y"] for c in g["rows"][1]["cells"]}) == 1 and all(c["lines"] == 1 for c in g["rows"][1]["cells"]),
        [(c["k"], c["y"], c["lines"]) for c in g["rows"][1]["cells"]])
    chk("라이브 2줄이 줄 오른쪽 끝까지 참", abs(g["rows"][1]["cells"][-1]["right"] - g["rows"][1]["r"]) <= 1,
        (g["rows"][1]["cells"][-1]["right"], g["rows"][1]["r"]))
    chk("라이브 칸 겹침 없음", all(g["rows"][1]["cells"][i]["right"] <= g["rows"][1]["cells"][i + 1]["x"] for i in range(2)),
        [(c["x"], c["right"]) for c in g["rows"][1]["cells"]])
    chk("라이브 값이 칸 안에", all(c["vr"] <= c["right"] + 1 for c in g["rows"][1]["cells"]),
        [(c["k"], c["vr"], c["right"]) for c in g["rows"][1]["cells"]])
    chk("라이브 1368 가로 넘침 0", g["sw"] <= g["cw"] + 1, (g["sw"], g["cw"]))
    chk("라이브 1368 정보 줄 높이 45px 이하", g["cont"]["h"] <= 45, g["cont"]["h"])
    print("   칸 너비", [(c["k"], c["w"]) for c in g["rows"][1]["cells"]])

    pg.screenshot(path=str(DL / "classlog_v350r15_eval_1line_1368.png"))
    chk("스크린샷 1368", (DL / "classlog_v350r15_eval_1line_1368.png").exists(), DL / "classlog_v350r15_eval_1line_1368.png")

    # 다른 조합도 라이브에서 (영역 없음 · 내용만 · 영역+방법)
    for eid, want in (("e101", ["평가 방법", "평가 내용"]), ("e103", ["평가 내용"]), ("e100", ["평가 영역", "평가 내용"])):
        pg.evaluate(PICK, eid); pg.wait_for_timeout(600)
        gg = pg.evaluate(GEO)
        got = [c["k"] for c in gg["rows"][1]["cells"]] if len(gg["rows"]) > 1 else []
        chk("라이브 %s 2줄 %s" % (eid, "/".join(want)), got == want, got)
        chk("라이브 %s 빈 칸 없음" % eid, abs(gg["rows"][1]["cells"][-1]["right"] - gg["rows"][1]["r"]) <= 1,
            (gg["rows"][1]["cells"][-1]["right"], gg["rows"][1]["r"]))

    # 412 — 휴대폰: 세로 한 열
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(600)
    pg.set_viewport_size({"width": 412, "height": 915}); pg.wait_for_timeout(900)
    pg.evaluate("() => { const el = document.querySelector('#evDetail'); if(el) el.scrollIntoView({block:'start'}); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => window.scrollBy(0, -72)")
    pg.wait_for_timeout(400)
    g4 = pg.evaluate(GEO)
    cells = [c for r in g4["rows"] for c in r["cells"]]
    chk("라이브 412 한 열(모두 같은 x)", len({c["x"] for c in cells}) == 1, [(c["k"], c["x"]) for c in cells])
    chk("라이브 412 위에서 아래로", all(cells[i]["y"] < cells[i + 1]["y"] for i in range(len(cells) - 1)),
        [(c["k"], c["y"]) for c in cells])
    chk("라이브 412 가로 넘침 0", g4["sw"] <= g4["cw"] + 1, (g4["sw"], g4["cw"]))
    pg.screenshot(path=str(DL / "classlog_v350r15_eval_1line_412.png"))
    chk("스크린샷 412", (DL / "classlog_v350r15_eval_1line_412.png").exists(), DL / "classlog_v350r15_eval_1line_412.png")
    pg.query_selector("#evDInfo").screenshot(path=str(DL / "classlog_v350r15_eval_1line_412_dinfo.png"))

    # 800 — 태블릿 세로
    pg.set_viewport_size({"width": 800, "height": 1280}); pg.wait_for_timeout(900)
    g8 = pg.evaluate(GEO)
    cells8 = [c for r in g8["rows"] for c in r["cells"]]
    chk("라이브 800 한 열", len({c["x"] for c in cells8}) == 1, [(c["k"], c["x"]) for c in cells8])
    chk("라이브 800 가로 넘침 0", g8["sw"] <= g8["cw"] + 1, (g8["sw"], g8["cw"]))
    pg.query_selector("#evDInfo").screenshot(path=str(DL / "classlog_v350r15_eval_1line_800_dinfo.png"))

    # 밤 모드
    pg.set_viewport_size({"width": 1368, "height": 855}); pg.wait_for_timeout(800)
    pg.click("#nightToggle"); pg.wait_for_timeout(1400)
    d = pg.evaluate("""() => {
      const el = document.querySelector('#evDInfo .di-row.r2 .di .k'), vv = document.querySelector('#evDInfo .di-row.r2 .di .v');
      let bg = null, n = el;
      while (n) { const c = getComputedStyle(n).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') { bg = c; break; } n = n.parentElement; }
      return {theme: document.documentElement.getAttribute('data-theme'), fg: getComputedStyle(el).color, v: getComputedStyle(vv).color, bg};
    }""")
    def lum(c):
        m = re.findall(r"[\d.]+", c); r, g_, bl = [float(x) / 255 for x in m[:3]]
        f = lambda u: (u / 12.92) if u <= 0.03928 else ((u + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g_) + 0.0722 * f(bl)
    def ratio(a, c):
        la, lb = lum(a), lum(c); hi, lo = max(la, lb), min(la, lb); return (hi + 0.05) / (lo + 0.05)
    chk("라이브 밤 모드", d["theme"] == "night", d["theme"])
    chk("라이브 밤 모드 라벨 대비 4.5:1+", ratio(d["fg"], d["bg"]) >= 4.5, round(ratio(d["fg"], d["bg"]), 2))
    chk("라이브 밤 모드 값 대비 4.5:1+", ratio(d["v"], d["bg"]) >= 4.5, round(ratio(d["v"], d["bg"]), 2))
    gn = pg.evaluate(GEO)
    chk("라이브 밤 모드도 두 줄", len(gn["rows"]) == 2 and len(gn["rows"][1]["cells"]) == 3, [[c["k"] for c in r["cells"]] for r in gn["rows"]])
    pg.screenshot(path=str(DL / "classlog_v350r15_eval_1line_1368_night.png"))

    chk("라이브 콘솔 오류 0", not errs, errs[:4])
    b.close()

print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
