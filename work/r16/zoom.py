#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16 — 정보 줄 확대 + 단원·평가 방법 시작선에 세로 점선을 그려 비교용 파일로 저장"""
import json, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE.parent / "r14" / "out" / "testdb.json"
DL = pathlib.Path("/workspace/downloads")
TMP = HERE / "out" / "zoom_raw.png"
LIVE = "https://yuuunjk.github.io/classlog/"

PICK = """(id) => { for (let i=0;i<6;i++){
    const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
    if(h){h.click();return true;}
    const s=[...document.querySelectorAll('#evCards [data-evg]')].filter(h=>h.getAttribute('aria-expanded')==='false');
    if(!s.length) break; s[0].click(); }
  const h=[...document.querySelectorAll('#evCards [data-evc]')].find(x=>x.dataset.evc===id);
  if(h){h.click();return true;} return false; }"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2)
    pg = ctx.new_page()
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % DB.read_text(encoding="utf-8"))
    pg.goto(LIVE + "?cb=zoom16", wait_until="load"); pg.wait_for_timeout(4200)
    for k in "1004":
        sel = '#appLockKeypad [data-key="%s"]' % k
        if pg.query_selector(sel) and pg.is_visible(sel):
            pg.click(sel); pg.wait_for_timeout(80)
    pg.wait_for_timeout(900)
    pg.click('[data-view="eval"]'); pg.wait_for_timeout(900)
    pg.click('#evSemSeg [data-sem="1"]'); pg.wait_for_timeout(600)
    pg.evaluate(PICK, "e102"); pg.wait_for_timeout(700)
    geo = pg.evaluate("""() => { const c = document.querySelector('#evDInfo'); const cr = c.getBoundingClientRect();
      const r1 = [...c.querySelectorAll('.di-row.r1 .di')][1].getBoundingClientRect();
      const r2 = [...c.querySelectorAll('.di-row.r2 .di')].find(d => d.querySelector('.k').textContent === '평가 방법').getBoundingClientRect();
      return {left: cr.left, w: cr.width, h: cr.height, k1: r1.left - cr.left, k2: r2.left - cr.left}; }""")
    pg.query_selector("#evDInfo").screenshot(path=str(TMP))
    b.close()

S = 2  # device_scale_factor
im = Image.open(TMP).convert("RGBA")
W, H = im.size
canvas = Image.new("RGBA", (W, H + 14 * S), (255, 253, 246, 255))
canvas.paste(im, (0, 7 * S))
d = ImageDraw.Draw(canvas)
x = int(round(geo["k1"] * S))
for y in range(0, canvas.size[1], 10):
    d.line([(x, y), (x, min(y + 5, canvas.size[1]))], fill=(214, 120, 60, 255), width=2)
# 라벨 위치 표시
d.text((x + 4, 0), "단원 = 평가 방법", fill=(214, 120, 60, 255))
out = DL / "classlog_v350r16_eval_align_zoom.png"
canvas.convert("RGB").save(out, quality=95)
print("x", geo, "->", out, canvas.size)
