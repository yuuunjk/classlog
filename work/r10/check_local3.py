"""r10 — 밤 모드·폰 세로·1280×800에서 확인"""
import json, sys, copy
sys.path.insert(0, "/workspace/work/classlog-repo/work/r9")
import seed
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8123/index.html"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/classlog-repo/work/r10/out"

def run(pw, w, h, night, tag, click_eval=True):
    db = copy.deepcopy(seed.db)
    db["settings"]["nightMode"] = night
    if night:
        db["settings"]["theme"] = "yellow"
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2)
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1400)
    for k in "1234":
        sel = f'#appLockKeypad [data-key="{k}"]'
        if pg.query_selector(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(800)
    pg.click('.tab[data-view="eval"]')
    pg.wait_for_timeout(600)
    if click_eval:
        pg.click('#evSemSeg [data-sem="2"]')
        pg.wait_for_timeout(400)
        for r in pg.query_selector_all('#evCards [data-evc]'):
            if "근거를" in r.inner_text():
                r.click(); break
        pg.wait_for_timeout(700)
    d = pg.evaluate("""() => {
      const q=s=>document.querySelector(s), r=e=>e.getBoundingClientRect();
      const m=q('#view-eval .ev-main'), on=q('#evCards [data-evc].on');
      const cs=on?getComputedStyle(on):null;
      return {docScroll:document.documentElement.scrollHeight-window.innerHeight,
              mainScroll:m?m.scrollHeight-m.clientHeight:null, mainOverflow:m?getComputedStyle(m).overflowY:null,
              onStyle: cs?{bg:cs.backgroundColor,border:cs.borderColor,bl:cs.borderLeftWidth,bc:cs.borderLeftColor,sh:cs.boxShadow}:null,
              toolbarTop:m?r(q('.ev-toolbar')).top:0};
    }""")
    print(tag, json.dumps(d, ensure_ascii=False))
    pg.screenshot(path=f"{OUT}/{tag}.png")
    print(tag, "errors:", errs[:4])
    b.close()

with sync_playwright() as pw:
    run(pw, 1368, 855, True, "local_night_1368")
    run(pw, 1280, 800, False, "local_1280")
    run(pw, 800, 1280, False, "local_portrait_800")
    run(pw, 412, 915, False, "local_phone_412")
