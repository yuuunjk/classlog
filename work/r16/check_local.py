#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16 — 로컬 점검: 단원↔평가 방법 세로 0px 정렬 · 스택 유지 · 밤 모드 · 긴 값 · 넘침"""
import json, pathlib, threading, time, http.server, socketserver, functools, sys, re
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8753
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)

db = json.loads(DB.read_text(encoding="utf-8"))
# 긴 값 스트레스용 평가 하나 추가 (긴 평가 영역 · 긴 평가 방법)
db.setdefault("evals", []).append({
    "id": "e900", "sem": 1, "type": "perf", "subject": "국어", "title": "긴 값 정렬 점검용 평가 — 6단원 비와 비율로 비교하기",
    "date": "2026-12-15", "area": "말하기·듣기·쓰기·읽기 통합 영역", "method": "관찰 및 논술형 평가(서술형 3문항)",
    "content": "작품에서 인물의 마음을 찾아 자신의 경험과 관련 지어 설명하고, 그 까닭을 근거를 들어 서술하기",
    "step": "auto", "students": []})
dbtext = json.dumps(db, ensure_ascii=False)

ok, bad = [], []
def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else " FAIL ") + n + ((" — " + str(e)) if e else ""))

GEO = """() => {
  const c = document.querySelector('#evDInfo');
  if (!c) return null;
  const cells = [...c.querySelectorAll('.di')].map(el => {
    const r = el.getBoundingClientRect();
    const k = el.querySelector('.k'), v = el.querySelector('.v');
    const lh = parseFloat(getComputedStyle(v).lineHeight);
    const row = el.closest('.di-row');
    return {row: (row.className||'').trim(), n: row.dataset.n || null, k: k.textContent, v: v.textContent,
            x: +r.left.toFixed(2), vx: +v.getBoundingClientRect().left.toFixed(2),
            y: +r.top.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2),
            right: +r.right.toFixed(2), vr: +v.getBoundingClientRect().right.toFixed(2),
            lines: Math.round(r.height / lh), kx: +k.getBoundingClientRect().left.toFixed(2),
            kw: +k.getBoundingClientRect().width.toFixed(2)};
  });
  const cr = c.getBoundingClientRect();
  return {cont: {w: +cr.width.toFixed(2), l: +cr.left.toFixed(2), h: +cr.height.toFixed(2), r: +cr.right.toFixed(2)},
    cols: getComputedStyle(c).gridTemplateColumns, gap: getComputedStyle(c).gap,
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, cells};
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
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(dbtext))
    pg.goto("http://127.0.0.1:%d/index.html" % PORT, wait_until="load"); pg.wait_for_timeout(1600)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(600)

    def rows_of(g):
        r1 = [c for c in g["cells"] if c["row"].startswith("di-row r1")]
        r2 = [c for c in g["cells"] if c["row"].startswith("di-row r2")]
        return r1, r2

    # ---- 1) 넓은 화면: 영역+방법이 함께 있는 평가는 0px ----
    for w, h in ((1368, 855), (1180, 820), (1024, 768), (901, 700)):
        pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(700)
        for eid in ("e102", "e120", "e900"):
            chk_pick = pg.evaluate(PICK, eid); pg.wait_for_timeout(450)
            g = pg.evaluate(GEO)
            r1, r2 = rows_of(g)
            m = [c for c in r2 if c["k"] == "평가 방법"]
            t = r1[1]
            chk("%dx%d %s 두 줄" % (w, h, eid), len(r1) == 2 and len(r2) >= 2, [c["k"] for c in g["cells"]])
            chk("%dx%d %s 단원↔평가 방법 시작 0px" % (w, h, eid),
                bool(m) and abs(m[0]["x"] - t["x"]) < 0.5 and abs(m[0]["kx"] - t["kx"]) < 0.5
                and abs(m[0]["vx"] - t["vx"]) < 0.5,
                (t["x"], m[0]["x"] if m else None, t["vx"], m[0]["vx"] if m else None))
            chk("%dx%d %s 줄 오른쪽 끝까지" % (w, h, eid),
                abs(g["cells"][-1]["right"] - g["cont"]["r"]) <= 1, (g["cells"][-1]["right"], g["cont"]["r"]))
            chk("%dx%d %s 칸 겹침·넘침 없음" % (w, h, eid),
                all(c["vr"] <= c["right"] + 1 for c in r2) and g["sw"] <= g["cw"] + 1,
                [(c["k"], c["vr"], c["right"]) for c in r2])
            chk("%dx%d %s 첫 줄 한 높이" % (w, h, eid), len({round(c["y"], 1) for c in r2}) == 1,
                [(c["k"], c["y"]) for c in r2])

    # ---- 2) 영역 없는 평가: 자연스럽게 채움(구멍 없음) ----
    pg.set_viewport_size({"width": 1368, "height": 855}); pg.wait_for_timeout(700)
    for eid, want in (("e101", ["실시일", "단원", "평가 방법", "평가 내용"]),
                      ("e103", ["실시일", "단원", "평가 내용"]),
                      ("e100", ["실시일", "단원", "평가 영역", "평가 내용"])):
        pg.evaluate(PICK, eid); pg.wait_for_timeout(450)
        g = pg.evaluate(GEO); r1, r2 = rows_of(g)
        chk("1368 %s 구성 %s" % (eid, "/".join(want)), [c["k"] for c in g["cells"]] == want, [c["k"] for c in g["cells"]])
        chk("1368 %s 2줄이 왼쪽부터 빈틈 없이" % eid, abs(r2[0]["x"] - r1[0]["x"]) < 0.5 and
            all(abs(r2[i]["right"] + 18 - r2[i + 1]["x"]) < 0.6 for i in range(len(r2) - 1)),
            [(c["k"], c["x"], c["right"]) for c in r2])
        chk("1368 %s 줄 오른쪽 끝까지" % eid, abs(r2[-1]["right"] - g["cont"]["r"]) <= 1,
            (r2[-1]["right"], g["cont"]["r"]))

    # ---- 3) 세로(800·412): 한 열 스택 그대로 ----
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(450)
    for w, h in ((800, 1280), (412, 915)):
        pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(800)
        pg.evaluate("() => { const el = document.querySelector('#evDetail'); if(el) el.scrollIntoView({block:'start'}); }")
        pg.wait_for_timeout(300)
        g = pg.evaluate(GEO)
        cells = g["cells"]
        chk("%d 한 열(모두 같은 x)" % w, len({c["x"] for c in cells}) == 1, [(c["k"], c["x"]) for c in cells])
        chk("%d 위에서 아래로 순서" % w, [c["k"] for c in cells] == ["실시일", "단원", "평가 영역", "평가 방법", "평가 내용"],
            [c["k"] for c in cells])
        chk("%d 세로 간격 3px" % w, all(abs(cells[i + 1]["y"] - (cells[i]["y"] + cells[i]["h"]) - 3) < 0.8
                                        for i in range(len(cells) - 1)),
            [(c["k"], c["y"], c["h"]) for c in cells])
        chk("%d 가로 넘침 0" % w, g["sw"] <= g["cw"] + 1, (g["sw"], g["cw"]))
        pg.query_selector("#evDInfo").screenshot(path=str(OUT / ("align_%d_dinfo.png" % w)))

    # ---- 4) 밤 모드 ----
    pg.set_viewport_size({"width": 1368, "height": 855}); pg.wait_for_timeout(700)
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(400)
    pg.click("#nightToggle"); pg.wait_for_timeout(1400)
    g = pg.evaluate(GEO); r1, r2 = rows_of(g)
    m = [c for c in r2 if c["k"] == "평가 방법"]
    chk("밤 모드 단원↔평가 방법 0px", abs(m[0]["x"] - r1[1]["x"]) < 0.5 and abs(m[0]["vx"] - r1[1]["vx"]) < 0.5,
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
    chk("밤 모드 켜짐", d["theme"] == "night", d["theme"])
    chk("밤 모드 라벨 대비 4.5:1+", ratio(d["fg"], d["bg"]) >= 4.5, round(ratio(d["fg"], d["bg"]), 2))
    chk("밤 모드 값 대비 4.5:1+", ratio(d["v"], d["bg"]) >= 4.5, round(ratio(d["v"], d["bg"]), 2))
    pg.screenshot(path=str(OUT / "align_1368_night.png"))

    # ---- 5) 다른 탭 회귀(콘솔 오류 0) ----
    pg.click("#nightToggle"); pg.wait_for_timeout(900)
    for v in ("today", "week", "att", "stu", "rec", "con", "admin", "chk"):
        if pg.query_selector('[data-view="%s"]' % v):
            pg.click('[data-view="%s"]' % v); pg.wait_for_timeout(350)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(500)
    chk("탭 왕복 콘솔 오류 0", not errs, errs[:4])

    b.close()
srv.shutdown()
print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
