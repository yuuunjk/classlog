#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 라이브(yuuunjk.github.io/classlog) 검증.
① 새 판이 올라왔는지 기다렸다가 ② 단원·수행 배지 색을 재고 캡처하고
③ 라이브 앱에서 영구 보관본(.html)을 실제로 내려받아 A4 인쇄 모드로 굽습니다.
"""
import json, pathlib, time, urllib.request
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "live"
DL = pathlib.Path("/workspace/downloads")
URL = "https://yuuunjk.github.io/classlog/"
DB = pathlib.Path("/workspace/work/classlog-print-mock/db.json")


def wait_live(needle, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(URL + "sw.js?" + str(int(time.time())), timeout=20) as r:
                body = r.read().decode("utf-8", "replace")
            if needle in body:
                print("live sw.js 에 %s 확인 (%.0fs)" % (needle, time.time() - t0))
                return True
        except Exception as e:
            print("  ...", e)
        time.sleep(15)
    return False


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DL.mkdir(exist_ok=True)
    if not wait_live("classlog-v3.5.0-r11"):
        print("!! 라이브에 r11 이 아직 없습니다")
        return 1
    db = DB.read_text(encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2,
                            locale="ko-KR", timezone_id="Asia/Seoul", service_workers="block",
                            accept_downloads=True)
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(db))
        pg.goto(URL + "?v=r11live", wait_until="load")
        pg.wait_for_timeout(2600)
        print("버전 칩:", pg.eval_on_selector_all(".hd-chip", "els=>els.map(e=>e.textContent.trim())"))
        print("캐시:", pg.evaluate("async () => { const ks = await caches.keys(); return ks; }"))
        # 앱 잠금이 있으면 풀기
        for k in "1234":
            sel = '#appLockKeypad [data-key="%s"]' % k
            if pg.query_selector(sel) and pg.is_visible(sel):
                pg.click(sel); pg.wait_for_timeout(60)
        pg.wait_for_timeout(600)
        pg.click('[data-view="eval"]')
        pg.wait_for_timeout(1100)
        pg.click("#evSemSeg [data-sem='2']")
        pg.wait_for_timeout(800)

        info = pg.evaluate("""() => {
          const g = s => { const e=document.querySelector(s); if(!e) return null; const c=getComputedStyle(e);
            return {tx:e.textContent.trim(), bg:c.backgroundColor, fg:c.color, rad:c.borderTopLeftRadius}; };
          return {unit:g('.ev-srow .ev-bdg.unit'), perf:g('.ev-srow .ev-bdg.perf'), big:g('#evBadge')};
        }""")
        print("배지(라이브):", json.dumps(info, ensure_ascii=False))
        pg.mouse.move(690, 130); pg.wait_for_timeout(300)
        pg.screenshot(path=str(DL / "classlog_v350r11_eval_badges_1368.png"))
        print("저장:", DL / "classlog_v350r11_eval_badges_1368.png")

        # 밤 모드도 확인
        pg.click("#nightToggle"); pg.wait_for_timeout(1300)
        ni = pg.evaluate("""() => { const g = s => { const e=document.querySelector(s); if(!e) return null; const c=getComputedStyle(e);
            return {bg:c.backgroundColor, fg:c.color}; }; return {unit:g('.ev-srow .ev-bdg.unit'), perf:g('.ev-srow .ev-bdg.perf')}; }""")
        print("배지(라이브·밤):", json.dumps(ni, ensure_ascii=False))
        pg.screenshot(path=str(DL / "classlog_v350r11_eval_badges_night_1368.png"))
        pg.click("#nightToggle"); pg.wait_for_timeout(1000)

        # 라이브 앱에서 보관본(.html) 내려받기 (설정은 창(모달)으로 열립니다)
        if pg.query_selector("#settingsBtn"):
            pg.click("#settingsBtn")
            pg.wait_for_timeout(700)
        else:
            pg.click('[data-view="settings"]')
        pg.wait_for_timeout(400)
        with pg.expect_download(timeout=60000) as dl:
            pg.evaluate("() => document.getElementById('stArchiveHtml').click()")
        arch = OUT / "live_archive.html"
        dl.value.save_as(str(arch))
        print("보관본 저장:", arch, arch.stat().st_size)
        print("errors:", errs[:5])
        ctx.close()

        # 보관본을 A4 인쇄 모드로
        ctx2 = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul")
        pg2 = ctx2.new_page()
        aerrs = []
        pg2.on("pageerror", lambda e: aerrs.append(str(e)))
        pg2.goto(arch.as_uri(), wait_until="load")
        pg2.wait_for_timeout(800)
        pg2.click('.tab[data-tab="eval"]')
        pg2.wait_for_timeout(500)
        pg2.emulate_media(media="print")
        pdf = DL / "classlog_v350r11_html_print_a4.pdf"
        pg2.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        d = pymupdf.open(str(pdf))
        print("보관본 인쇄 쪽수:", len(d))
        page = d[0]
        zoom = 1123 / page.rect.height
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        out_png = DL / "classlog_v350r11_html_print_a4.png"
        pix.save(str(out_png))
        print("저장:", out_png, pix.width, pix.height)
        print("오류(보관본):", aerrs[:4])
        d.close()
        ctx2.close()
        b.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
