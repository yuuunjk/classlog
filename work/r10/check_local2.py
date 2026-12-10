"""r10 — 스크롤 후에도 머리말·도구 줄·왼쪽 목록이 그 자리인지 확인 + 선택 카드 대비 확인"""
import json, sys
sys.path.insert(0, "/workspace/work/classlog-repo/work/r9")
import seed
from playwright.sync_api import sync_playwright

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
    for k in "1234":
        sel = f'#appLockKeypad [data-key="{k}"]'
        if pg.query_selector(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('.tab[data-view="eval"]')
    pg.wait_for_timeout(700)
    pg.click('#evSemSeg [data-sem="2"]')
    pg.wait_for_timeout(500)
    rows = pg.query_selector_all('#evCards [data-evc]')
    print("rows in list:", len(rows))
    for r in rows:
        if "근거를" in r.inner_text():
            r.click(); break
    pg.wait_for_timeout(800)
    sel_card = pg.query_selector('#evCards [data-evc].on')
    print("selected card:", sel_card.inner_text().replace("\n", " | ") if sel_card else None)
    pg.screenshot(path=f"{OUT}/local_top2_1368.png")

    def snap(tag):
        d = pg.evaluate("""() => {
          const q=s=>document.querySelector(s), r=e=>e.getBoundingClientRect();
          const m=q('#view-eval .ev-main');
          return {pageY:window.pageYOffset, docScroll:document.documentElement.scrollHeight-window.innerHeight,
                  headerTop:r(q('#appHeader')||q('.brand')||document.body.firstElementChild).top,
                  brandText: (document.querySelector('.brand h1')||{}).textContent,
                  brandRect: (document.querySelector('.brand h1')?r(document.querySelector('.brand h1')):null),
                  toolbar:r(q('.ev-toolbar')).top, list:r(q('.ev-list')).top,
                  mainScrollTop:m.scrollTop, mainMax:m.scrollHeight-m.clientHeight,
                  railTop:r(q('#rail')).top};
        }""")
        print(tag, json.dumps(d, ensure_ascii=False))

    snap("TOP   ")
    pg.mouse.move(1140, 500)
    pg.mouse.wheel(0, 2000)
    pg.wait_for_timeout(600)
    snap("WHEEL ")
    pg.screenshot(path=f"{OUT}/local_bot2_1368.png")
    # 맨 아래
    pg.evaluate("()=>{const m=document.querySelector('#view-eval .ev-main');m.scrollTop=m.scrollHeight;}")
    pg.wait_for_timeout(400)
    snap("BOTTOM")
    pg.screenshot(path=f"{OUT}/local_bot3_1368.png")
    print("errors:", errs[:6])
    b.close()
