#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r15 — 평가 정보 2줄 배치 로컬 검증
   · 1368: 1줄 실시일·단원 / 2줄 평가 영역·평가 방법·평가 내용 나란히
   · 영역·방법·내용 유무 조합에서 빈 칸 없이 채워지는지
   · 900 이하(800·412): 세로 1열로 쌓임 · 넘침 없음
   · 긴 평가 내용은 자기 칸 안에서만 줄바꿈
   · 밤 모드 대비 · 콘솔 오류 0 · 1024 폭 점검"""
import json, pathlib, threading, time, http.server, socketserver, functools, sys, re
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
DB = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PORT = 8743
ok, bad = [], []


def chk(n, c, e=""):
    (ok if c else bad).append(n)
    print(("  OK  " if c else "  FAIL") + " " + n + ((" — " + str(e)) if e else ""))


Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer):
    allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.4)
db = DB.read_text(encoding="utf-8")
URL = "http://127.0.0.1:%d/index.html" % PORT

GEO = """() => {
  const c = document.querySelector('#evDInfo');
  if(!c) return null;
  const cr = c.getBoundingClientRect();
  return { cont: {w: Math.round(cr.width), l: Math.round(cr.left), r: Math.round(cr.right), h: Math.round(cr.height)},
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
    rows: [...c.querySelectorAll('.di-row')].map(rw => {
      const rr = rw.getBoundingClientRect();
      return { cls: rw.className, n: rw.dataset.n || null, wide: rw.dataset.wide || null,
        w: Math.round(rr.width), l: Math.round(rr.left), r: Math.round(rr.right), h: Math.round(rr.height),
        cols: getComputedStyle(rw).gridTemplateColumns,
        cells: [...rw.children].map(el => { const r = el.getBoundingClientRect();
          const k = el.querySelector('.k'), v = el.querySelector('.v');
          const lh = parseFloat(getComputedStyle(v).lineHeight);
          return { k: k.textContent, v: v.textContent, x: Math.round(r.left), y: Math.round(r.top),
                   w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right),
                   kr: Math.round(k.getBoundingClientRect().right), vr: Math.round(v.getBoundingClientRect().right),
                   lines: Math.round(r.height / lh), vw: Math.round(v.getBoundingClientRect().width),
                   vh: Math.round(v.getBoundingClientRect().height)}; })};
    }) };
}"""

PICK = """(id) => { for (let i=0;i<6;i++){
    const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
    if(h){h.click();return true;}
    const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(x=>x.getAttribute('aria-expanded')==='false');
    if(!s.length) break; s[0].click(); }
  const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
  if(h){h.click();return true;} return false; }"""


def labels(row):
    return [c["k"] for c in row["cells"]]


with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
    pg.goto(URL, wait_until="load"); pg.wait_for_timeout(1600)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)

    def sem(s):
        pg.click('#evSemSeg [data-sem="%s"]' % s); pg.wait_for_timeout(450)

    def pick(eid):
        r = pg.evaluate(PICK, eid); pg.wait_for_timeout(650); return r

    def geo():
        return pg.evaluate(GEO)

    # ── 1368: 2줄 배치 ─────────────────────────────────────────────
    sem("1"); chk("e102 카드 선택", pick("e102"))
    g = geo()
    chk("1368 정보 줄은 2줄(줄 묶음 2개)", len(g["rows"]) == 2, [r["cls"] for r in g["rows"]])
    r1, r2 = g["rows"]
    chk("1368 1줄 = 실시일·단원", labels(r1) == ["실시일", "단원"], labels(r1))
    chk("1368 2줄 = 평가 영역·평가 방법·평가 내용", labels(r2) == ["평가 영역", "평가 방법", "평가 내용"], labels(r2))
    chk("1368 2줄 세 칸 같은 높이(한 줄씩)", len({c["y"] for c in r2["cells"]}) == 1 and all(c["lines"] == 1 for c in r2["cells"]),
        [(c["k"], c["y"], c["lines"]) for c in r2["cells"]])
    chk("1368 2줄 칸이 줄 오른쪽 끝까지 참", abs(r2["cells"][-1]["right"] - r2["r"]) <= 1, (r2["cells"][-1]["right"], r2["r"]))
    chk("1368 칸 사이 겹침 없음", all(r2["cells"][i]["right"] <= r2["cells"][i + 1]["x"] for i in range(len(r2["cells"]) - 1)),
        [(c["x"], c["right"]) for c in r2["cells"]])
    chk("1368 평가 내용 칸이 가장 넓음", r2["cells"][2]["w"] > r2["cells"][0]["w"] and r2["cells"][2]["w"] > r2["cells"][1]["w"],
        [c["w"] for c in r2["cells"]])
    chk("1368 라벨·값이 칸 안에 들어감", all(c["vr"] <= c["right"] + 1 and c["kr"] <= c["right"] + 1 for c in r2["cells"]),
        [(c["k"], c["vr"], c["right"]) for c in r2["cells"]])
    chk("1368 가로 넘침 0", g["sw"] <= g["cw"] + 1, (g["sw"], g["cw"]))
    chk("1368 두 줄 높이 45px 이하", g["cont"]["h"] <= 45, g["cont"]["h"])

    # ── 조합별 빈 칸 없음 ─────────────────────────────────────────
    def filled(tag, eid, semv, want):
        sem(semv)
        chk(tag + " 카드 선택", pick(eid))
        g = geo(); rows = g["rows"]
        chk(tag + " 1줄 고정(실시일·단원)", labels(rows[0]) == ["실시일", "단원"], labels(rows[0]))
        got = labels(rows[1]) if len(rows) > 1 else []
        chk(tag + " 2줄 " + "/".join(want), got == want, got)
        if len(rows) > 1:
            r = rows[1]
            chk(tag + " 2줄 오른쪽까지 참(빈 칸 없음)", abs(r["cells"][-1]["right"] - r["r"]) <= 1, (r["cells"][-1]["right"], r["r"]))
            chk(tag + " 2줄 같은 높이", len({c["y"] for c in r["cells"]}) == 1, [(c["k"], c["y"]) for c in r["cells"]])
            chk(tag + " 2줄 값 칸 안에", all(c["vr"] <= c["right"] + 1 for c in r["cells"]), [(c["k"], c["vr"], c["right"]) for c in r["cells"]])
        return g

    filled("e100(영역+내용)", "e100", "1", ["평가 영역", "평가 내용"])
    filled("e101(방법+내용)", "e101", "1", ["평가 방법", "평가 내용"])
    filled("e103(내용만)", "e103", "1", ["평가 내용"])
    filled("e120(영역+방법)", "e120", "2", ["평가 영역", "평가 방법"])
    filled("e121(내용만)", "e121", "2", ["평가 내용"])

    # ── 긴 평가 내용: 자기 칸 안에서만 줄바꿈 ────────────────────
    sem("1"); pick("e102")
    long_txt = "작품을 읽고 인물의 마음을 파악한 뒤 자신의 경험과 관련 지어 글과 그림으로 표현하기"
    pg.evaluate("""(t) => { const v = document.querySelector('#evDInfo .di-row.r2 .di:last-child .v'); v.textContent = t; }""", long_txt)
    pg.wait_for_timeout(300)
    g = geo(); r2 = g["rows"][1]
    chk("긴 내용이 내용 칸 안에서 줄바꿈(2줄 이상)", r2["cells"][2]["lines"] >= 2, r2["cells"][2]["lines"])
    chk("긴 내용이어도 영역·방법 칸은 1줄", r2["cells"][0]["lines"] == 1 and r2["cells"][1]["lines"] == 1,
        [r2["cells"][0]["lines"], r2["cells"][1]["lines"]])
    chk("긴 내용 칸 오른쪽 넘침 없음", r2["cells"][2]["vr"] <= r2["cells"][2]["right"] + 1,
        (r2["cells"][2]["vr"], r2["cells"][2]["right"]))
    chk("긴 내용이어도 가로 넘침 0", g["sw"] <= g["cw"] + 1, (g["sw"], g["cw"]))
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "local_long_1368.png"))

    # ── 좁은 화면: 900 이하 세로 1열 ─────────────────────────────
    sem("1"); pick("e102"); pg.wait_for_timeout(300)
    for w, h, tag in ((1024, 768, "1024×768"), (800, 1280, "800×1280"), (412, 915, "412×915")):
        pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(800)
        g = geo()
        chk(tag + " 가로 넘침 0", g["sw"] <= g["cw"] + 1, (g["sw"], g["cw"]))
        if w <= 900:
            allcells = [c for r in g["rows"] for c in r["cells"]]
            chk(tag + " 칸이 한 열로 쌓임(모두 같은 x)", len({c["x"] for c in allcells}) == 1, [(c["k"], c["x"]) for c in allcells])
            chk(tag + " 칸이 위에서 아래로 차례", all(allcells[i]["y"] < allcells[i + 1]["y"] for i in range(len(allcells) - 1)),
                [(c["k"], c["y"]) for c in allcells])
            chk(tag + " 칸 폭이 정보 줄 폭과 같음", all(abs(c["w"] - g["cont"]["w"]) <= 1 for c in allcells),
                [(c["w"], g["cont"]["w"]) for c in allcells])
            chk(tag + " 값이 줄 오른쪽 넘지 않음", all(c["vr"] <= g["cont"]["r"] + 1 for c in allcells),
                [(c["k"], c["vr"], g["cont"]["r"]) for c in allcells])
        else:
            chk(tag + " 2줄 유지(영역·방법·내용 한 줄)", len(g["rows"]) == 2 and len(g["rows"][1]["cells"]) == 3,
                [labels(r) for r in g["rows"]])
        if w == 412:
            pg.query_selector("#evDInfo").screenshot(path=str(OUT / "local_412_dinfo.png"))
        if w == 800:
            pg.query_selector("#evDInfo").screenshot(path=str(OUT / "local_800_dinfo.png"))

    # ── 밤 모드 대비 ─────────────────────────────────────────────
    pg.set_viewport_size({"width": 1368, "height": 855}); pg.wait_for_timeout(700)
    pg.click("#nightToggle"); pg.wait_for_timeout(1300)
    d = pg.evaluate("""() => {
      const el = document.querySelector('#evDInfo .di-row.r2 .di .k');
      const vv = document.querySelector('#evDInfo .di-row.r2 .di .v');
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
    chk("밤 모드로 바뀜", d["theme"] == "night", d["theme"])
    chk("밤 모드 라벨 대비 4.5:1+", ratio(d["fg"], d["bg"]) >= 4.5, (d, round(ratio(d["fg"], d["bg"]), 2)))
    chk("밤 모드 값 대비 4.5:1+", ratio(d["v"], d["bg"]) >= 4.5, (d["v"], d["bg"], round(ratio(d["v"], d["bg"]), 2)))
    g = geo()
    chk("밤 모드도 2줄 유지", len(g["rows"]) == 2 and len(g["rows"][1]["cells"]) == 3, [labels(r) for r in g["rows"]])
    pg.query_selector("#evDInfo").screenshot(path=str(OUT / "local_night_1368.png"))
    pg.click("#nightToggle"); pg.wait_for_timeout(1200)

    chk("콘솔 오류 0", not errs, errs[:4])
    b.close()

srv.shutdown()
print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
