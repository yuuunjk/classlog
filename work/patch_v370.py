# v3.7.0 — 🗣️ 회의록 4칸(안건·논의·결정·후속 조치) + 할 일/마감일정 일지 연동 + ✏️ 손메모(배치도·도식)
# 시안(work/classlog-meeting-mock)의 검증된 CSS·구조를 실제 앱의 저장·동기화·일지 구조에 맞춰 옮깁니다.
import pathlib, sys

ROOT = pathlib.Path("/workspace")
SRC = ROOT / "work/classlog-repo/index.html"
src = SRC.read_text(encoding="utf-8")


def patch(name, old, new, s=None):
    global src
    s = src if s is None else s
    n = s.count(old)
    if n != 1:
        sys.exit("anchor '%s' count=%d" % (name, n))
    return s.replace(old, new)


CSS = r"""
/* =====================================================================
   v3.7.0 — 🗣️ 회의록 4칸(안건·논의·결정·후속 조치) + 할 일 마감일정 일지 연동 + ✏️ 손메모 (mm-)
   ===================================================================== */
.mm-draft{font-size:11px;font-weight:800;color:#8A6004;background:#FFF3CE;border:1px solid #F0DFA8;border-radius:999px;padding:2px 8px;letter-spacing:-.01em}
.mm-meta{display:grid;grid-template-columns:150px minmax(0,1fr);gap:7px;margin:0 0 10px}
.mm-meta input{width:100%;min-width:0;height:33px;border:1px solid var(--line);background:#fff;border-radius:9px;padding:0 10px;font-family:inherit;font-size:13px;font-weight:700;color:var(--ink)}
.mm-meta input:focus{outline:none;border-color:#EBD070;box-shadow:0 0 0 2px #FDF0C4}
.mm-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}
.mm-block{border:1px solid #F1E6CC;background:#FFFDF7;border-radius:13px;padding:8px 10px 9px;min-width:0;display:flex;flex-direction:column}
.mm-k{display:flex;align-items:center;gap:6px;margin:0 0 5px;font-size:12.5px;font-weight:800;color:#6B5A32}
.mm-k .n,.mm-follow-h .n{width:18px;height:18px;border-radius:50%;background:#FFF1C4;border:1px solid #F0D992;color:#8A6004;font-size:10.5px;font-weight:800;display:grid;place-items:center;flex:0 0 auto}
.mm-ta{width:100%;border:0;background:transparent;font-family:inherit;font-size:13.5px;font-weight:500;color:var(--ink);line-height:1.62;padding:0;resize:none;min-height:76px;outline:none;letter-spacing:-.02em;field-sizing:content;overflow:hidden}
.mm-ta::placeholder{color:var(--ink-4)}
.mm-ta:focus{background:#fff;border-radius:7px;box-shadow:0 0 0 2px #FDF0C4}
.mm-follow{margin-top:9px;border:1px solid #F4E6C4;background:#FFFCF1;border-radius:15px;padding:9px 11px 10px}
.mm-follow-h{display:flex;align-items:center;gap:6px;min-width:0}
.mm-follow-h b{font-size:12.5px;font-weight:800;color:#4A3818}
.mm-follow-h .hint{margin-left:auto;font-size:11px;font-weight:600;color:#A08F6C;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mm-sub{display:grid;grid-template-columns:78px minmax(0,1fr);gap:7px;align-items:start;padding:7px 0 0;margin-top:7px;border-top:1px dashed #F0E2BE}
.mm-sub>.lb{font-size:11.5px;font-weight:800;color:#8A6A15;padding-top:5px;white-space:nowrap}
.mm-sub>.bd{min-width:0;display:flex;flex-direction:column;gap:5px}
.mm-chips{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.mm-chip{display:inline-flex;align-items:center;gap:4px;border:1px solid #EFE1BC;background:#fff;border-radius:999px;padding:3px 9px;font-size:12px;font-weight:600;color:var(--ink-2);max-width:100%;min-width:0}
.mm-chip b{font-weight:800;color:#4A3818;white-space:nowrap}
.mm-chip .sep{color:#C9B580;font-weight:700;flex:0 0 auto}
.mm-chip .ct{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mm-chip.none{color:var(--ink-4);border-style:dashed}
.mm-chip .x{border:0;background:transparent;color:#BFAF8C;font-size:10px;font-weight:800;line-height:1;padding:0 0 0 1px;cursor:pointer;font-family:inherit;flex:0 0 auto}
.mm-chip .x:hover{color:#99352E}
.mm-addrow{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.mm-addrow input{height:30px;border:1px solid var(--line);background:#fff;border-radius:8px;padding:0 9px;font-family:inherit;font-size:12px;font-weight:600;color:var(--ink);min-width:0}
.mm-addrow input[type=text]{flex:1 1 190px}
.mm-addrow input[type=date]{flex:0 0 132px;font-size:11.5px;font-weight:700;padding:0 6px}
.mm-addrow input:focus{outline:none;border-color:#EBD070;box-shadow:0 0 0 2px #FDF0C4}
.mm-addbtn{flex:0 0 auto;height:30px;padding:0 10px;border:1px solid #E7D6A8;background:#FFF6DC;border-radius:8px;font-family:inherit;font-size:12px;font-weight:800;color:#8A6004;cursor:pointer;line-height:1}
.mm-addbtn:hover{background:#FFEFC2;border-color:#E0C57A}
.mm-enter{flex:0 0 auto;font-size:10px;font-weight:800;color:#B9A87E;border:1px solid #EFE0BA;border-radius:5px;padding:1px 5px;background:#FFFDF4;white-space:nowrap}
.mm-todos{display:flex;flex-direction:column;gap:4px}
.mm-todo{display:flex;align-items:center;gap:6px;background:#fff;border:1px solid #F0E4C6;border-radius:9px;padding:4px 7px;min-width:0}
.mm-todo .cb{width:13px;height:13px;border-radius:4px;border:1.5px solid #DCCB9E;background:#fff;color:#fff;font-size:8px;line-height:1;padding:0;display:grid;place-items:center;flex:0 0 auto;cursor:pointer;font-family:inherit}
.mm-todo .cb.on{background:#7CC091;border-color:#7CC091}
.mm-todo .tx{flex:1 1 auto;min-width:0;font-size:12px;font-weight:600;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mm-todo.done .tx{color:var(--ink-4);text-decoration:line-through;text-decoration-color:#D8C9A6}
.mm-todo .due{flex:0 0 auto;font-size:10.5px;font-weight:800;color:#7A5300;background:#FFF3CE;border-radius:999px;padding:1px 6px;font-variant-numeric:tabular-nums;white-space:nowrap}
.mm-todo .lk{flex:0 0 auto;font-size:9.5px;font-weight:800;color:#37744B;background:#EDF7EF;border:1px solid #CDE6D3;border-radius:999px;padding:1px 5px;white-space:nowrap}
.mm-todo .lk.off{color:#A08F6C;background:#FFFCF1;border-color:#EEE0BC}
.mm-todo .x{border:0;background:transparent;color:#BFAF8C;font-size:10px;font-weight:800;line-height:1;padding:0 1px;cursor:pointer;font-family:inherit;flex:0 0 auto}
.mm-todo .rr{display:flex;align-items:center;gap:4px;margin-left:auto;flex:0 0 auto}
.mm-todo .x:hover{color:#99352E}
.mm-card .mm-3{margin-top:7px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid #F1E6CC;border-radius:11px;background:#FFFDF7;overflow:hidden}
.mm-cell{padding:7px 10px 8px;min-width:0}
.mm-cell+.mm-cell{border-left:1px dashed #EFE2C2}
.mm-cell .k{font-size:10.5px;font-weight:800;color:#A08A55;margin-bottom:2px}
.mm-cell p{margin:0;font-size:12px;font-weight:500;color:var(--ink-2);line-height:1.58;white-space:pre-wrap;word-break:break-word}
.mm-cell p.none{color:var(--ink-4)}
.mm-card .mm-follow{margin-top:7px;padding:7px 10px 8px;border-radius:12px}
.mm-card .mm-sub{grid-template-columns:72px minmax(0,1fr);padding-top:6px;margin-top:6px}
.mm-link{display:inline-flex;align-items:center;gap:5px;margin-top:7px;font-size:10.5px;font-weight:700;color:#37744B;background:#F2F8F4;border:1px solid #DCEBE1;border-radius:8px;padding:3px 8px}
.mm-legacy{margin-top:6px;font-size:10.5px;font-weight:600;color:var(--ink-4)}
/* 저장된 회의록의 ✏️ 손메모 — 접어 둔 미리보기 */
.mm-sk-prev{margin-top:8px;border:1px solid #EFE1BC;border-radius:11px;background:#FFFCF1;padding:0 10px}
.mm-sk-prev>summary{display:flex;align-items:center;gap:6px;padding:7px 0;cursor:pointer;font-size:11.5px;font-weight:800;color:#37744B;list-style:none}
.mm-sk-prev>summary::-webkit-details-marker{display:none}
.mm-sk-prev>summary .hint{font-size:10.5px;font-weight:600;color:#8FA694;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mm-sk-prev>summary .thumb{margin-left:auto;flex:0 0 auto;height:26px;max-width:40%;border:1px solid #F0E4C6;border-radius:5px;background:#fff;object-fit:contain}
.mm-sk-prev>summary .car{margin-left:auto;flex:0 0 auto;font-size:10px;color:#8FA694}
.mm-sk-prev[open]>summary{border-bottom:1px dashed #EADFC0;margin-bottom:8px}
.mm-sk-prev img.full{display:block;width:100%;height:auto;border:1px solid #F0E4C6;border-radius:8px;background:#fff;margin:0 0 9px}
/* ✏️ 회의록 쓰기 카드의 손메모 칸 */
.mm-sk{margin-top:9px;border:1px solid #F0E2BE;background:#FFFDF7;border-radius:13px}
.mm-sk-bar{display:flex;align-items:center;gap:7px;width:100%;border:0;background:transparent;font-family:inherit;text-align:left;padding:9px 11px;cursor:pointer;border-radius:13px}
.mm-sk-bar:hover{background:#FFF9E8}
.mm-sk-bar b{font-size:12.5px;font-weight:800;color:#4A3818}
.mm-sk-bar .hint{font-size:11px;font-weight:600;color:#A08F6C;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mm-sk-bar .st{margin-left:auto;flex:0 0 auto;font-size:10.5px;font-weight:800;color:#8A6A15;background:#FFF3CE;border:1px solid #F0DFA8;border-radius:999px;padding:1px 7px;white-space:nowrap}
.mm-sk-bar .car{flex:0 0 auto;font-size:10px;color:#A08F6C;transition:transform .15s}
.mm-sk-bar[aria-expanded="true"] .car{transform:rotate(180deg)}
.mm-sk-body{padding:0 10px 10px}
.mm-sk-body[hidden]{display:none}
.mm-sk-stage{position:relative;height:300px;border:1px solid #EEE2C4;border-radius:12px;overflow:hidden;background:#FFFDF8;touch-action:none}
.mm-sk-stage canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
#mtSketchPaper{pointer-events:none}
#mtSketchCv{touch-action:none;cursor:crosshair}
.mm-sk-empty{position:absolute;inset:0;display:grid;place-items:center;pointer-events:none;font-size:12.5px;font-weight:700;color:#C3B48F;text-align:center;padding:0 18px}
.mm-sk-empty[hidden]{display:none}
.mm-sk-foot{margin-top:6px;font-size:11px;font-weight:600;color:var(--ink-4)}
/* 오늘 할 일 · 주간 일지에 붙는 출처 표시 */
.todo .src{flex:0 0 auto;font-size:10px;font-weight:800;color:#37744B;background:#EDF7EF;border:1px solid #CDE6D3;border-radius:999px;padding:1px 6px;letter-spacing:-.01em}
.wd-tasks{display:flex;flex-direction:column;gap:2px;margin-top:1px}
.wd-task{display:flex;align-items:flex-start;gap:4px;font-size:10.5px;font-weight:600;color:var(--ink-2);line-height:1.35;min-width:0}
.wd-task .cb{flex:0 0 auto;width:10px;height:10px;border-radius:3px;border:1.2px solid #DCCB9E;background:#fff;color:#fff;font-size:6.5px;line-height:1;display:grid;place-items:center;margin-top:2px}
.wd-task.done .cb{background:#7CC091;border-color:#7CC091}
.wd-task .tx{min-width:0;overflow-wrap:anywhere}
.wd-task.done .tx{color:var(--ink-4);text-decoration:line-through;text-decoration-color:#D8C9A6}
.wd-sec-task .wd-lbl{color:#8A6A15}
.wd-more{font-size:10px;font-weight:700;color:#A0917A;padding-left:14px}
@media (max-width:900px){ .mm-grid{grid-template-columns:1fr} }
@media (max-width:760px){
  .mm-meta{grid-template-columns:1fr}
  .mm-sub{grid-template-columns:1fr;gap:3px}
  .mm-sub>.lb{padding-top:0}
  .mm-card .mm-sub{grid-template-columns:1fr}
  .mm-card .mm-3{grid-template-columns:1fr}
  .mm-cell+.mm-cell{border-left:0;border-top:1px dashed #EFE2C2}
  .mm-follow-h .hint{display:none}
  .mm-addrow input[type=date]{flex:1 1 120px}
  .mm-todo{flex-wrap:wrap}
  .mm-todo .tx{white-space:normal;overflow:visible;text-overflow:clip;overflow-wrap:anywhere}
  .mm-sk-bar .hint{display:none}
  .mm-sk-stage{height:250px}
  .mm-addbtn{height:32px}
}
@media (max-width:480px){ .mm-card .mm-todo .lk{display:none} }
@media (max-width:430px){
  .wt-top .seg-butter{width:100%;justify-content:space-between}
  .wt-top .seg-butter button{padding:0 7px;font-size:12px;gap:4px}
}
"""

