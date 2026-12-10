#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 여덟 탭을 각각 인쇄 모드로 굽고, 첫 쪽 PNG·쪽수를 남깁니다. (인쇄에서 가려지는 내용 점검용)"""
import pathlib
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
HTML = (HERE / "out" / "archive.html").resolve()
OUT = HERE / "out" / "tabs"
TABS = ["diary", "att", "stu", "rec", "coun", "eval", "work", "check"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.goto(HTML.as_uri(), wait_until="load")
        pg.wait_for_timeout(700)
        for t in TABS:
            pg.click('.tab[data-tab="%s"]' % t)
            pg.wait_for_timeout(350)
            pg.emulate_media(media="print")
            pdf = OUT / ("%s.pdf" % t)
            pg.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
            pg.emulate_media(media="screen")
            d = pymupdf.open(str(pdf))
            n = len(d)
            pix = d[0].get_pixmap(matrix=pymupdf.Matrix(794/595.28, 794/595.28), alpha=False)
            pix.save(str(OUT / ("%s_p1.png" % t)))
            # 인쇄에서 숨겨져야 할 것들이 실제로 숨었는지
            vis = pg.evaluate("""() => {
              const g=s=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect();
                return {d:getComputedStyle(e).display, v:getComputedStyle(e).visibility, w:Math.round(r.width)};};
              return {cov:g('.cov'), tabbar:g('.tabbar'), toolbar:g('.toolbar'), band:g('.pband'), foot:g('.pfoot')};
            }""")
            print("%-6s pages=%-2d band=%s %s" % (t, n, pg.evaluate("()=>document.getElementById('pTabName').textContent"), vis))
            d.close()
        print("errs", errs[:5])
        b.close()


main()
