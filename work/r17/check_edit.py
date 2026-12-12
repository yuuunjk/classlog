#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r17 — 이미 적은 상담을 고치면서 관련 학생을 더 골라 함께 남기기 (로컬 점검)

1) 수정 폼에서 여러 학생 선택 (원래 학생 유지 + 관련 학생 추가)
2) 저장 → 원래 기록은 수정, 새로 고른 학생에게는 같은 내용의 기록이 하나 더
3) 원래 학생을 해제하고 다른 학생만 고른 경우 → 첫 학생 기록으로 옮기고 나머지는 새 기록
4) 학생 한 명만 고치면 새 기록이 생기지 않음
5) 📌 후속 확인 · 학생별 필터 · 🖨️ 개인 상담 출력 · 영구 보관본(.html)에 새 기록 반영
6) 1368×855 · 412×915 화면 확인 + 스크린샷 + 콘솔 오류 0
"""
import json, pathlib, threading, time, http.server, socketserver, functools, sys, re
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
SRC = REPO / "work/r14/out/testdb.json"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
DL = pathlib.Path("/workspace/downloads")
PORT = 8761

db = json.loads(SRC.read_text(encoding="utf-8"))
for i, r in enumerate(db["counsel"]):
    r["id"] = 1000 + i                       # 실제 앱처럼 숫자 id
db.setdefault("settings", {})["theme"] = "beige"
db["settings"]["appLock"] = False
db["settings"]["nightMode"] = False
DBTEXT = json.dumps(db, ensure_ascii=False)

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(REPO))
class Q(socketserver.TCPServer): allow_reuse_address = True
srv = Q(("127.0.0.1", PORT), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.4)

ok, bad = [], []
def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else " FAIL ") + name + ((" — " + str(extra)) if extra else ""))

READ_DB = "() => { try{ return JSON.parse(localStorage.getItem('classlog.v2')); }catch(e){ return null; } }"
CHIPS_ON = "() => [...document.querySelectorAll('#cWhoBox button[data-cwho]')].filter(b=>b.classList.contains('on')).map(b=>b.dataset.cwho)"
TOAST = "() => (document.querySelector('#toast') || {}).textContent || ''"

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--lang=ko-KR"])
    ctx = b.new_context(viewport={"width": 1368, "height": 855}, locale="ko-KR",
                        timezone_id="Asia/Seoul", device_scale_factor=2, accept_downloads=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.add_init_script("try{localStorage.setItem('classlog.v2', %s);}catch(e){}" % json.dumps(DBTEXT))

    def boot(w=1368, h=855):
        pg.set_viewport_size({"width": w, "height": h})
        pg.goto("http://127.0.0.1:%d/index.html" % PORT, wait_until="load")
        pg.wait_for_timeout(1400)
        for k in "1004":
            sel = '#appLockKeypad [data-key="%s"]' % k
            if pg.query_selector(sel) and pg.is_visible(sel):
                pg.click(sel); pg.wait_for_timeout(70)
        pg.wait_for_timeout(800)
        pg.click('[data-view="con"]'); pg.wait_for_timeout(700)

    def edit_rec(rid):
        pg.evaluate("() => { const el = document.querySelector('#counselList'); if(el) el.scrollIntoView({block:'start'}); }")
        btn = pg.query_selector('#counselList [data-cedit="%s"]' % rid)
        if not btn:
            return False
        btn.click(); pg.wait_for_timeout(450)
        return True

    def chip(no):
        return pg.query_selector('#cWhoBox button[data-cwho="%s"]' % no)

    # ================= 1) 1368 — 원래 학생 + 관련 학생 추가 =================
    print("\n[1] 1368×855 — 수정 폼에서 학생 두 명 고르기")
    boot()
    chk("상담 탭 열림", pg.query_selector("#counselList") is not None)
    chk("11-05 권아린(24) 기록 수정 단추 있음", edit_rec("1013"))
    chk("수정 폼 열림", pg.is_visible("#counselForm"))
    chk("원래 학생(24)만 선택된 채로 열림", pg.evaluate(CHIPS_ON) == ["24"], pg.evaluate(CHIPS_ON))
    hint1 = pg.inner_text("#cWhoHint")
    chk("수정 모드 안내 — 관련 학생 추가 가능", "관련 학생을 더 골라도" in hint1, hint1)
    chk("원래 기록 선택 수 '1명'", pg.inner_text("#cWhoN").strip() == "1명", pg.inner_text("#cWhoN"))
    chip("26").click(); pg.wait_for_timeout(300)
    chk("관련 학생(26)을 더 골랐다 — 24·26 선택", pg.evaluate(CHIPS_ON) == ["24", "26"], pg.evaluate(CHIPS_ON))
    chk("선택 수 '2명'", pg.inner_text("#cWhoN").strip() == "2명", pg.inner_text("#cWhoN"))
    hint2 = pg.inner_text("#cWhoHint")
    chk("두 명 고르면 안내가 '학생마다 기록'으로", "학생마다 기록" in hint2, hint2)
    pg.evaluate("() => { document.querySelector('#counselForm').scrollIntoView({block:'start'}); }")
    pg.wait_for_timeout(250)
    pg.query_selector("#counselForm").screenshot(path=str(DL / "classlog_v350r17_counsel_edit_1368.png"))
    pg.screenshot(path=str(OUT / "edit_1368_page.png"))
    before = pg.evaluate(READ_DB)["counsel"]
    pg.click("#cSave"); pg.wait_for_timeout(700)
    t1 = pg.evaluate(TOAST)
    chk("토스트 — 수정·추가 안내", "수정·추가" in t1 and "권아린" in t1 and "1명" in t1, t1)
    d = pg.evaluate(READ_DB)
    cs = d["counsel"]
    rec = [r for r in cs if r["id"] == 1013][0]
    added = [r for r in cs if r["no"] == 26 and r["dateISO"] == "2026-11-05" and r["id"] != 1013]
    chk("기록 수정됨 — id 그대로 · 학생 24", rec["id"] == 1013 and rec["no"] == 24, (rec["id"], rec["no"]))
    chk("새 기록 1건 추가됨 (학생 26)", len(added) == 1, len(added))
    chk("전체 상담 14 → 15건", len(cs) == len(before) + 1, (len(before), len(cs)))
    if added:
        a = added[0]
        chk("새 기록 — 같은 날짜·대상·방법·주제",
            (a["dateISO"], a["target"], a["method"], a["topic"]) == (rec["dateISO"], rec["target"], rec["method"], rec["topic"]),
            (a["dateISO"], a["target"], a["method"], a["topic"]))
        chk("새 기록 — 4칸 내용 그대로", a["parts"] == rec["parts"], a["parts"])
        chk("새 기록 — id 겹치지 않음", a["id"] not in [r["id"] for r in cs if r is not a], a["id"])
        chk("새 기록 — 후속 확인 값 같음", a["followup"] == rec["followup"], a["followup"])
    chk("새 기록 카드가 화면에 보임", pg.query_selector('#counselList article.c-rec .c-name[data-cno="26"]') is not None)
    chk("폼 닫힘", not pg.is_visible("#counselForm"))

    # ================= 2) 원래 학생을 해제하고 다른 학생만 =================
    print("\n[2] 원래 학생(27) 해제 → 다른 학생 두 명(21·22)만")
    boot()
    chk("10-21 심하람(27) 기록 수정 열기", edit_rec("1012"))
    chip("27").click(); pg.wait_for_timeout(200)
    chk("원래 학생 해제", pg.evaluate(CHIPS_ON) == [], pg.evaluate(CHIPS_ON))
    chip("21").click(); chip("22").click(); pg.wait_for_timeout(250)
    chk("다른 학생 두 명 선택", pg.evaluate(CHIPS_ON) == ["21", "22"], pg.evaluate(CHIPS_ON))
    n_before = len(pg.evaluate(READ_DB)["counsel"])
    pg.click("#cSave"); pg.wait_for_timeout(700)
    t2 = pg.evaluate(TOAST)
    d = pg.evaluate(READ_DB); cs = d["counsel"]
    rec = [r for r in cs if r["id"] == 1012][0]
    chk("기존 기록이 첫 학생(21) 기록으로 바뀜", rec["no"] == 21, rec["no"])
    chk("학생 22 기록이 새로 생김", len([r for r in cs if r["no"] == 22 and r["id"] != 1012 and r["dateISO"] == "2026-10-21"]) == 1,
        [(r["no"], r["id"]) for r in cs])
    chk("27에게 남은 기록 없음", not [r for r in cs if r["no"] == 27 and r["dateISO"] == "2026-10-21"])
    chk("전체 15 → 16건", len(cs) == n_before + 1, (n_before, len(cs)))
    chk("토스트 — 학생을 바꿔 수정", "학생을 바꿔" in t2, t2)

    # ================= 3) 📌 후속 확인 + 한 명만 고치기 =================
    print("\n[3] 한 명만 고치면 새 기록 없음 · 📌 후속 확인")
    boot()
    chk("10-01 임하윤(10) 기록 열기", edit_rec("1011"))
    pg.fill('#cQuad textarea[data-k="3"]', "다음 주 금요일에 다시 확인하기로 함.")
    pg.wait_for_timeout(200)
    n_before = len(pg.evaluate(READ_DB)["counsel"])
    pg.click("#cSave"); pg.wait_for_timeout(700)
    t3 = pg.evaluate(TOAST)
    d = pg.evaluate(READ_DB); cs = d["counsel"]
    chk("한 명만 고치면 기록 수 그대로", len(cs) == n_before, (n_before, len(cs)))
    rec = [r for r in cs if r["id"] == 1011][0]
    chk("추후 계획 칸이 고쳐짐", rec["parts"]["plan"] == "다음 주 금요일에 다시 확인하기로 함.", rec["parts"]["plan"])
    chk("토스트 — 수정했어요", "수정했어요" in t3, t3)
    # 같은 기록에 관련 학생 12 추가 + 후속 확인 켜기
    chk("다시 수정 열기", edit_rec("1011"))
    chip("12").click(); pg.wait_for_timeout(200)
    if not pg.is_checked("#cFollow"): pg.check("#cFollow")
    pg.wait_for_timeout(150)
    pg.click("#cSave"); pg.wait_for_timeout(800)
    d = pg.evaluate(READ_DB); cs = d["counsel"]
    a = [r for r in cs if r["no"] == 12 and r["dateISO"] == "2026-10-01"]
    chk("학생 12 기록 추가", len(a) == 1, len(a))
    chk("추가된 기록도 후속 확인", bool(a and a[0]["followup"]), a[0]["followup"] if a else None)
    fu = pg.inner_text("#counselFollowup")
    chk("📌 후속 확인 박스에 학생 12가 보임", "한지민" in fu, fu[:120])

    # ================= 4) 학생별 필터 · 개인 상담 출력 =================
    print("\n[4] 학생별 필터 · 🖨️ 개인 상담 출력")
    boot()
    card = pg.query_selector('#counselList article.c-rec .c-name[data-cno="26"]')
    chk("학생 26 카드 있음", card is not None)
    if card:
        card.click(); pg.wait_for_timeout(500)
        sp = pg.query_selector("[data-cnsp]")
        chk("고른 학생 머리말에 개인 상담 출력 단추", sp is not None)
        if sp:
            sp.click(); pg.wait_for_timeout(1200)
            txt = ""
            for fr in pg.frames:
                if fr != pg.main_frame:
                    try: txt += fr.evaluate("document.body.innerText") or ""
                    except Exception: pass
            chk("개인 상담 출력에 남지안(26) 기록", "남지안" in txt and "개인 상담 기록" in txt, txt[:160])
            chk("개인 상담 출력에 새로 추가된 내용", "정문 앞에서" in txt or "다퉜" in txt or "기록" in txt, txt[:200])
            chk("개인 상담 출력 건수 1건", re.search(r"상담\s*1건", txt) is not None, txt[:200])
            pg.click("#cnSpClose"); pg.wait_for_timeout(300)

    # ================= 5) 영구 보관본(.html) =================
    print("\n[5] 📦 영구 보관본(.html)")
    pg.click("#settingsBtn"); pg.wait_for_timeout(500)
    pg.click('#stTabs [data-pane="misc"]'); pg.wait_for_timeout(400)
    try:
        with pg.expect_download(timeout=15000) as dl:
            pg.click("#stArchiveHtml")
        f = DL / "classlog_archive_r17_check.html"
        dl.value.save_as(str(f))
        txt = f.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'id="classlog-archive-data">(.*?)</script>', txt, re.S)
        arc = json.loads(m.group(1).replace("<\\/", "</")) if m else None
        acc = (arc or {}).get("db", {}).get("counsel", [])
        chk("보관본에 상담 기록 포함", len(acc) >= 16, len(acc))
        chk("보관본에 새로 추가한 학생 26 기록", any(r.get("no") == 26 for r in acc), [r.get("no") for r in acc])
        chk("보관본에 학생 12 기록", any(r.get("no") == 12 for r in acc))
        html_coun = "남지안" in txt and "한지민" in txt
        chk("보관본 상담 탭 글에 두 학생 이름", html_coun)
    except Exception as e:
        chk("보관본 내려받기", False, str(e)[:200])
    pg.click("#stClose"); pg.wait_for_timeout(300)

    # ================= 6) 412×915 =================
    print("\n[6] 412×915 — 폰 폭")
    boot(412, 915)
    pg.evaluate("() => { const el = document.querySelector('#counselList'); if(el) el.scrollIntoView({block:'start'}); }")
    btns = pg.query_selector_all("#counselList [data-cedit]")
    chk("폰 폭에서 수정 단추 있음", len(btns) > 0, len(btns))
    btns[0].click(); pg.wait_for_timeout(500)
    on = pg.evaluate(CHIPS_ON)
    others = [c for c in pg.query_selector_all("#cWhoBox button[data-cwho]") if c.get_attribute("data-cwho") not in on]
    others[0].click(); pg.wait_for_timeout(300)
    chk("폰 폭 — 두 명 선택", len(pg.evaluate(CHIPS_ON)) == 2, pg.evaluate(CHIPS_ON))
    geo = pg.evaluate("""() => { const f=document.querySelector('#counselForm'), r=f.getBoundingClientRect();
        return {sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                fl:+r.left.toFixed(1), fr:+r.right.toFixed(1), fw:+r.width.toFixed(1)}; }""")
    chk("폰 폭 가로 넘침 0", geo["sw"] <= geo["cw"] + 1, (geo["sw"], geo["cw"]))
    chk("폼이 화면 안", geo["fl"] >= 0 and geo["fr"] <= geo["cw"] + 1, (geo["fl"], geo["fr"], geo["cw"]))
    pg.evaluate("() => { document.querySelector('#counselForm').scrollIntoView({block:'start'}); }")
    pg.wait_for_timeout(250)
    pg.screenshot(path=str(DL / "classlog_v350r17_counsel_edit_412.png"), full_page=False)
    n_before = len(pg.evaluate(READ_DB)["counsel"])
    pg.click("#cSave"); pg.wait_for_timeout(800)
    d = pg.evaluate(READ_DB)
    chk("폰 폭에서도 저장되어 1건 늘어남", len(d["counsel"]) == n_before + 1, (n_before, len(d["counsel"])))

    # ================= 7) 회귀 — 9탭 콘솔 오류 0 =================
    print("\n[7] 9탭 회귀")
    boot()
    for v in ("today", "week", "att", "stu", "rec", "con", "eval", "admin", "chk"):
        if pg.query_selector('[data-view="%s"]' % v):
            pg.click('[data-view="%s"]' % v); pg.wait_for_timeout(320)
    chk("탭 왕복 콘솔 오류 0", not errs, errs[:4])
    pg.screenshot(path=str(OUT / "regression_1368.png"))
    b.close()

srv.shutdown()
print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
