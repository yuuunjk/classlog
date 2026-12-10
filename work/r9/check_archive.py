"""r9 — 보관본(.html) 내보내기 검증: 출결 하위 탭 · 평가 탭 분리

1) 시드(classlog.v2)를 넣고 앱을 열어 __classlog.exportArchive() 로 .html 을 만든다
2) 그 .html 을 file:// 로 직접 열어 출결/평가 하위 탭을 하나씩 눌러 본다
3) 콘솔 오류 0건을 확인한다
"""
import json, os, sys, threading, functools, http.server, socketserver
socketserver.TCPServer.allow_reuse_address = True

ROOT = "/workspace/work/classlog-repo"
OUTDIR = os.path.join(ROOT, "work/r9")
PORT = 8812
sys.path.insert(0, OUTDIR)
import seed

from playwright.sync_api import sync_playwright

DB = seed.db

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

def serve():
    handler = functools.partial(Q, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd

TARGET = os.path.join(OUTDIR, "archive.html")

def build_archive(pw):
    httpd = serve()
    try:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 1368, "height": 855})
        ctx.add_init_script(
            "try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(DB, ensure_ascii=False)))
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
        pg.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load")
        pg.wait_for_timeout(1500)
        with pg.expect_download(timeout=20000) as dl:
            pg.evaluate("window.__classlog.exportArchive()")
        d = dl.value
        d.save_as(TARGET)
        print("[build] app console errors:", errs[:5])
        b.close()
    finally:
        httpd.shutdown()


def check(pw):
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1368, "height": 855})
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto("file://" + TARGET, wait_until="load")
    pg.wait_for_timeout(500)
    print("size KB:", round(os.path.getsize(TARGET) / 1024))

    # 1. 상위 탭 8개
    tabs = pg.eval_on_selector_all(".tab", "els=>els.map(e=>[e.dataset.tab, e.textContent.trim()])")
    print("tabs:", tabs)
    for tid, _ in tabs:
        pg.click(f'.tab[data-tab="{tid}"]')
        pg.wait_for_timeout(60)
        on = pg.eval_on_selector_all(".panel", "els=>els.filter(e=>e.classList.contains('on')).map(e=>e.id)")
        assert on == [f"p-{tid}"], (tid, on)
    print("[ok] 상위 탭 8개 전환")

    # 2. 출결 하위 탭
    pg.click('.tab[data-tab="att"]')
    pg.wait_for_timeout(80)
    chips = pg.eval_on_selector_all('#p-att [data-attf]', "els=>els.map(e=>[e.dataset.attf, e.textContent.trim()])")
    print("att chips:", chips)
    for f, label in chips:
        pg.click(f'#p-att [data-attf="{f}"]')
        pg.wait_for_timeout(60)
        vis = pg.eval_on_selector_all('#p-att tbody tr[data-b]',
                                      "els=>els.filter(e=>e.style.display!=='none').map(e=>e.dataset.b)")
        onchip = pg.eval_on_selector_all('#p-att [data-attf]', "els=>els.filter(e=>e.classList.contains('on')).map(e=>e.dataset.attf)")
        expect = None
        if f != "all" and f != "nodoc":
            expect = len([x for x in vis if x == f])
            bad = [x for x in vis if x != f]
            assert not bad, (f, bad[:5])
        assert onchip == [f], (f, onchip)
        print(f"  chip {f:6s} {label:12s} rows:", len(vis))
        assert len(vis) > 0, ("no rows for", f)

    # 서류 미제출 칩은 행마다 data-doc
    pg.click('#p-att [data-attf="nodoc"]')
    pg.wait_for_timeout(60)
    vis = pg.eval_on_selector_all('#p-att tbody tr[data-b]', "els=>els.filter(e=>e.style.display!=='none').map(e=>e.dataset.doc)")
    print("  nodoc rows:", len(vis), "all flagged:", all(v == "1" for v in vis))
    assert vis and all(v == "1" for v in vis)

    # 월별
    mchips = pg.eval_on_selector_all('#p-att .mchip', "els=>els.map(e=>e.dataset.m)")
    print("att months:", mchips)
    pg.click('#p-att [data-attf="all"]')
    for m in mchips:
        pg.click(f'#p-att .mchip[data-m="{m}"]')
        pg.wait_for_timeout(60)
        rows = pg.eval_on_selector_all('#p-att tbody tr[data-b]',
                                       "els=>els.filter(e=>e.style.display!=='none').map(e=>[e.dataset.b, e.dataset.m])")
        if m != "all":
            assert rows and all(r[1] == m for r in rows), (m, rows[:5])
        print(f"  month {m}: rows", len(rows))

    # 일자별 / 학생별
    pg.click('#p-att .mchip[data-m="all"]')
    pg.wait_for_timeout(60)
    segs = pg.eval_on_selector_all('#p-att [data-attview]', "els=>els.map(e=>e.dataset.attview)")
    print("att views:", segs)
    for v in segs:
        pg.click(f'#p-att [data-attview="{v}"]')
        pg.wait_for_timeout(80)
        shown = pg.eval_on_selector(f'#p-att [data-attpane="{v}"]', "e=>getComputedStyle(e).display!=='none'")
        assert shown, v
    students = pg.eval_on_selector_all('#p-att [data-attpane="student"] tbody tr', "els=>els.length")
    print("  학생별 rows:", students)
    assert students == 27, students
    # 학생별 + 결석 필터: 결석이 있는 학생만
    pg.click('#p-att [data-attf="abs"]')
    pg.wait_for_timeout(80)
    rows = pg.eval_on_selector_all('#p-att [data-attpane="student"] tbody tr',
                                   "els=>els.filter(e=>e.style.display!=='none').map(e=>e.querySelector('[data-c=\"abs\"]').textContent)")
    print("  학생별+결석:", len(rows), rows[:4])
    assert rows and all(int(r) > 0 for r in rows), rows
    pg.click('#p-att [data-attf="nodoc"]')
    pg.wait_for_timeout(80)
    rows = pg.eval_on_selector_all('#p-att [data-attpane="student"] tbody tr',
                                   "els=>els.filter(e=>e.style.display!=='none').map(e=>e.querySelector('[data-c=\"doc\"]').textContent)")
    print("  학생별+서류 미제출:", len(rows), rows[:4])
    assert rows and all(int(r) > 0 for r in rows), rows
    # 달을 바꾸면 학생별 숫자도 그 달 기준으로
    pg.click('#p-att .mchip[data-m="2026-04"]')
    pg.wait_for_timeout(80)
    tot = pg.eval_on_selector_all('#p-att [data-attpane="student"] tbody tr',
                                  "els=>els.reduce((a,e)=>a+[...e.querySelectorAll('[data-c]')].reduce((x,c)=>x+Number(c.textContent),0),0)")
    print("  4월 학생별 합:", tot)
    assert tot == 4, tot   # 4월: 결석 2·체험학습 1 + 서류 미제출 1
    pg.click('#p-att .mchip[data-m="all"]')
    pg.click('#p-att [data-attf="all"]')

    # 3. 평가 탭
    pg.click('.tab[data-tab="eval"]')
    pg.wait_for_timeout(80)
    for key in ("evsem", "evtype", "evsubj"):
        opts = pg.eval_on_selector_all(f'#p-eval [data-{key}]', "els=>els.map(e=>[e.dataset.%s, e.textContent.trim()])" % key)
        print(f"eval {key}:", opts)
    total = pg.eval_on_selector_all('#p-eval .card', "els=>els.length")
    print("eval cards:", total)

    def visible():
        return pg.eval_on_selector_all('#p-eval .card',
                                       "els=>els.filter(e=>e.style.display!=='none').map(e=>[e.dataset.sem,e.dataset.type,e.dataset.subj])")

    for sem in ("1", "2"):
        pg.click(f'#p-eval [data-evsem="{sem}"]')
        pg.wait_for_timeout(60)
        v = visible()
        assert v and all(x[0] == sem for x in v), (sem, v)
        print(f"  sem {sem}: {len(v)}")
    pg.click('#p-eval [data-evsem="all"]')
    for t in ("unit", "perf"):
        pg.click(f'#p-eval [data-evtype="{t}"]')
        pg.wait_for_timeout(60)
        v = visible()
        assert v and all(x[1] == t for x in v), (t, v)
        print(f"  type {t}: {len(v)}")
    pg.click('#p-eval [data-evtype="all"]')
    subs = pg.eval_on_selector_all('#p-eval [data-evsubj]', "els=>els.map(e=>e.dataset.evsubj)")
    for s in subs:
        pg.click(f'#p-eval [data-evsubj="{s}"]')
        pg.wait_for_timeout(60)
        pg.eval_on_selector_all('#p-eval .card', "els=>els.length")
        if s != "all":
            v = visible()
            assert v and all(x[2] == s for x in v), (s, v)
        else:
            v = visible()
        print(f"  subj {s}: {len(v)}")
    # 조합: 2학기 + 수행 + 수학
    pg.click('#p-eval [data-evsem="2"]')
    pg.click('#p-eval [data-evtype="perf"]')
    pg.click('#p-eval [data-evsubj="수학"]')
    pg.wait_for_timeout(80)
    v = visible()
    print("  combo 2학기+수행+수학:", v)
    assert len(v) == 1 and v[0] == ["2", "perf", "수학"]

    # 4. 검색이 출결·평가 필터와 함께 동작
    pg.click('.tab[data-tab="att"]')
    pg.wait_for_timeout(60)
    pg.fill("#q", "김하준")
    pg.wait_for_timeout(120)
    rows = pg.eval_on_selector_all('#p-att tbody tr[data-b]', "els=>els.filter(e=>e.style.display!=='none').map(e=>e.textContent)")
    print("  검색 김하준:", len(rows), [r.strip()[:20] for r in rows])
    assert rows and all("김하준" in r for r in rows)
    pg.fill("#q", "")
    pg.wait_for_timeout(80)

    print("console errors:", errs)
    assert not errs, errs
    print("\nALL CHECKS PASSED")
    b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        print("== build archive from local repo ==")
        build_archive(pw)
        print("\n== check exported archive ==")
        check(pw)
