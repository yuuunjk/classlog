#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 보관본(.html)을 실제 인쇄 모드로 A4 PDF/PNG 로 굽습니다. (탭·쪽 지정 가능)"""
import pathlib, sys
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent


def render(html, pdf, tab=None, width=1368, height=855):
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": width, "height": height}, locale="ko-KR", timezone_id="Asia/Seoul")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.goto(html.as_uri(), wait_until="load")
        pg.wait_for_timeout(700)
        if tab:
            pg.click('.tab[data-tab="%s"]' % tab)
            pg.wait_for_timeout(500)
        pg.emulate_media(media="print")
        pg.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        band = pg.evaluate("() => {const a=document.getElementById('pTabName'),b=document.getElementById('pfTabName'),c=document.getElementById('pWhen');"
                           "const cs=el=>el?getComputedStyle(el).display:null;"
                           "return {band:a?a.textContent:null, foot:b?b.textContent:null, when:c?c.textContent:null,"
                           "bandDisp:cs(document.querySelector('.pband')), footDisp:cs(document.querySelector('.pfoot'))};}")
        print("band:", band, "errs:", errs[:4])
        b.close()
    doc = pymupdf.open(str(pdf))
    print("pages", len(doc))
    return len(doc)


def pngs(pdf, prefix, pages=None, zoom=None):
    doc = pymupdf.open(str(pdf))
    out = []
    for i, page in enumerate(doc):
        if pages and (i + 1) not in pages:
            continue
        z = zoom or (794 / 595.28)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=False)
        f = prefix.with_name("%s_p%d.png" % (prefix.name, i + 1))
        pix.save(str(f))
        out.append((f, pix.width, pix.height))
    doc.close()
    return out


if __name__ == "__main__":
    html = pathlib.Path(sys.argv[1]).resolve()
    prefix = pathlib.Path(sys.argv[2]).resolve()
    tab = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
    pdf = prefix.with_suffix(".pdf")
    n = render(html, pdf, tab)
    for f, w, h in pngs(pdf, prefix):
        print(f, w, h)
