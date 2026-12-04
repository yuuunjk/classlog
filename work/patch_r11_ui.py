# -*- coding: utf-8 -*-
"""v3.1.0 r11 — ② 🔍 학급일지 전체 통합 검색  ③ 🎓 D-day 설정·상단 배지"""
import pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
SRC = REPO / "index.html"
html = SRC.read_text(encoding="utf-8")

# ============================================================ 1) 도구 단추 — 🔍 검색 추가
old = """      <button class="rail-tool rail-night" id="nightToggle" type="button" title="밤 모드로 바꾸기" aria-label="밤 모드" aria-pressed="false"><span class="rt-ic" id="nightIco">🌙</span><span class="rt-tx" id="nightTx">밤</span></button>
    </div>"""
new = """      <button class="rail-tool rail-night" id="nightToggle" type="button" title="밤 모드로 바꾸기" aria-label="밤 모드" aria-pressed="false"><span class="rt-ic" id="nightIco">🌙</span><span class="rt-tx" id="nightTx">밤</span></button>
      <button class="rail-tool rail-search" id="searchBtn" type="button" title="학급일지 전체 검색 (Ctrl+K)" aria-label="전체 검색"><span class="rt-ic">🔍</span><span class="rt-tx">검색</span></button>
    </div>"""
assert old in html
html = html.replace(old, new, 1)

old_css = """.rail-tools{gap:4px}
.rail-tool.rail-night{flex:0 0 auto;width:30px;padding:6px 0;background:#F2EFE6;border-color:#E4DDCB;color:#4A4338}
.rail-tool.rail-night:hover{background:#E9E4D4;border-color:#D6CDB6}
.rail-tool.rail-night .rt-ic{font-size:15px}
.rail-tool.rail-night .rt-tx{display:none}
body[data-theme="night"] .rail-tool.rail-night{background:#2A2823;border-color:#3A362C;color:#D8CDB4}
body[data-theme="night"] .rail-tool.rail-night:hover{background:#33302A;border-color:#474234}"""
new_css = """/* v3.1.0 r11 — 도구 네 개(잠금 · 설정 / 밤 · 검색)는 두 줄로: 118px 레일에서도 글자가 잘리지 않게 */
.rail-tools{gap:4px;flex-wrap:wrap}
.rail-tool{flex:1 1 calc(50% - 2px)}
.rail-tool.rail-night,.rail-tool.rail-search{background:#F2EFE6;border-color:#E4DDCB;color:#4A4338}
.rail-tool.rail-night:hover,.rail-tool.rail-search:hover{background:#E9E4D4;border-color:#D6CDB6}
.rail-tool.rail-night .rt-ic,.rail-tool.rail-search .rt-ic{font-size:14px}
body[data-theme="night"] .rail-tool.rail-night,body[data-theme="night"] .rail-tool.rail-search{background:#2A2823;border-color:#3A362C;color:#D8CDB4}
body[data-theme="night"] .rail-tool.rail-night:hover,body[data-theme="night"] .rail-tool.rail-search:hover{background:#33302A;border-color:#474234}"""
assert old_css in html
html = html.replace(old_css, new_css, 1)

old_mob = """  .rail-tool .rt-ic{font-size:14px}
  .rail-tool.rail-night{width:34px;padding:7px 0;justify-content:center}
  .rail-div{display:none}"""
new_mob = """  .rail-tool .rt-ic{font-size:14px}
  .rail-tools{flex-wrap:nowrap}
  .rail-tool.rail-night,.rail-tool.rail-search{flex:0 0 auto;width:34px;padding:7px 0;justify-content:center}
  .rail-tool.rail-night .rt-tx,.rail-tool.rail-search .rt-tx{display:none}
  .rail-div{display:none}"""
assert old_mob in html
html = html.replace(old_mob, new_mob, 1)

old_top = """  .top{padding-right:154px}"""
new_top = """  .top{padding-right:196px}"""
assert old_top in html
html = html.replace(old_top, new_top, 1)

# ============================================================ 2) D-day 줄 — 오늘 화면 맨 위
old_today = """  <!-- ================= 1. 오늘 일지 ================= -->
  <section class="view active" id="view-today">"""
new_today = """  <!-- ================= 1. 오늘 일지 ================= -->
  <section class="view active" id="view-today">
    <!-- v3.1.0 r11 — 🎓 D-day: 다가오는 것 1~2개만 작게, 누르면 관리 팝업 -->
    <div class="dday-strip" id="ddayStrip"></div>"""
assert old_today in html
html = html.replace(old_today, new_today, 1)

