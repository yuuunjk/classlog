"""r10 — 라이브 검증: 오른쪽 상세 구역 통째로 스크롤 + 고른 평가 강조 (1368×855)"""
import json, sys
sys.path.insert(0, "/workspace/work/classlog-repo/work/r9")
import seed
from playwright.sync_api import sync_playwright

URL = "https://yuuunjk.github.io/classlog/"
DL = "/workspace/downloads"
OUT = "/workspace/work/classlog-repo/work/r10/out"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    # 서비스워커가 옛 판을 물고 오지 않게 새 판을 그대로 네트워크에서 받습니다
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2, service_workers="block")
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(seed.db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(URL + "?v=r10", wait_until="load")
    pg.wait_for_timeout(2500)
    print("version chips:", pg.eval_on_selector_all(".hd-chip", "els=>els.map(e=>e.textContent.trim())"))
    for k in "1234":
        sel = f'#appLockKeypad [data-key="{k}"]'
        if pg.query_selector(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('.tab[data-view="eval"]')
    pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="2"]')
    pg.wait_for_timeout(500)
    for r in pg.query_selector_all('#evCards [data-evc]'):
        if "근거를" in r.inner_text():
            r.click(); break
    pg.wait_for_timeout(900)
    pg.mouse.move(700, 150)   # 고른 카드에 마우스가 올라간(호버) 채 찍히지 않게 비켜 두기
    pg.wait_for_timeout(300)

    top = pg.evaluate("""() => {
      const q=s=>document.querySelector(s), r=e=>e.getBoundingClientRect();
      const m=q('#view-eval .ev-main'), on=q('#evCards [data-evc].on');
      const cs=on?getComputedStyle(on):null;
      return {pageY:window.pageYOffset, docScroll:document.documentElement.scrollHeight-window.innerHeight,
              mainScroll:m.scrollHeight-m.clientHeight, mainOverflow:getComputedStyle(m).overflowY,
              toolbarTop:r(q('.ev-toolbar')).top, listTop:r(q('.ev-list')).top,
              rows:document.querySelectorAll('#evRost .ev-row').length,
              selText:on?on.innerText.split('\\n')[1]:null,
              selStyle:cs?{bg:cs.backgroundColor,border:cs.borderColor,bl:cs.borderLeftWidth,blc:cs.borderLeftColor}:null,
              chip:(document.querySelector('.hd-chip.blue')||{}).textContent};
    }""")
    print("TOP:", json.dumps(top, ensure_ascii=False))
    pg.screenshot(path=f"{DL}/classlog_v350r10_eval_right_scroll_top_1368.png")

    # 오른쪽 구역을 맨 아래까지 (마우스 휠로 실제 스크롤)
    pg.mouse.move(1180, 620)
    pg.mouse.wheel(0, 3000)
    pg.wait_for_timeout(500)
    pg.evaluate("()=>{const m=document.querySelector('#view-eval .ev-main');m.scrollTop=m.scrollHeight;}")
    pg.wait_for_timeout(500)
    bot = pg.evaluate("""() => {
      const q=s=>document.querySelector(s), r=e=>e.getBoundingClientRect();
      const m=q('#view-eval .ev-main'); const rows=[...document.querySelectorAll('#evRost .ev-row')];
      const last=rows[rows.length-1];
      return {pageY:window.pageYOffset, docScroll:document.documentElement.scrollHeight-window.innerHeight,
              scrollTop:m.scrollTop, maxScroll:m.scrollHeight-m.clientHeight,
              toolbarTop:r(q('.ev-toolbar')).top, listTop:r(q('.ev-list')).top,
              lastRowText:last.innerText.trim().split('\\n')[0], lastRowBottom:r(last).bottom,
              cardBottom:r(m).bottom, lastVisible:r(last).bottom <= r(m).bottom + 1};
    }""")
    print("BOTTOM:", json.dumps(bot, ensure_ascii=False))
    pg.screenshot(path=f"{DL}/classlog_v350r10_eval_right_scroll_bot_1368.png")
    # 고른 카드 확대컷(확인용)
    on = pg.query_selector('#evCards [data-evc].on')
    if on:
        on.screenshot(path=f"{OUT}/live_sel_card.png")
    print("errors:", errs[:6])
    b.close()
