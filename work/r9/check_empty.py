"""빈 기록(출결 0·평가 0)에서도 보관본이 열리고 탭이 눌리는지"""
import json, os, sys, threading, functools, http.server, socketserver
socketserver.TCPServer.allow_reuse_address = True
ROOT = "/workspace/work/classlog-repo"
OUT = os.path.join(ROOT, "work/r9")
PORT = 8811
sys.path.insert(0, OUT)
import seed
from playwright.sync_api import sync_playwright

db = json.loads(json.dumps(seed.db))
db["days"] = {}
db["evals"] = []
db["students"] = db["students"][:3]

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
TARGET = os.path.join(OUT, "archive_empty.html")

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1368, "height": 855})
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load")
    pg.wait_for_timeout(1200)
    with pg.expect_download() as dl:
        pg.evaluate("window.__classlog.exportArchive()")
    dl.value.save_as(TARGET)
    print("app errors:", errs[:4])
    pg2 = ctx.new_page()
    errs2 = []
    pg2.on("console", lambda m: errs2.append((m.type, m.text)) if m.type == "error" else None)
    pg2.on("pageerror", lambda e: errs2.append(("pageerror", str(e))))
    pg2.goto("file://" + TARGET, wait_until="load")
    pg2.wait_for_timeout(300)
    for tid in ("diary", "att", "stu", "rec", "coun", "eval", "work", "check"):
        pg2.click(f'.tab[data-tab="{tid}"]')
        pg2.wait_for_timeout(50)
    pg2.click('.tab[data-tab="att"]')
    pg2.click('#p-att [data-attview="student"]')
    pg2.wait_for_timeout(100)
    print("stu rows:", pg2.eval_on_selector_all('#p-att [data-attpane="student"] tbody tr', "e=>e.length"))
    print("att count text:", pg2.inner_text("#attCount"))
    print("archive errors:", errs2)
    assert not errs and not errs2
    b.close()
srv.shutdown()
print("EMPTY OK")
