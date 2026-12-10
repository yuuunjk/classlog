"""r10 — 평가 탭 오른쪽 상세 구역 통째로 스크롤 (로컬 파일, 1368×855 태블릿 가로)"""
import json, sys
sys.path.insert(0, "/workspace/work/classlog-repo/work/r9")
import seed
from playwright.sync_api import sync_playwright

# 로컬 서버(이 스크립트를 부른 쪽에서 띄움) — 기본 8123
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8123/index.html"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/classlog-repo/work/r10/out"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2)
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(seed.db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1500)
    # 잠금 풀기 (비번 1234)
    for k in "1234":
        sel = f'#appLockKeypad [data-key="{k}"]'
        if pg.query_selector(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('.tab[data-view="eval"]')
    pg.wait_for_timeout(700)
    # 2학기 · 단원평가 · 국어(ex11) 고르기 : 목록에서 첫 카드
    pg.click('#evSemSeg [data-sem="2"]')
    pg.wait_for_timeout(400)
    cards = pg.query_selector_all('#evCards .ev-card')
    print("cards:", len(cards))
    for c in cards:
        t = c.inner_text()
        if "근거를" in t:
            c.click(); break
    pg.wait_for_timeout(800)

    info = pg.evaluate("""() => {
      const q = s => document.querySelector(s);
      const main = q('#view-eval .ev-main');
      const det = q('#evDetail');
      const rost = q('#evRost');
      const r = e => e ? e.getBoundingClientRect() : null;
      const cs = e => e ? getComputedStyle(e) : null;
      return {
        docScroll: document.documentElement.scrollHeight - window.innerHeight,
        viewH: q('#view-eval').getBoundingClientRect().height,
        mainH: r(main).height, mainScrollH: main.scrollHeight, mainOverflow: cs(main).overflowY,
        detH: r(det).height, rostH: r(rost).height,
        rostOverflow: cs(rost).overflowY,
        toolbarBottom: r(q('.ev-toolbar')).bottom,
        listBottom: r(q('.ev-list')).bottom,
        rows: document.querySelectorAll('#evRost .ev-row').length,
        lastRow: (()=>{const a=[...document.querySelectorAll('#evRost .ev-row')];const l=a[a.length-1];return l?{t:l.innerText.trim().split('\\n')[0], b:l.getBoundingClientRect().bottom}:null})()
      };
    }""")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    pg.screenshot(path=f"{OUT}/local_top_1368.png")

    # 오른쪽 구역을 맨 아래까지 내리기
    pg.evaluate("""() => { const m=document.querySelector('#view-eval .ev-main'); m.scrollTop = m.scrollHeight; }""")
    pg.wait_for_timeout(500)
    info2 = pg.evaluate("""() => {
      const q = s => document.querySelector(s);
      const m = q('#view-eval .ev-main'); const r = e => e.getBoundingClientRect();
      const rows=[...document.querySelectorAll('#evRost .ev-row')]; const l=rows[rows.length-1];
      return {scrollTop: m.scrollTop, maxScroll: m.scrollHeight - m.clientHeight,
              lastRowBottom: r(l).bottom, mainBottom: r(m).bottom,
              lastRowVisible: r(l).top < r(m).bottom,
              docScroll: document.documentElement.scrollHeight - window.innerHeight,
              toolbarTop: r(q('.ev-toolbar')).top, pageY: window.pageYOffset};
    }""")
    print("BOTTOM:", json.dumps(info2, ensure_ascii=False))
    pg.screenshot(path=f"{OUT}/local_bot_1368.png")
    print("errors:", errs[:6])
    b.close()
