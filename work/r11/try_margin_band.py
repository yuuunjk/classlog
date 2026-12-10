#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 머리띠/바닥글을 A4 여백 안으로 넣는 방식 시험(쪽마다 되풀이 + 본문을 가리지 않는지)."""
import pathlib, sys
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
HTML = (HERE / "out" / "archive.html").resolve()
CSS = sys.argv[1] if len(sys.argv) > 1 else ""
OUT = HERE / "out" / "margin_test"

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul")
        pg = ctx.new_page()
        pg.goto(HTML.as_uri(), wait_until="load")
        pg.wait_for_timeout(600)
        pg.click('.tab[data-tab="eval"]')
        pg.wait_for_timeout(400)
        if CSS:
            pg.add_style_tag(content=CSS)
        pg.emulate_media(media="print")
        pdf = OUT.with_suffix(".pdf")
        pg.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        b.close()
    d = pymupdf.open(str(pdf))
    print("pages", len(d))
    for i in range(min(3, len(d))):
        pix = d[i].get_pixmap(matrix=pymupdf.Matrix(794/595.28, 794/595.28), alpha=False)
        pix.save(str(OUT.with_name(OUT.name + "_p%d.png" % (i+1))))
    for i in range(min(2, len(d))):
        t = d[i].get_text().strip().split("\n")
        print("page", i+1, "HEAD:", " | ".join(t[:3]))

main()
