"""r9 라이브 검증 — 라이브에서 보관본을 내보내 실제 .html 로 열어 출결·평가 탭을 눌러 본다"""
import json, os, sys
sys.path.insert(0, "/workspace/work/classlog-repo/work/r9")
import seed
from playwright.sync_api import sync_playwright

URL = "https://yuuunjk.github.io/classlog/"
DL = "/workspace/downloads"
ARCHIVE = f"{DL}/classlog_v350r9_archive.html"

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ── 1) 라이브 앱에서 보관본 내보내기 ──────────────────────
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2)
    ctx.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(json.dumps(seed.db, ensure_ascii=False)))
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(2500)
    sw = pg.evaluate("async()=>{const r=await caches.keys();return r}")
    print("live caches:", sw)
    print("version chip:", pg.inner_text(".hd-chip.blue"))
    with pg.expect_download(timeout=30000) as dl:
        pg.evaluate("window.__classlog.exportArchive()")
    dl.value.save_as(ARCHIVE)
    print("archive KB:", round(os.path.getsize(ARCHIVE) / 1024))

    # ── 2) 내보낸 .html 을 직접 열어 확인 ────────────────────
    pg2 = b.new_context(viewport={"width": 1368, "height": 855}, device_scale_factor=2).new_page()
    errs2 = []
    pg2.on("console", lambda m: errs2.append((m.type, m.text)) if m.type == "error" else None)
    pg2.on("pageerror", lambda e: errs2.append(("pageerror", str(e))))
    pg2.goto("file://" + ARCHIVE, wait_until="load")
    pg2.wait_for_timeout(400)

    # 상위 탭
    for tid in ("diary", "att", "stu", "rec", "coun", "eval", "work", "check"):
        pg2.click(f'.tab[data-tab="{tid}"]')
        pg2.wait_for_timeout(50)
        on = pg2.eval_on_selector_all(".panel", "els=>els.filter(e=>e.classList.contains('on')).map(e=>e.id)")
        assert on == [f"p-{tid}"], (tid, on)

    # 출결 하위 탭
    pg2.click('.tab[data-tab="att"]')
    pg2.wait_for_timeout(80)
    for f in ("abs", "late", "early", "field", "nodoc", "all"):
        pg2.click(f'#p-att [data-attf="{f}"]')
        pg2.wait_for_timeout(60)
        vis = pg2.eval_on_selector_all('#p-att [data-attpane="date"] tbody tr',
                                       "els=>els.filter(e=>e.style.display!=='none').map(e=>e.dataset.b)")
        assert vis, f
        if f not in ("all", "nodoc"):
            assert all(v == f for v in vis), (f, vis[:5])
        print(f"  att {f}: {len(vis)}건")
    for m in ("2026-09", "all"):
        pg2.click(f'#p-att .mchip[data-m="{m}"]')
        pg2.wait_for_timeout(60)
    pg2.click('#p-att [data-attview="student"]')
    pg2.wait_for_timeout(100)
    stu = pg2.eval_on_selector_all('#p-att [data-attpane="student"] tbody tr', "e=>e.length")
    assert stu == 27, stu
    pg2.click('#p-att [data-attview="date"]')
    pg2.wait_for_timeout(80)
    # 스크린샷: 출결 — 체험학습 탭을 누른 모습
    pg2.click('#p-att [data-attf="field"]')
    pg2.wait_for_timeout(120)
    pg2.screenshot(path=f"{DL}/classlog_v350r9_html_att_tabs.png")
    pg2.click('#p-att [data-attf="all"]')

    # 평가 탭
    pg2.click('.tab[data-tab="eval"]')
    pg2.wait_for_timeout(80)
    vis = pg2.eval_on_selector_all('#p-eval .card', "els=>els.filter(e=>e.style.display!=='none').map(e=>[e.dataset.sem,e.dataset.type,e.dataset.subj])")
    assert len(vis) == 12, vis
    pg2.click('#p-eval [data-evsem="2"]')
    pg2.click('#p-eval [data-evtype="perf"]')
    pg2.wait_for_timeout(120)
    vis = pg2.eval_on_selector_all('#p-eval .card', "els=>els.filter(e=>e.style.display!=='none').map(e=>[e.dataset.sem,e.dataset.type,e.dataset.subj])")
    print("  2학기+수행:", vis)
    assert vis and all(v[0] == "2" and v[1] == "perf" for v in vis)
    pg2.click('#p-eval [data-evsubj="음악"]')
    pg2.wait_for_timeout(120)
    vis = pg2.eval_on_selector_all('#p-eval .card', "els=>els.filter(e=>e.style.display!=='none').map(e=>e.dataset.subj)")
    assert vis == ["음악"], vis
    pg2.click('#p-eval [data-evsubj="all"]')
    pg2.wait_for_timeout(150)
    pg2.screenshot(path=f"{DL}/classlog_v350r9_html_eval_tabs.png")

    print("app errors:", errs[:4])
    print("archive errors:", errs2)
    assert not errs and not errs2
    b.close()
    print("LIVE OK")