PANE = r"""    <!-- 🗣️ 회의록 — ① 안건 ② 논의 ③ 결정 ④ 후속 조치(역할 분담 · 할 일 · 향후 일정) + ✏️ 손메모(배치도·도식)
         할 일에 마감일정을 넣고 Enter 치면 그 날짜의 오늘·주간 일지 할 일로 이어집니다 -->
    <div class="wt-pane" data-wtpane="meet">
      <section class="card" id="mtEditor">
        <div class="card-head">
          <div class="card-title"><span class="ic">📝</span>회의록 쓰기 <span class="mm-draft" id="mtDraftBadge">작성 중</span></div>
          <div class="head-right">
            <button class="btn-mini ghost" id="mtReset" type="button">비우기</button>
            <button class="btn-primary" id="mtSaveBtn" type="button">저장</button>
          </div>
        </div>
        <div class="mm-meta">
          <input id="mtDate" type="date" aria-label="회의 날짜">
          <input id="mtTitle" type="text" maxlength="60" placeholder="회의 이름 (예: 12월 학년 협의회)" aria-label="회의 이름">
        </div>
        <div class="mm-grid">
          <div class="mm-block">
            <div class="mm-k"><span class="n">1</span>안건</div>
            <textarea class="mm-ta" id="mtAgenda" rows="2" placeholder="안건을 한 줄에 하나씩" aria-label="안건"></textarea>
          </div>
          <div class="mm-block">
            <div class="mm-k"><span class="n">2</span>논의</div>
            <textarea class="mm-ta" id="mtDiscuss" rows="2" placeholder="오간 이야기 · 의견" aria-label="논의"></textarea>
          </div>
          <div class="mm-block">
            <div class="mm-k"><span class="n">3</span>결정</div>
            <textarea class="mm-ta" id="mtDecision" rows="2" placeholder="정한 것" aria-label="결정"></textarea>
          </div>
        </div>
        <div class="mm-follow">
          <div class="mm-follow-h"><span class="n">4</span><b>후속 조치</b><span class="hint">할 일은 저장하면 마감일의 오늘·주간 일지 할 일로 들어가요</span></div>
          <div class="mm-sub">
            <div class="lb">👤 역할 분담</div>
            <div class="bd">
              <div class="mm-chips" id="mtRoles"></div>
              <div class="mm-addrow"><input id="mtRoleIn" type="text" maxlength="50" placeholder="누가 · 무엇을 (예: 김○○ · 모둠 배정)" aria-label="역할 분담"><button class="mm-addbtn" id="mtRoleAdd" type="button">추가</button><span class="mm-enter">Enter</span></div>
            </div>
          </div>
          <div class="mm-sub">
            <div class="lb">🔔 할 일</div>
            <div class="bd">
              <div class="mm-todos" id="mtTodos"></div>
              <div class="mm-addrow">
                <input id="mtTodoIn" type="text" maxlength="50" placeholder="내가 해야 하는 것 (예: 운영비 정산서 제출)" aria-label="할 일">
                <input id="mtTodoDue" type="date" aria-label="마감일정">
                <button class="mm-addbtn" id="mtTodoAdd" type="button">추가</button>
                <span class="mm-enter">Enter ↵</span>
              </div>
            </div>
          </div>
          <div class="mm-sub">
            <div class="lb">🗓️ 향후 일정</div>
            <div class="bd">
              <div class="mm-chips" id="mtPlans"></div>
              <div class="mm-addrow"><input id="mtPlanIn" type="text" maxlength="50" placeholder="다음 회의 · 추진 일정 (예: 12/18(금) 15:30 다음 협의회)" aria-label="향후 일정"><button class="mm-addbtn" id="mtPlanAdd" type="button">추가</button><span class="mm-enter">Enter</span></div>
            </div>
          </div>
        </div>
        <div class="mm-sk" id="mtSketchBox">
          <button class="mm-sk-bar" id="mtSketchBar" type="button" aria-expanded="false" aria-controls="mtSketchBody">
            <span aria-hidden="true">✏️</span><b>손메모</b><span class="hint">배치도 · 도식 — 필요할 때 펼쳐 그려요</span>
            <span class="st" id="mtSkState">접힘</span><span class="car" aria-hidden="true">▾</span>
          </button>
          <div class="mm-sk-body" id="mtSketchBody" hidden>
            <div class="memo-tools">
              <div class="tool-seg">
                <button class="tool on" type="button" data-mtool="pen">✏️ 펜</button>
                <button class="tool" type="button" data-mtool="hi" title="형광펜 — 굵고 반톱하게 칠합니다">🖍️ 형광펜</button>
                <button class="tool" type="button" data-mtool="eraser">🧽 지우개</button>
                <span class="tool-div" aria-hidden="true"></span>
                <button class="tool arrow" type="button" data-mundo="1" title="되돌리기 (한 획)" aria-label="손메모 되돌리기">↩</button>
                <button class="tool arrow" type="button" data-mredo="1" title="다시 하기" aria-label="손메모 다시 하기">↪</button>
                <span class="tool-div" aria-hidden="true"></span>
                <button class="tool danger" type="button" data-mclear="1">🗑️ 비우기</button>
                <span class="tool-div" aria-hidden="true"></span>
                <button class="tool penonly" id="mtSkPenOnly" type="button" aria-pressed="true">🖊️ S펜</button>
                <span class="tool-div" aria-hidden="true"></span>
                <span class="tool-color"><span class="color-dots" id="mtSkColors" role="group" aria-label="손메모 펜 색"></span></span>
                <span class="tool-div" aria-hidden="true"></span>
                <span class="tool-size" id="mtSkSizes" role="group" aria-label="손메모 펜 굵기">
                  <button class="tool psz on" type="button" data-msz="thin" aria-label="가는 선" title="가는 선"><svg width="18" height="12" viewBox="0 0 18 12"><line x1="2" y1="6" x2="16" y2="6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button>
                  <button class="tool psz" type="button" data-msz="mid" aria-label="보통 선" title="보통 선"><svg width="18" height="12" viewBox="0 0 18 12"><line x1="2" y1="6" x2="16" y2="6" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg></button>
                  <button class="tool psz" type="button" data-msz="thick" aria-label="굵은 선" title="굵은 선"><svg width="18" height="12" viewBox="0 0 18 12"><line x1="2" y1="6" x2="16" y2="6" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg></button>
                </span>
              </div>
            </div>
            <div class="mm-sk-stage" id="mtSketchStage">
              <canvas id="mtSketchPaper" aria-hidden="true"></canvas>
              <canvas id="mtSketchCv" aria-label="손메모 캔버스 — 배치도·도식을 그려요"></canvas>
              <div class="mm-sk-empty" id="mtSkEmpty">S펜이나 손가락으로 배치도 · 도식을 그려 보세요</div>
            </div>
            <div class="mm-sk-foot" id="mtSkInfo">그린 배치도·도식은 저장하면 이 회의록에 함께 담겨요.</div>
          </div>
        </div>
      </section>

      <section class="card" style="margin-top:14px">
        <div class="card-head">
          <div class="card-title"><span class="ic">🗣️</span>회의록 · 업무 메모 <span class="muted" id="mtCount">0건</span></div>
          <div class="head-right">
            <label class="field-search">🔍<input id="mtSearch" type="text" placeholder="날짜 · 회의 이름 · 내용으로 찾기" aria-label="회의 검색"></label>
          </div>
        </div>
        <div class="mt-list" id="mtList"></div>
      </section>
    </div>

"""

src = patch("css", "  #view-today .today-bottom{margin-bottom:0}\n}\n\n</style>\n<script>",
            "  #view-today .today-bottom{margin-bottom:0}\n}\n" + CSS + "\n</style>\n<script>")

start = src.index("    <!-- 🗣️ 회의 — 오늘 탭 💼 업무 메모를 날짜별로 그대로 모아 보여 주고, 회의 기록도 직접 쌓아요 -->")
end = src.index("    <!-- 💰 예산 — 항목별 배정액 · 지출 내역(구매처 포함) -->")
src = src[:start] + PANE + src[end:]

SRC.write_text(src, encoding="utf-8")
print("pane+css ok", len(src))
