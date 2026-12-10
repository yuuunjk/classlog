#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r11 — 로컬 앱에서 표본 기록(27명·18평가)을 넣고 '영구 보관본(.html)'을 실제 내보내기로 받습니다."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent            # work/classlog-repo
DB = pathlib.Path("/workspace/work/classlog-print-mock/db.json")
OUT = HERE / "out"


def serve(directory):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    db = DB.read_text(encoding="utf-8")
    httpd = serve(REPO)
    port = httpd.server_address[1]
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
        ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                            timezone_id="Asia/Seoul", accept_downloads=True)
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        pg.add_init_script("try{ localStorage.setItem('classlog.v2', %s); }catch(e){}" % json.dumps(db))
        pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
        pg.wait_for_timeout(1500)
        pg.evaluate("() => { const b = document.querySelector('[data-view=\"settings\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        with pg.expect_download(timeout=40000) as dl:
            pg.evaluate("() => document.getElementById('stArchiveHtml').click()")
        dest = OUT / "archive.html"
        dl.value.save_as(str(dest))
        print("saved", dest, dest.stat().st_size)
        print("errs", errs[:6])
        b.close()


if __name__ == "__main__":
    main()
