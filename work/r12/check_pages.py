#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 — 기록이 많아 A4 두 쪽이 될 때 쪽 나눔 확인 (카드가 반으로 잘리지 않는지)."""
import functools, http.server, json, pathlib, socketserver, threading, copy
from playwright.sync_api import sync_playwright
import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
BASE = OUT / "testdb.json"
UA_MOBILE = ("Mozilla/5.0 (Linux; Android 14; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/120.0.0.0 Safari/537.36")


def main():
    db = json.loads(BASE.read_text(encoding="utf-8"))
    # 학생 12 의 기록을 12건으로 늘려 두 쪽이 되게
    base = [r for r in db["counsel"] if r["no"] == 12]
    out = []
    for i in range(12):
        r = copy.deepcopy(base[i % len(base)])
        r["id"] = "cnx%02d" % i
        r["dateISO"] = "%d-%02d-%02d" % (2026 if i < 9 else 2025, (i % 9) + 3 if i < 9 else 12, (i % 20) + 1)
        out.append(r)
    db["counsel"] = [r for r in db["counsel"] if r["no"] != 12] + out
    (OUT / "testdb_many.json").write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR", "--font-render-hinting=none"])
            ctx = b.new_context(viewport={"width": 412, "height": 915}, locale="ko-KR",
                                timezone_id="Asia/Seoul", user_agent=UA_MOBILE)
            pg = ctx.new_page()
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(db, ensure_ascii=False)))
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1500)
            for k in "1004":
                sel = '#appLockKeypad [data-key="%s"]' % k
                if pg.query_selector(sel) and pg.is_visible(sel):
                    pg.click(sel); pg.wait_for_timeout(60)
            pg.wait_for_timeout(300)
            pg.click('[data-view="counsel"]'); pg.wait_for_timeout(400)
            pg.select_option("#counselStuSelect", "12"); pg.wait_for_timeout(300)
            pg.click("#counselStuBanner [data-cnsp]"); pg.wait_for_timeout(1300)
            with ctx.expect_page(timeout=8000) as pi:
                pg.click("#cnSpGo")
            doc = pi.value
            doc.wait_for_load_state("load"); doc.wait_for_timeout(900)
            print("cnt:", pg.text_content("#cnSpCnt"), "sub:", pg.text_content("#cnSpSub"),
                  "DB:", pg.evaluate("() => JSON.parse(localStorage.getItem('classlog.v2')).counsel.filter(r=>r.no===12).length"))
            print("기록 수:", doc.evaluate("() => document.querySelectorAll('.rec').length"),
                  "문서 높이px:", doc.evaluate("() => document.querySelector('.doc').scrollHeight"))
            pdf = doc.pdf(format="A4", print_background=True)
            (OUT / "consult_student_many.pdf").write_bytes(pdf)
            d = pymupdf.open(stream=pdf, filetype="pdf")
            print("쪽수:", d.page_count)
            for i, page in enumerate(d):
                blocks = [x for x in page.get_text("blocks") if x[4].strip()]
                first = blocks[0][4].strip().replace("\n", " ")[:40] if blocks else ""
                last = blocks[-1][4].strip().replace("\n", " ")[:34] if blocks else ""
                print("  %d쪽 첫줄: %s | 끝줄: %s" % (i + 1, first, last))
            okpages = all(any(ch.isdigit() for ch in (page.get_text("blocks")[0][4] if page.get_text("blocks") else "")) for page in d)
            print("모든 쪽이 숫자(날짜·차례)로 시작:", okpages)
            if d.page_count > 1:
                pix = d[1].get_pixmap(dpi=110)
                pix.save(str(OUT / "shot_consult_a4_p2.png"))
            ctx.close(); b.close()
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
