"""라이브 앱 — 평가 목록 ✓ 완료 배지 색 (1368×855 태블릿 가로)"""
import json, sys
sys.path.insert(0, "/workspace/work/classlog-repo/work/r9")
import seed
from playwright.sync_api import sync_playwright

URL = "https://yuuunjk.github.io/classlog/"
DL = "/workspace/downloads"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2)
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(seed.db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(2200)
    print("chips:", pg.eval_on_selector_all(".hd-chip", "els=>els.map(e=>e.textContent.trim())"))
    for k in "1004":
        pg.click(f'#appLockKeypad [data-key="{k}"]')
        pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('.tab[data-view="eval"]')
    pg.wait_for_timeout(900)
    bd = pg.query_selector_all(".ev-st-bdg.done")
    print("done badges:", len(bd))
    if bd:
        print("color:", pg.evaluate("e=>{const c=getComputedStyle(e);return [c.backgroundColor,c.color,c.borderColor].join(' | ')}", bd[0]))
    pg.screenshot(path=f"{DL}/classlog_v350r9_eval_badge_1368.png")
    el = pg.query_selector("#evCards")
    if el:
        el.screenshot(path="/workspace/work/classlog-repo/work/r9/out/live_eval_list.png")
    print("errors:", errs[:5])
    b.close()