# ============================================================ 3) CSS — 검색 · D-day
old_anchor = """/* ---------- ⑨ .hwpx 수행평가 가져오기 ---------- */"""
new_anchor = """/* =====================================================================
   v3.1.0 r11 — 🔍 통합 검색 · 🎓 D-day
   ===================================================================== */
/* --- D-day 줄 --- */
.dday-strip{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:0 0 10px}
.dday-chip{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);background:#FFFDF7;
  border-radius:999px;padding:6px 12px 6px 10px;font-family:inherit;cursor:pointer;max-width:100%;
  box-shadow:0 1px 0 #FFFFFF inset;transition:background .12s,border-color .12s}
.dday-chip:hover{background:#FFF7E0;border-color:#EBDCB0}
.dday-chip .dd-n{font-size:12.5px;font-weight:800;color:#B4762A;letter-spacing:-.02em;flex:0 0 auto}
.dday-chip .dd-n.pin{color:#8C5CC4}
.dday-chip .dd-t{font-size:12.5px;font-weight:700;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dday-chip .dd-d{font-size:11px;font-weight:600;color:var(--ink-3);flex:0 0 auto}
.dday-chip.on{background:#FFF4D6;border-color:#E7C97A}
.dday-add{display:inline-flex;align-items:center;gap:5px;border:1px dashed var(--line);background:transparent;
  border-radius:999px;padding:6px 11px;font-family:inherit;font-size:12px;font-weight:700;color:var(--ink-3);cursor:pointer}
.dday-add:hover{color:var(--amber-deep);border-color:var(--amber)}
/* --- D-day 관리 --- */
.dday-form{display:grid;grid-template-columns:minmax(0,1fr) 138px auto;gap:7px;align-items:center;margin-bottom:10px}
.dday-form .dd-pin{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:700;color:var(--ink-2);white-space:nowrap;grid-column:1/-1}
.dday-list{display:flex;flex-direction:column;gap:6px;max-height:min(46vh,360px);overflow:auto;padding-right:2px}
.dday-row{display:grid;grid-template-columns:64px minmax(0,1fr) 128px auto auto;gap:7px;align-items:center;
  border:1px solid var(--line);background:#FFFDF7;border-radius:12px;padding:7px 9px}
.dday-row.past{opacity:.55}
.dday-row .dd-n{font-size:12px;font-weight:800;color:#B4762A;text-align:center}
.dday-row .dd-n.pin{color:#8C5CC4}
.dday-row input[type="text"],.dday-row input[type="date"]{width:100%;border:1px solid var(--line);border-radius:9px;
  background:#FFFFFF;padding:6px 8px;font-family:inherit;font-size:12.5px;font-weight:700;color:var(--ink)}
.dday-row button{border:1px solid var(--line);background:#FFFFFF;border-radius:9px;padding:6px 8px;cursor:pointer;
  font-family:inherit;font-size:12px;font-weight:700;color:var(--ink-2)}
.dday-row button.pinbtn.on{background:#F3ECFB;border-color:#D5C4EE;color:#6E45A8}
.dday-row button.del{color:#B08A85}
.dday-empty{padding:14px 4px;font-size:12.5px;color:var(--ink-3);line-height:1.7;text-align:center}
/* --- 통합 검색 --- */
.modal#srchModal{align-items:flex-start}
#srchModal .mcard{width:min(680px,100%);max-height:min(88vh,760px);display:flex;flex-direction:column}
.srch-input{display:flex;align-items:center;gap:7px;border:1px solid var(--line);border-radius:12px;background:#FFFFFF;padding:9px 11px}
.srch-input input{flex:1 1 auto;min-width:0;border:0;outline:0;background:transparent;font-family:inherit;font-size:14px;font-weight:700;color:var(--ink)}
.srch-chips{display:flex;gap:5px;flex-wrap:wrap;margin:9px 0 4px}
.srch-sum{font-size:11.5px;font-weight:700;color:var(--ink-3);margin:4px 0 7px}
.srch-list{display:flex;flex-direction:column;gap:6px;overflow:auto;flex:1 1 auto;min-height:120px;max-height:52vh;padding-right:2px}
.srch-row{display:grid;grid-template-columns:auto minmax(0,1fr);gap:9px;align-items:flex-start;text-align:left;
  border:1px solid var(--line);background:#FFFDF7;border-radius:12px;padding:9px 11px;cursor:pointer;font-family:inherit;width:100%}
.srch-row:hover{background:#FFF8E6;border-color:#EBDCB0}
.srch-row .sr-badge{font-size:10.5px;font-weight:800;color:#7A6A45;background:#F6EEDB;border-radius:7px;padding:3px 7px;white-space:nowrap;margin-top:1px}
.srch-row .sr-b2{min-width:0}
.srch-row .sr-t{display:block;font-size:13px;font-weight:800;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.srch-row .sr-x{display:block;font-size:11.5px;font-weight:600;color:var(--ink-2);line-height:1.5;margin-top:2px;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.srch-row .sr-d{display:block;font-size:11px;font-weight:700;color:var(--ink-3);margin-top:3px}
.srch-row mark{background:#FFE9A8;color:inherit;border-radius:4px;padding:0 1px}
.srch-empty{padding:26px 6px;text-align:center;font-size:12.5px;color:var(--ink-3);line-height:1.8}
@media (max-width:700px){
  .dday-form{grid-template-columns:minmax(0,1fr) 128px}
  .dday-form .dd-addbtn{grid-column:2}
  .dday-row{grid-template-columns:54px minmax(0,1fr) auto;grid-template-areas:"n t d" "n p p";row-gap:5px}
  .dday-row .dd-n{grid-area:n}.dday-row input[type="text"]{grid-area:t}.dday-row input[type="date"]{grid-area:d}
  .dday-row .pinbtn{grid-area:p;justify-self:start}.dday-row .del{grid-area:p;justify-self:end}
  .srch-list{max-height:56vh}
}

/* ---------- ⑨ .hwpx 수행평가 가져오기 ---------- */"""
assert old_anchor in html
html = html.replace(old_anchor, new_anchor, 1)

