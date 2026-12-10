#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 — 평가가 많을 때(18개) 팝업이 안에서 스크롤되고 마지막 카드까지 닿는지."""
import functools, http.server, json, pathlib, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "out"
BASE = OUT / "testdb.json"


def main():
    db = json.loads(BASE.read_text(encoding="utf-8"))
    for e in db["evals"]:
        for no in (2, 6, 19):
            e.get("grades", {}).pop(str(no), None)
            e.get("scores", {}).pop(str(no), None)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
            ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR", timezone_id="Asia/Seoul")
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(db, ensure_ascii=False)))
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1500)
            for k in "1004":
                sel = '#appLockKeypad [data-key="%s"]' % k
                if pg.query_selector(sel) and pg.is_visible(sel):
                    pg.click(sel); pg.wait_for_timeout(60)
            pg.wait_for_timeout(300)
            pg.click('[data-view="eval"]'); pg.wait_for_timeout(600)
            pg.click("#evMissBtn"); pg.wait_for_timeout(600)
            info = pg.evaluate("""() => {const c=document.querySelector('#evMissModal .mcard');
               const l=document.querySelector('#evMissList');
               return {cards: document.querySelectorAll('#evMissList .ev-pcard').length,
                       cardH: Math.round(c.getBoundingClientRect().height), vh: window.innerHeight,
                       scrollable: l.scrollHeight > l.clientHeight + 2,
                       listH: Math.round(l.clientHeight), contentH: l.scrollHeight};}""")
            print(info)
            pg.evaluate("() => {const l=document.querySelector('#evMissList'); l.scrollTop = l.scrollHeight;}")
            pg.wait_for_timeout(400)
            last = pg.evaluate("""() => {const cards=[...document.querySelectorAll('#evMissList .ev-pcard')];
               const l=document.querySelector('#evMissList');
               const r=cards[cards.length-1].getBoundingClientRect(), lr=l.getBoundingClientRect();
               return {visible: r.bottom <= lr.bottom + 1 && r.top >= lr.top - 1, t: cards[cards.length-1].querySelector('.ttl').textContent};}""")
            print("마지막 카드:", last, "오류:", errs[:3])
            print("OK" if info["scrollable"] and last["visible"] and info["cardH"] <= info["vh"] else "확인 필요")
            pg.screenshot(path=str(OUT / "shot_eval_many_1368.png"))
            ctx.close(); b.close()
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