# ============================================================ 4) 검색 · D-day 팝업 HTML
old_modal_anchor = """<!-- ================= 설정 ================= -->"""
new_modals = """<!-- ================= 🔍 학급일지 전체 통합 검색 (v3.1.0 r11) ================= -->
<div class="modal" id="srchModal" aria-hidden="true">
  <div class="mcard" role="dialog" aria-modal="true" aria-labelledby="srchTitle">
    <div class="mhead">
      <div class="micon" style="background:linear-gradient(150deg,#E7F0FB,#C9DCF4);box-shadow:inset 0 0 0 1px #B6CCE8">🔍</div>
      <div><h2 id="srchTitle">학급일지 전체 검색</h2><p>학생 이름이나 낱말로 모든 탭의 기록을 한 번에 찾아요</p></div>
      <button class="mx" id="srchClose" type="button" aria-label="닫기">✕</button>
    </div>
    <div class="mbody">
      <label class="srch-input">🔍<input id="srchInput" type="search" autocomplete="off" enterkeyhint="search" placeholder="학생 이름 · 낱말 · 날짜 (예: 김민준, 분수, 12월 4일)" aria-label="검색어"></label>
      <div class="srch-chips" id="srchChips" role="group" aria-label="검색 범위"></div>
      <div class="srch-sum" id="srchSum"></div>
      <div class="srch-list" id="srchList"></div>
    </div>
    <div class="mfoot">
      <span class="set-note" style="margin:0 auto 0 0;text-align:left">결과를 누르면 그 탭·날짜로 바로 이동해요</span>
      <button class="btn-ghost" id="srchDone" type="button">닫기</button>
    </div>
  </div>
</div>

<!-- ================= 🎓 D-day 관리 (v3.1.0 r11) ================= -->
<div class="modal" id="ddayModal" aria-hidden="true">
  <div class="mcard" style="width:min(620px,100%)" role="dialog" aria-modal="true" aria-labelledby="ddayTitle">
    <div class="mhead">
      <div class="micon" style="background:linear-gradient(150deg,#F3ECFB,#DCCBF3);box-shadow:inset 0 0 0 1px #CDB8EA">🎓</div>
      <div><h2 id="ddayTitle">D-day</h2><p>시험·행사·마감까지 남은 날을 적어 두면 오늘 화면 위에 작게 떠요</p></div>
      <button class="mx" id="ddayClose" type="button" aria-label="닫기">✕</button>
    </div>
    <div class="mbody">
      <div class="dday-form">
        <input id="ddayNewTitle" type="text" maxlength="40" placeholder="제목 (예: 2학기 기말평가)" aria-label="D-day 제목">
        <input id="ddayNewDate" type="date" aria-label="D-day 날짜">
        <button class="btn-primary dd-addbtn" id="ddayAdd" type="button">＋ 추가</button>
        <label class="dd-pin"><input id="ddayNewPin" type="checkbox"> ⭐ 상단 고정</label>
      </div>
      <div class="dday-list" id="ddayList"></div>
      <p class="set-note" style="margin:10px 0 0;text-align:left">지난 날짜는 오늘 화면에서 저절로 숨겨지고, 여기 목록에는 남아요. 개수 제한은 없어요.</p>
    </div>
    <div class="mfoot"><button class="btn-ghost" id="ddayDone" type="button">닫기</button></div>
  </div>
</div>

<!-- ================= 설정 ================= -->"""
assert old_modal_anchor in html
html = html.replace(old_modal_anchor, new_modals, 1)

SRC.write_text(html, encoding="utf-8")
print("ui patch ok", len(html))
