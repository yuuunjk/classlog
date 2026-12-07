# v3.7.0 — 회의록 JS 모듈(4칸 · 할 일 연동 · 손메모) · 바인딩 · 일지 연동 · 클라우드 병합
import pathlib, sys

ROOT = pathlib.Path("/workspace")
SRC = ROOT / "work/classlog-repo/index.html"
src = SRC.read_text(encoding="utf-8")


def patch(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("anchor '%s' count=%d" % (name, n))
    src = src.replace(old, new)


JS = r"""  /* ---------- 🗣️ 회의 — 오늘 탭 💼 업무 메모 + 회의록 4칸(안건·논의·결정·후속 조치) ---------- */
  var mtQ = "";
  function mtDateLabel(k){
    var d = parseISO(k);
    return k.slice(0,4) + "." + pad(d.getMonth()+1) + "." + pad(d.getDate()) + " (" + DOW[d.getDay()] + ")";
  }
  /* 마감일정 — 12/9(수) 처럼 짧게 */
  function mmNoDate(k){
    if(!/^\d{4}-\d{2}-\d{2}$/.test(String(k || ""))) return "마감 없음";
    var d = parseISO(k);
    return (d.getMonth()+1) + "/" + d.getDate() + "(" + DOW[d.getDay()] + ")";
  }
  function mmDueOK(k){ return /^\d{4}-\d{2}-\d{2}$/.test(String(k || "")); }
  function mmInk(m){
    try{ return hasVisibleStrokes(m && m.sketch, 520, 240); }catch(e){ return false; }
  }
  /* 4칸으로 나누기 전의 옛 기록(body 만 있는 회의록)과 구분합니다 */
  function mmIsStructured(m){
    if(!m) return false;
    return !!(String(m.agenda || "").trim() || String(m.discuss || "").trim() || String(m.decision || "").trim()
      || (Array.isArray(m.roles) && m.roles.length) || (Array.isArray(m.todos) && m.todos.length)
      || (Array.isArray(m.plans) && m.plans.length) || mmInk(m));
  }
  function mmFindMeeting(id){
    var list = (DB && Array.isArray(DB.meetings)) ? DB.meetings : [];
    for(var i = 0; i < list.length; i++){ if(String(list[i].id) === String(id)) return list[i]; }
    return null;
  }
  /* 할 일의 완료 표시는 일지(DB.days) 쪽을 먼저 봅니다 — 회의록 카드와 일지가 같은 상태로 보이게 */
  function mmTodoState(m, t){
    var rec = DB.days && DB.days[t && t.due];
    if(rec && Array.isArray(rec.tasks)){
      for(var i = 0; i < rec.tasks.length; i++){
        var x = rec.tasks[i];
        if(x && x.src === "회의" && String(x.mid) === String(m.id) && String(x.tid) === String(t.id)) return !!x.done;
      }
    }
    return !!(t && t.done);
  }
  /* 회의록 한 장을 글로 — 검색과 영구 보관본(.html)이 4칸을 그대로 담습니다 */
  function mmPlainText(m){
    if(!m) return "";
    if(!mmIsStructured(m)) return String(m.body || "");
    var out = [];
    function blk(k, v){ v = String(v || "").trim(); if(v) out.push(k + "\n" + v); }
    blk("① 안건", m.agenda); blk("② 논의", m.discuss); blk("③ 결정", m.decision);
    var f = [];
    (m.roles || []).forEach(function(r){ f.push("👤 " + (r.who || "나") + (r.task ? " — " + r.task : "")); });
    (m.todos || []).forEach(function(t){ f.push("🔔 " + t.t + " (" + mmNoDate(t.due) + ")" + (mmTodoState(m, t) ? " ✓" : "")); });
    (m.plans || []).forEach(function(pl){ f.push("🗓️ " + pl); });
    if(f.length) out.push("④ 후속 조치\n" + f.join("\n"));
    if(mmInk(m)) out.push("✏️ 손메모 (배치도·도식) 있음");
    return out.join("\n\n");
  }
  function workMemoItems(){
    var out = [];
    Object.keys(DB.days || {}).forEach(function(day){
      var rec = DB.days[day];
      if(!rec || !rec.work) return;
      var m = String(rec.work.memo || "");
      var ink = Array.isArray(rec.work.strokes) && rec.work.strokes.length;
      if(!m.trim() && !ink) return;
      out.push({kind:"work", key:"w:" + day, date:day, text:m, ink:ink,
                strokes:(ink ? rec.work.strokes : null)});
    });
    return out;
  }
  function meetingItems(){
    return (Array.isArray(DB.meetings) ? DB.meetings : []).map(function(m){
      return {kind:"meet", key:"m:" + m.id, date:m.date || TODAY_ISO, title:m.title || "",
              text:mmPlainText(m), item:m};
    });
  }
  function mtAll(){ return workMemoItems().concat(meetingItems()); }
  function mmCell(label, text){
    var v = String(text || "").trim();
    return '<div class="mm-cell"><div class="k">' + label + '</div>' +
      (v ? '<p>' + esc(v) + '</p>' : '<p class="none">—</p>') + '</div>';
  }
  function mmSketchPrev(m){
    if(!mmInk(m)) return "";
    var thumb = strokesThumb(m.sketch, 300, 96);
    var full = strokesThumb(m.sketch, 1040, 470);
    if(!thumb && !full) return "";
    return '<details class="mm-sk-prev"><summary><span>✏️ 손메모</span><span class="hint">눌러서 펼쳐 보기</span>' +
      (thumb ? '<img class="thumb" src="' + thumb + '" alt="">' : '<span class="car" aria-hidden="true">▾</span>') +
      '</summary>' + (full ? '<img class="full" src="' + full + '" alt="' + esc((m.title || "회의") + " 손메모") + '">' : '') +
      '</details>';
  }
  function mmMeetCard(x){
    var m = x.item;
    var acts = '<span class="mt-acts">' +
      '<button class="icon-btn" data-mtedit="' + esc(x.key) + '" type="button" title="불러와 고치기" aria-label="수정">✏️</button>' +
      '<button class="icon-btn" data-mtdel="' + esc(x.key) + '" type="button" title="삭제" aria-label="삭제">✕</button></span>';
    var head = '<div class="mt-itop"><span class="mt-badge meet">🗣️ 회의 기록</span>' +
      '<span class="mt-date">' + esc(mtDateLabel(x.date)) + '</span>' +
      (x.title ? '<span class="mt-title">' + esc(x.title) + '</span>' : '') + acts + '</div>';
    if(!mmIsStructured(m)){
      return '<article class="mt-item mm-card" data-mtkey="' + esc(x.key) + '">' + head +
        '<div class="mt-body-wrap">' + (String(m.body || "").trim() ? '<p class="mt-body">' + esc(m.body) + '</p>' : '') + '</div>' +
        '<div class="mm-legacy">자유 기록 · 4칸으로 나누기 전에 적은 회의록이에요</div></article>';
    }
    var roles = Array.isArray(m.roles) ? m.roles : [];
    var todos = Array.isArray(m.todos) ? m.todos : [];
    var plans = Array.isArray(m.plans) ? m.plans : [];
    var h = '<div class="mm-3">' + mmCell("안건", m.agenda) + mmCell("논의", m.discuss) + mmCell("결정", m.decision) + '</div>';
    if(roles.length || todos.length || plans.length){
      h += '<div class="mm-follow"><div class="mm-follow-h"><b>후속 조치</b></div>';
      if(roles.length){
        h += '<div class="mm-sub"><div class="lb">👤 역할 분담</div><div class="bd"><div class="mm-chips">' +
          roles.map(function(r){
            return '<span class="mm-chip"><b>' + esc(r.who || "나") + '</b>' +
              (r.task ? '<span class="sep">·</span><span class="ct">' + esc(r.task) + '</span>' : '') + '</span>';
          }).join("") + '</div></div></div>';
      }
      if(todos.length){
        var doneN = 0;
        h += '<div class="mm-sub"><div class="lb">🔔 할 일</div><div class="bd"><div class="mm-todos">' +
          todos.map(function(t){
            var done = mmTodoState(m, t);
            if(done) doneN++;
            var link = mmDueOK(t.due);
            return '<div class="mm-todo' + (done ? " done" : "") + '">' +
              '<button class="cb' + (done ? " on" : "") + '" type="button" data-mmtoggle="' + esc(m.id + "|" + t.id) + '" aria-pressed="' + done + '" aria-label="' + esc(t.t) + ' 완료">' + (done ? "✓" : "") + '</button>' +
              '<span class="tx" title="' + esc(t.t) + '">' + esc(t.t) + '</span>' +
              '<span class="rr"><span class="due">📅 ' + esc(mmNoDate(t.due)) + '</span>' +
              '<span class="lk' + (link ? "" : " off") + '">' + (link ? (done ? "완료" : "일지 연동") : "마감일정 없음") + '</span></span></div>';
          }).join("") + '</div></div></div>';
        var dues = [];
        todos.forEach(function(t){ if(mmDueOK(t.due) && dues.indexOf(t.due) < 0) dues.push(t.due); });
        dues.sort();
        if(dues.length){
          h += '<div class="mm-link">🔗 오늘·주간 일지 할 일 ' + todos.length + '개 · ' + dues.map(mmNoDate).join(" · ") +
            (doneN ? ' · ' + doneN + '개 완료' : '') + '</div>';
        }
      }
      if(plans.length){
        h += '<div class="mm-sub"><div class="lb">🗓️ 향후 일정</div><div class="bd"><div class="mm-chips">' +
          plans.map(function(p){ return '<span class="mm-chip"><span class="ct">📅 ' + esc(p) + '</span></span>'; }).join("") +
          '</div></div></div>';
      }
      h += '</div>';
    }
    h += mmSketchPrev(m);
    return '<article class="mt-item mm-card" data-mtkey="' + esc(x.key) + '">' + head + h + '</article>';
  }
  function mmWorkCard(x){
    return '<article class="mt-item work" data-mtkey="' + esc(x.key) + '">' +
      '<div class="mt-itop"><span class="mt-badge work">💼 업무 메모</span>' +
      '<span class="mt-date">' + esc(mtDateLabel(x.date)) + '</span><span class="mt-acts"></span></div>' +
      '<div class="mt-body-wrap">' + (String(x.text || "").trim() ? '<p class="mt-body">' + esc(x.text) + '</p>' : '') +
      (x.strokes && x.strokes.length ? '<img class="mt-ink" src="' + strokesThumb(x.strokes, 520, 190) + '" alt="' + esc(mtDateLabel(x.date)) + ' 손글씨 메모">' : '') +
      '</div></article>';
  }
  function mmSearchHay(x){
    var m = x.item || {};
    return [x.date, x.title || "", x.text || ""].join(" ") + " " +
      [m.agenda, m.discuss, m.decision].join(" ") + " " +
      (Array.isArray(m.roles) ? m.roles.map(function(r){ return (r.who || "") + " " + (r.task || ""); }).join(" ") : "") + " " +
      (Array.isArray(m.todos) ? m.todos.map(function(t){ return t.t; }).join(" ") : "") + " " +
      (Array.isArray(m.plans) ? m.plans.join(" ") : "");
  }
  function renderMeetings(){
    var host = $("#mtList");
    if(!host) return;
    var all = mtAll();
    if($("#mtCount")) $("#mtCount").textContent = all.length + "건";
    var q = String(mtQ || "").trim().toLowerCase();
    var list = all.slice().sort(function(a, b){
      if(a.date !== b.date) return a.date < b.date ? 1 : -1;
      return a.kind === b.kind ? 0 : (a.kind === "work" ? -1 : 1);
    });
    if(q){
      list = list.filter(function(x){ return mmSearchHay(x).toLowerCase().indexOf(q) >= 0; });
    }
    if(!list.length){
      host.innerHTML = '<div class="mt-empty">' + (q ? "찾는 회의록이 없어요." :
        "아직 모인 기록이 없어요.<br>위 <b>회의록 쓰기</b>에서 안건·논의·결정을 적고 <b>저장</b>을 누르면 여기에 쌓여요.<br>오늘 탭의 <b>💼 업무 메모</b>도 날짜별로 여기 모입니다.") + '</div>';
      return;
    }
    host.innerHTML = list.map(function(x){ return x.kind === "work" ? mmWorkCard(x) : mmMeetCard(x); }).join("");
  }
  function mtFindItem(key){
    var list = mtAll();
    for(var i = 0; i < list.length; i++){ if(list[i].key === key) return list[i]; }
    return null;
  }

  /* ---------- 회의록 쓰기 — 4칸 + 할 일/마감일정 → 일지 연동 ---------- */
  var mmRoles = [], mmTodos = [], mmPlans = [], mmEditId = null, mmDirty = false;
  function mmId(p){ return p + Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }
  function mmBadge(){
    var el = $("#mtDraftBadge");
    if(el) el.textContent = (mmEditId ? "고치는 중" : "작성 중") + (mmDirty ? " · 저장 전" : "");
  }
  function mmMarkDirty(){ mmDirty = true; mmBadge(); }
  function mmDueISO(add){
    var d = parseISO(TODAY_ISO);
    d.setDate(d.getDate() + (add || 0));
    return iso(d);
  }
  function mmDraftDirty(){
    if(mmEditId) return true;                     /* 고치는 중이면 늘 지킬 것이 있어요 */
    if(String(($("#mtTitle") || {}).value || "").trim()) return true;
    if(["#mtAgenda", "#mtDiscuss", "#mtDecision"].some(function(s){ return String(($(s) || {}).value || "").trim(); })) return true;
    return !!(mmRoles.length || mmTodos.length || mmPlans.length || mskVisible());
  }
  function mmRenderDraft(){
    var r = $("#mtRoles"), t = $("#mtTodos"), p = $("#mtPlans");
    if(r){
      r.innerHTML = mmRoles.map(function(x, i){
        return '<span class="mm-chip"><b>' + esc(x.who || "나") + '</b>' +
          (x.task ? '<span class="sep">·</span><span class="ct">' + esc(x.task) + '</span>' : '') +
          '<button class="x" type="button" data-mmx="role:' + i + '" aria-label="역할 삭제">✕</button></span>';
      }).join("") || '<span class="mm-chip none"><span class="ct">아직 없어요</span></span>';
    }
    if(t){
      t.innerHTML = mmTodos.map(function(x, i){
        var link = mmDueOK(x.due);
        return '<div class="mm-todo' + (x.done ? " done" : "") + '">' +
          '<button class="cb' + (x.done ? " on" : "") + '" type="button" data-mmx="tdone:' + i + '" aria-pressed="' + !!x.done + '" aria-label="' + esc(x.t) + ' 완료">' + (x.done ? "✓" : "") + '</button>' +
          '<span class="tx" title="' + esc(x.t) + '">' + esc(x.t) + '</span>' +
          '<span class="rr"><span class="due">📅 ' + esc(mmNoDate(x.due)) + '</span>' +
          '<span class="lk' + (link ? "" : " off") + '">' + (link ? "일지 연동" : "마감일정 없음") + '</span>' +
          '<button class="x" type="button" data-mmx="tdel:' + i + '" aria-label="할 일 삭제">✕</button></span></div>';
      }).join("");
    }
    if(p){
      p.innerHTML = mmPlans.map(function(x, i){
        return '<span class="mm-chip"><span class="ct">📅 ' + esc(x) + '</span>' +
          '<button class="x" type="button" data-mmx="pdel:' + i + '" aria-label="일정 삭제">✕</button></span>';
      }).join("") || '<span class="mm-chip none"><span class="ct">아직 없어요</span></span>';
    }
    mmBadge();
  }
  function mmGrow(el){
    if(!el) return;
    el.style.height = "auto";
    el.style.height = Math.max(76, el.scrollHeight) + "px";
  }
  function mmGrowAll(){
    $$("#mtEditor .mm-ta").forEach(mmGrow);
  }
  function mmDraftReset(){
    mmEditId = null; mmDirty = false;
    mmRoles = []; mmTodos = []; mmPlans = [];
    if($("#mtTitle")) $("#mtTitle").value = "";
    ["#mtAgenda", "#mtDiscuss", "#mtDecision"].forEach(function(s){ if($(s)) $(s).value = ""; });
    if($("#mtDate")) $("#mtDate").value = TODAY_ISO;
    if($("#mtTodoDue")) $("#mtTodoDue").value = TODAY_ISO;
    mskLoad([]);
    mmRenderDraft();
    mmGrowAll();
  }
  function mmAddRole(){
    var inp = $("#mtRoleIn"); if(!inp) return;
    var v = String(inp.value || "").trim();
    if(!v) return;
    var parts = v.split(/\s*[·:]\s*/);
    mmRoles.push(parts.length > 1 && parts[0].length <= 8 ? {who:parts[0], task:parts.slice(1).join(" · ")} : {who:"", task:v});
    inp.value = "";
    mmRenderDraft();
    mmMarkDirty();
  }
  function mmAddTodo(){
    var inp = $("#mtTodoIn"); if(!inp) return;
    var t = String(inp.value || "").trim();
    if(!t) return;
    var due = ($("#mtTodoDue") && $("#mtTodoDue").value) || TODAY_ISO;
    mmTodos.push({id:mmId("td"), t:t, due:due, done:false});
    inp.value = "";
    mmRenderDraft();
    mmMarkDirty();
    toast("📅 " + mmNoDate(due) + " 일지 할 일로 이어 붙였어요.");
    inp.focus();
  }
  function mmAddPlan(){
    var inp = $("#mtPlanIn"); if(!inp) return;
    var v = String(inp.value || "").trim();
    if(!v) return;
    mmPlans.push(v);
    inp.value = "";
    mmRenderDraft();
    mmMarkDirty();
  }
  function mmLoadMeeting(m){
    mmEditId = m.id; mmDirty = false;
    if($("#mtDate")) $("#mtDate").value = m.date || TODAY_ISO;
    if($("#mtTitle")) $("#mtTitle").value = m.title || "";
    if($("#mtAgenda")) $("#mtAgenda").value = m.agenda || "";
    if($("#mtDiscuss")) $("#mtDiscuss").value = m.discuss || "";
    /* 옛 자유 기록은 ‘결정’ 칸으로 불러와 이어서 고칩니다 */
    if($("#mtDecision")) $("#mtDecision").value = m.decision || (mmIsStructured(m) ? "" : (m.body || ""));
    mmRoles = (m.roles || []).map(function(r){ return {who:r.who || "", task:r.task || ""}; });
    mmTodos = (m.todos || []).map(function(t){
      return {id:t.id || mmId("td"), t:t.t, due:t.due || "", done:mmTodoState(m, t)};
    });
    mmPlans = (m.plans || []).slice();
    mmRenderDraft();
    mmGrowAll();
    mskLoad(m.sketch || []);
    mmBadge();
    if($("#mtEditor") && $("#mtEditor").scrollIntoView) $("#mtEditor").scrollIntoView({block:"start", behavior:"smooth"});
  }
  /* 저장된 할 일을 그 마감일의 일지(DB.days[date].tasks)로 — 지운 할 일·바뀐 마감일은 옛 줄을 걷어냅니다 */
  function mmSyncTodos(m){
    if(!Array.isArray(DB.meetings)) DB.meetings = [];
    (m.todos || []).forEach(function(t){
      if(!mmDueOK(t.due)) return;
      var rec = DB.days[t.due] || blankDay();
      DB.days[t.due] = rec;
      if(!Array.isArray(rec.tasks)) rec.tasks = [];
      rec.tasks = rec.tasks.filter(function(x){ return !(x && x.src === "회의" && String(x.mid) === String(m.id) && String(x.tid) === String(t.id)); });
      rec.tasks.push({t:t.t, tm:"", done:!!t.done, src:"회의", mid:m.id, tid:t.id});
    });
    var keep = {};
    (m.todos || []).forEach(function(t){ keep[t.due + "|" + t.id] = 1; });
    Object.keys(DB.days || {}).forEach(function(day){
      var rec = DB.days[day];
      if(!rec || !Array.isArray(rec.tasks)) return;
      rec.tasks = rec.tasks.filter(function(x){ return !(x && x.src === "회의" && String(x.mid) === String(m.id) && !keep[day + "|" + x.tid]); });
    });
  }
  function mmSaveMeeting(){
    var d = ($("#mtDate") && $("#mtDate").value) || TODAY_ISO;
    var title = String(($("#mtTitle") && $("#mtTitle").value) || "").trim();
    var agenda = String(($("#mtAgenda") && $("#mtAgenda").value) || "").trim();
    var discuss = String(($("#mtDiscuss") && $("#mtDiscuss").value) || "").trim();
    var decision = String(($("#mtDecision") && $("#mtDecision").value) || "").trim();
    if(!title && !agenda && !discuss && !decision && !mmTodos.length && !mskVisible()){
      toast("회의 이름이나 내용을 적어 주세요."); return;
    }
    if(!Array.isArray(DB.meetings)) DB.meetings = [];
    var m = mmEditId ? mmFindMeeting(mmEditId) : null;
    if(!m){ m = {id:mmId("mt"), madeAt:Date.now()}; DB.meetings.push(m); }
    m.date = d;
    m.title = title || "회의록";
    m.agenda = agenda; m.discuss = discuss; m.decision = decision;
    m.roles = mmRoles.map(function(r){ return {who:r.who, task:r.task}; });
    m.todos = mmTodos.map(function(t){
      return {id:t.id || mmId("td"), t:t.t, due:mmDueOK(t.due) ? t.due : "", done:!!t.done};
    });
    m.plans = mmPlans.slice();
    m.sketch = mskVisible() ? clone(MSK.strokes) : [];
    mmSyncTodos(m);
    save();
    var sent = m.todos.filter(function(t){ return mmDueOK(t.due); });
    var dues = [];
    sent.forEach(function(t){ if(dues.indexOf(t.due) < 0) dues.push(t.due); });
    dues.sort();
    mmDraftReset();
    renderMeetings(); renderTasks(); renderWeek();
    toast("🗣️ 회의록을 저장했어요" + (sent.length ? " · 할 일 " + sent.length + "개를 " + dues.map(mmNoDate).join(" · ") + " 일지로 보냈어요" : "."));
  }
  function mmInitDraft(){
    if($("#mtDate") && !$("#mtDate").value) $("#mtDate").value = TODAY_ISO;
    if($("#mtTodoDue") && !$("#mtTodoDue").value) $("#mtTodoDue").value = TODAY_ISO;
    mmRenderDraft();
    mmGrowAll();
    if(document.fonts && document.fonts.ready && document.fonts.ready.then){
      document.fonts.ready.then(function(){ mmGrowAll(); });
    }
  }

  /* ---------- 일지 ↔ 회의록 — 완료 체크·이름·삭제를 서로 맞춥니다 ---------- */
  function mmTaskLink(t){ return !!(t && t.src === "회의" && t.mid != null && t.tid != null); }
  function mmTaskSyncDone(t){
    if(!mmTaskLink(t)) return;
    var m = mmFindMeeting(t.mid); if(!m) return;
    (m.todos || []).forEach(function(x){ if(String(x.id) === String(t.tid)) x.done = !!t.done; });
  }
  function mmTaskSyncText(t){
    if(!mmTaskLink(t)) return;
    var m = mmFindMeeting(t.mid); if(!m) return;
    var v = String(t.t || "").trim();
    if(!v) return;
    (m.todos || []).forEach(function(x){ if(String(x.id) === String(t.tid)) x.t = v; });
  }
  function mmTaskUnlink(t){
    if(!mmTaskLink(t)) return;
    var m = mmFindMeeting(t.mid); if(!m) return;
    m.todos = (m.todos || []).filter(function(x){ return String(x.id) !== String(t.tid); });
  }
  function mmPullDayTasks(rec){
    ((rec && rec.tasks) || []).forEach(function(t){
      if(!mmTaskLink(t)) return;
      mmTaskSyncDone(t);
      mmTaskSyncText(t);
    });
  }

  /* ---------- ✏️ 회의록 손메모 — 배치도·도식 (S펜 · 형광펜 · 지우개) ---------- */
  var MSK = {open:false, tool:"pen", color:"#4a4a4a", size:"thin", penOnly:true,
             strokes:[], redo:[], cv:null, paper:null, ctx:null,
             drawing:false, last:null, cur:null, hoverEraseAt:0};
  var MSK_COLORS = ["#4a4a4a", "#C0392B", "#2F4D8A"];
  var MSK_HI = "rgba(255,211,74,.34)";
  function mskVisible(){ try{ return hasVisibleStrokes(MSK.strokes, 520, 240); }catch(e){ return false; } }
  function mskWidthPx(e){
    var base = MSK.size === "thick" ? 4.8 : (MSK.size === "mid" ? 2.8 : 1.6);
    if(e && e.pointerType === "pen" && e.pressure) return Math.max(1.0, base * (0.7 + 0.7 * e.pressure));
    return base;
  }
  function mskHiWidth(){ return MSK.size === "thick" ? 20 : (MSK.size === "mid" ? 15 : 11); }
  function mskSyncTools(){
    var c = $("#mtSkColors");
    if(c) c.innerHTML = MSK_COLORS.map(function(col){
      return '<button class="cdot' + (MSK.color === col ? " on" : "") + '" type="button" data-mcolor="' + col + '" style="background:' + col + '" aria-label="펜 색 ' + col + '"></button>';
    }).join("");
    $$("#mtSketchBox [data-mtool]").forEach(function(b){ b.classList.toggle("on", b.dataset.mtool === MSK.tool); });
    $$("#mtSkSizes .psz").forEach(function(b){ b.classList.toggle("on", b.dataset.msz === MSK.size); });
    if($("#mtSkPenOnly")){
      $("#mtSkPenOnly").textContent = MSK.penOnly ? "🖊️ S펜" : "✋ 손터치";
      $("#mtSkPenOnly").setAttribute("aria-pressed", MSK.penOnly ? "true" : "false");
    }
    if($("#mtSkEmpty")) $("#mtSkEmpty").hidden = mskVisible();
    if($("#mtSketchBar")) $("#mtSketchBar").setAttribute("aria-expanded", MSK.open ? "true" : "false");
    if($("#mtSkState")){
      var ink = mskVisible();
      $("#mtSkState").textContent = MSK.open ? (ink ? "펼침 · 그린 손메모 있음" : "펼침") : (ink ? "있음 · 펼치기" : "접힘");
    }
  }
  function mskPaper(){
    if(!MSK.paper) return;
    var r = MSK.paper.getBoundingClientRect();
    if(r.width < 2 || r.height < 2) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var g = MSK.paper.getContext("2d");
    if(!g) return;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, r.width, r.height);
    g.fillStyle = "#FFFDF8"; g.fillRect(0, 0, r.width, r.height);
    g.strokeStyle = "rgba(186,164,116,.22)"; g.lineWidth = 1;
    for(var x = 28; x < r.width; x += 28){ g.beginPath(); g.moveTo(x + .5, 0); g.lineTo(x + .5, r.height); g.stroke(); }
    for(var y = 28; y < r.height; y += 28){ g.beginPath(); g.moveTo(0, y + .5); g.lineTo(r.width, y + .5); g.stroke(); }
  }
  function mskRedraw(){
    if(!MSK.cv || !MSK.ctx) return;
    var W = MSK.cv.clientWidth, H = MSK.cv.clientHeight;
    if(!W || !H) return;
    paintStrokes(MSK.ctx, MSK.strokes, W, H);
  }
  function mskFit(){
    var stage = $("#mtSketchStage");
    if(!stage || !MSK.cv) return;
    var r = stage.getBoundingClientRect();
    if(r.width < 2 || r.height < 2) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    [MSK.cv, MSK.paper].forEach(function(c){
      if(!c) return;
      c.width = Math.round(r.width * dpr); c.height = Math.round(r.height * dpr);
      c.style.width = r.width + "px"; c.style.height = r.height + "px";
    });
    MSK.ctx = MSK.cv.getContext("2d");
    if(MSK.ctx){ MSK.ctx.setTransform(dpr, 0, 0, dpr, 0, 0); MSK.ctx.lineCap = "round"; MSK.ctx.lineJoin = "round"; }
    mskPaper();
    mskRedraw();
    mskSyncTools();
  }
  function mskToggle(force){
    MSK.open = (force === undefined) ? !MSK.open : !!force;
    if($("#mtSketchBody")) $("#mtSketchBody").hidden = !MSK.open;
    mskSyncTools();
    if(MSK.open){
      requestAnimationFrame(mskFit);
      setTimeout(mskFit, 70);
      setTimeout(mskFit, 240);
    }
  }
  function mskLoad(strokes){
    MSK.strokes = Array.isArray(strokes) ? clone(strokes) : [];
    MSK.redo = [];
    var ink = mskVisible();
    MSK.open = ink;                       /* 이미 그려 둔 손메모가 있으면 펼쳐서 보여 줘요 */
    if($("#mtSketchBody")) $("#mtSketchBody").hidden = !MSK.open;
    mskSyncTools();
    if(MSK.open){ requestAnimationFrame(mskFit); setTimeout(mskFit, 80); }
    else mskRedraw();
  }
  function mskPt(e){
    var r = MSK.cv.getBoundingClientRect();
    var p = e.touches ? e.touches[0] : e;
    var x = p.clientX - r.left, y = p.clientY - r.top;
    return {x:x, y:y, nx:(r.width ? x / r.width : 0), ny:(r.height ? y / r.height : 0)};
  }
  function mskDown(e){
    if(!MSK.cv) return;
    var penErase = isEraseInput(e);
    if(!penErase && e.pointerType === "pen" && MSK.hoverEraseAt && (Date.now() - MSK.hoverEraseAt) <= 250) penErase = true;
    if(MSK.penOnly && !penErase && e.pointerType !== "pen" && e.pointerType !== "mouse") return;
    MSK.drawing = true;
    var p = mskPt(e);
    MSK.last = p;
    var W = MSK.cv.clientWidth;
    var erase = MSK.tool === "eraser" || penErase;
    var hi = !erase && MSK.tool === "hi";
    var wPx = erase ? 18 : (hi ? mskHiWidth() : mskWidthPx(e));
    MSK.cur = {pts:[[p.nx, p.ny, W ? wPx / W : .005]],
               color: erase ? "#000000" : (hi ? MSK_HI : MSK.color),
               w: W ? wPx / W : .005, erase:erase, hi:hi};
    MSK.strokes.push(MSK.cur);
    try{ MSK.cv.setPointerCapture(e.pointerId); }catch(err){}
    e.preventDefault();
  }
  function mskMove(e){
    if(!MSK.cv) return;
    if(!MSK.drawing){
      if(e && (isEraseInput(e) || (e.pointerType === "pen" && e.button === 2))) MSK.hoverEraseAt = Date.now();
      return;
    }
    if(isEraseInput(e) && MSK.cur && !MSK.cur.erase){ MSK.cur.erase = true; MSK.cur.color = "#000000"; }
    var p = mskPt(e), a = MSK.last, b = p;
    if(!a) a = b;
    var W = MSK.cv.clientWidth;
    var erase = MSK.tool === "eraser" || (MSK.cur && MSK.cur.erase);
    var hi = !erase && MSK.cur && MSK.cur.hi;
    var wPx = erase ? 18 : (hi ? mskHiWidth() : mskWidthPx(e));
    if(MSK.ctx){
      MSK.ctx.globalCompositeOperation = erase ? "destination-out" : "source-over";
      MSK.ctx.strokeStyle = erase ? "rgba(0,0,0,1)" : (hi ? MSK_HI : MSK.color);
      MSK.ctx.lineWidth = Math.max(1, wPx);
      MSK.ctx.beginPath(); MSK.ctx.moveTo(a.x, a.y); MSK.ctx.lineTo(b.x, b.y); MSK.ctx.stroke();
      MSK.ctx.globalCompositeOperation = "source-over";
    }
    if(MSK.cur){
      MSK.cur.pts.push([b.nx, b.ny, W ? wPx / W : .006]);
      MSK.cur.w = W ? wPx / W : .006;
    }
    MSK.last = p;
    e.preventDefault();
  }
  function mskUp(){
    if(MSK.drawing && MSK.cur){
      var st = MSK.cur;
      MSK.cur = null;
      if(!st.pts.length) MSK.strokes.pop();
      else { MSK.redo = []; mmMarkDirty(); }
    }
    MSK.drawing = false; MSK.last = null;
    mskSyncTools();
  }
  function mskUndo(){
    if(!MSK.strokes.length){ toast("되돌릴 손메모가 없어요."); return; }
    MSK.redo.push(MSK.strokes.pop());
    mskRedraw(); mskSyncTools(); mmMarkDirty();
  }
  function mskRedo(){
    if(!MSK.redo.length){ toast("다시 그릴 손메모가 없어요."); return; }
    MSK.strokes.push(MSK.redo.pop());
    mskRedraw(); mskSyncTools(); mmMarkDirty();
  }
  function mskInit(){
    MSK.cv = $("#mtSketchCv"); MSK.paper = $("#mtSketchPaper");
    if(!MSK.cv) return;
    mskSyncTools();
    MSK.cv.addEventListener("pointerdown", mskDown);
    MSK.cv.addEventListener("pointermove", mskMove);
    MSK.cv.addEventListener("pointerup", mskUp);
    MSK.cv.addEventListener("pointercancel", function(e){
      try{ if(e && e.pointerId != null && MSK.cv.hasPointerCapture && MSK.cv.hasPointerCapture(e.pointerId)) MSK.cv.releasePointerCapture(e.pointerId); }catch(err){}
      mskUp();
    });
    MSK.cv.addEventListener("pointerleave", function(){ if(MSK.drawing) mskUp(); });
    MSK.cv.addEventListener("contextmenu", function(e){ e.preventDefault(); }, {passive:false});
    window.addEventListener("resize", function(){ if(MSK.open) setTimeout(mskFit, 80); });
    if($("#mtSketchBar")) $("#mtSketchBar").addEventListener("click", function(){ mskToggle(); });
    if($("#mtSketchBox")) $("#mtSketchBox").addEventListener("click", function(e){
      var tl = e.target.closest("[data-mtool]");
      if(tl){ MSK.tool = tl.dataset.mtool; mskSyncTools(); return; }
      var col = e.target.closest("[data-mcolor]");
      if(col){ MSK.color = col.dataset.mcolor; MSK.tool = "pen"; mskSyncTools(); return; }
      var sz = e.target.closest("[data-msz]");
      if(sz){ MSK.size = sz.dataset.msz; mskSyncTools(); return; }
      if(e.target.closest("[data-mundo]")){ mskUndo(); return; }
      if(e.target.closest("[data-mredo]")){ mskRedo(); return; }
      if(e.target.closest("#mtSkPenOnly")){
        MSK.penOnly = !MSK.penOnly; mskSyncTools();
        toast(MSK.penOnly ? "S펜으로만 그릴 수 있어요. 손바닥이 닿아도 괜찮아요." : "손가락으로도 그릴 수 있어요.");
        return;
      }
      if(e.target.closest("[data-mclear]")){
        if(!MSK.strokes.length){ toast("지울 손메모가 없어요."); return; }
        askConfirm("손메모 지우기", "이 회의록에 그린 배치도·도식을 모두 지웁니다.", function(){
          MSK.strokes = []; MSK.redo = [];
          mskRedraw(); mskSyncTools(); mmMarkDirty();
          toast("손메모를 지웠어요. 저장하면 빈 손메모로 남아요.");
        }, "지우기");
        return;
      }
    });
  }

"""

start = src.index("  /* ---------- 🗣️ 회의 — 오늘 탭 💼 업무 메모 + 직접 적은 회의 기록 ---------- */")
end = src.index("  /* ---------- 💰 예산 ---------- */")
src = src[:start] + JS + src[end:]

BIND = r"""    /* 🗣️ 회의록 — 4칸 쓰기 · 할 일 Enter 추가 · ✏️ 손메모 · 목록 */
    if($("#mtSearch")) $("#mtSearch").addEventListener("input", function(){ mtQ = this.value; renderMeetings(); });
    if($("#mtSaveBtn")) $("#mtSaveBtn").addEventListener("click", mmSaveMeeting);
    if($("#mtReset")) $("#mtReset").addEventListener("click", function(){
      if(mmDraftDirty()){
        askConfirm("회의록 비우기", "쓰던 안건·논의·결정과 손메모를 모두 비웁니다.", function(){
          mmDraftReset();
          toast("회의록 칸을 비웠어요.");
        }, "비우기");
      } else {
        mmDraftReset();
        toast("회의록 칸을 비웠어요.");
      }
    });
    if($("#mtTodoIn")) $("#mtTodoIn").addEventListener("keydown", function(e){
      if(e.key !== "Enter" || e.isComposing) return;
      e.preventDefault();
      mmAddTodo();
    });
    if($("#mtTodoAdd")) $("#mtTodoAdd").addEventListener("click", function(){ mmAddTodo(); });
    if($("#mtRoleIn")) $("#mtRoleIn").addEventListener("keydown", function(e){
      if(e.key !== "Enter" || e.isComposing) return;
      e.preventDefault();
      mmAddRole();
    });
    if($("#mtRoleAdd")) $("#mtRoleAdd").addEventListener("click", function(){ mmAddRole(); });
    if($("#mtPlanIn")) $("#mtPlanIn").addEventListener("keydown", function(e){
      if(e.key !== "Enter" || e.isComposing) return;
      e.preventDefault();
      mmAddPlan();
    });
    if($("#mtPlanAdd")) $("#mtPlanAdd").addEventListener("click", function(){ mmAddPlan(); });
    if($("#mtEditor")){
      $("#mtEditor").addEventListener("click", function(e){
        var x = e.target.closest("[data-mmx]");
        if(!x) return;
        var p = String(x.dataset.mmx).split(":"), i = Number(p[1]);
        if(p[0] === "role"){ mmRoles.splice(i, 1); }
        else if(p[0] === "tdel"){ mmTodos.splice(i, 1); }
        else if(p[0] === "pdel"){ mmPlans.splice(i, 1); }
        else if(p[0] === "tdone" && mmTodos[i]){ mmTodos[i].done = !mmTodos[i].done; }
        else return;
        mmRenderDraft();
        mmMarkDirty();
      });
      $$("#mtEditor .mm-ta").forEach(function(ta){
        ta.addEventListener("input", function(){ mmGrow(this); mmMarkDirty(); });
      });
      if($("#mtTitle")) $("#mtTitle").addEventListener("input", mmMarkDirty);
      if($("#mtDate")) $("#mtDate").addEventListener("change", mmMarkDirty);
    }
    if($("#mtList")) $("#mtList").addEventListener("click", function(e){
      var tg = e.target.closest("[data-mmtoggle]");
      if(tg){
        var ids = String(tg.dataset.mmtoggle).split("|");
        var mm = mmFindMeeting(ids[0]), tt = null;
        if(mm){ (mm.todos || []).forEach(function(t){ if(String(t.id) === String(ids[1])) tt = t; }); }
        if(!mm || !tt) return;
        tt.done = !tt.done;
        var rec = DB.days[tt.due];
        if(rec && Array.isArray(rec.tasks)){
          rec.tasks.forEach(function(tk){ if(tk && tk.src === "회의" && String(tk.mid) === String(mm.id) && String(tk.tid) === String(tt.id)) tk.done = tt.done; });
        }
        save(); renderMeetings(); renderTasks(); renderWeek();
        return;
      }
      var ed = e.target.closest("[data-mtedit]");
      if(ed){
        var it = mtFindItem(ed.dataset.mtedit);
        if(it && it.kind === "meet") mmLoadMeeting(it.item);
        return;
      }
      var del = e.target.closest("[data-mtdel]");
      if(del){
        var dit = mtFindItem(del.dataset.mtdel);
        if(!dit || dit.kind !== "meet") return;
        var nT = (dit.item.todos || []).length;
        askConfirm("회의 기록 삭제", mtDateLabel(dit.date) + " 회의 기록을 지웁니다." +
          (nT ? " 일지에 보낸 할 일 " + nT + "개도 함께 빠져요." : ""), function(){
          (dit.item.todos || []).forEach(function(t){
            var rec = DB.days[t.due];
            if(rec && Array.isArray(rec.tasks)) rec.tasks = rec.tasks.filter(function(tk){ return !(tk && tk.src === "회의" && String(tk.mid) === String(dit.item.id) && String(tk.tid) === String(t.id)); });
          });
          DB.meetings = (DB.meetings || []).filter(function(m){ return String(m.id) !== String(dit.item.id); });
          if(mmEditId && String(mmEditId) === String(dit.item.id)) mmDraftReset();
          save(); renderMeetings(); renderTasks(); renderWeek();
          toast("회의 기록을 지웠어요.");
        });
      }
    });
    mmInitDraft();
    mskInit();
"""

b_start = src.index('    /* 🗣️ 회의 */\n    if($("#mtAddBtn"))')
b_end = src.index('    /* 💰 예산 */\n    if($("#budCatAdd"))')
src = src[:b_start] + BIND + src[b_end:]

# 화면을 열 때 textarea 높이·손메모 캔버스 다시 재기
patch("tab-grow",
      '    if(wtTab === "meet") renderMeetings();',
      '    if(wtTab === "meet"){\n'
      '      renderMeetings();\n'
      '      requestAnimationFrame(function(){ mmGrowAll(); if(MSK.open) mskFit(); });\n'
      '      setTimeout(function(){ mmGrowAll(); if(MSK.open) mskFit(); }, 150);\n'
      '    }')

# 오늘 할 일 — 회의 출처 표시
patch("todo-src",
      "'<span class=\"tx\" title=\"눌러서 수정\">' + esc(t.t) + '</span>' +\n        (t.tm ?",
      "'<span class=\"tx\" title=\"눌러서 수정\">' + esc(t.t) + '</span>' +\n        (t.src ? '<span class=\"src\">' + esc(t.src) + '</span>' : '') +\n        (t.tm ?")

# 주간 일지 — 회의 할 일 미리보기 (출결 바로 아래)
WEEK_NEW = (
    "        (function(){\n"
    "          var mtk = (rec.tasks || []).filter(function(t){ return t && t.src; });\n"
    "          if(!mtk.length) return '';\n"
    "          return '<div class=\"wd-sec wd-sec-task\"><div class=\"wd-lbl\">회의 할 일</div><div class=\"wd-tasks\">' +\n"
    "            mtk.slice(0, 3).map(function(t){\n"
    "              return '<div class=\"wd-task' + (t.done ? \" done\" : \"\") + '\"><span class=\"cb\">' + (t.done ? \"✓\" : \"\") + '</span>' +\n"
    "                '<span class=\"tx\">' + esc(t.t) + '</span></div>';\n"
    "            }).join(\"\") + (mtk.length > 3 ? '<div class=\"wd-more\">+' + (mtk.length - 3) + '개 더</div>' : '') + '</div></div>';\n"
    "        })() +\n"
)
patch("week-task",
      "        '<div class=\"wd-sec wd-sec-subj\"><div class=\"wd-lbl\">시간표</div>",
      WEEK_NEW + "        '<div class=\"wd-sec wd-sec-subj\"><div class=\"wd-lbl\">시간표</div>")

# 일지 팝업의 할 일에도 '회의' 출처
patch("dm-src",
      "          '<input type=\"text\" value=\"' + esc(t.t) + '\" placeholder=\"할 일\" aria-label=\"할 일\">' +\n"
      "          '<input class=\"due-in' + \" tm-in\" + '\" type=\"text\" value=\"' + esc(t.tm || \"\") + '\" placeholder=\"시간·장소\" aria-label=\"할 일 시간·장소\">' +",
      "          '<input type=\"text\" value=\"' + esc(t.t) + '\" placeholder=\"할 일\" aria-label=\"할 일\">' +\n"
      "          (t.src ? '<span class=\"src\">' + esc(t.src) + '</span>' : '') +\n"
      "          '<input class=\"due-in' + \" tm-in\" + '\" type=\"text\" value=\"' + esc(t.tm || \"\") + '\" placeholder=\"시간·장소\" aria-label=\"할 일 시간·장소\">' +")

# 일지 팝업 — 체크·삭제가 회의록에도 반영
patch("dm-toggle",
      "      var tk = e.target.closest(\"[data-dmt]\");\n      if(tk){ var i = Number(tk.dataset.dmt); dm.rec.tasks[i].done = !dm.rec.tasks[i].done; renderDayModal(); return; }",
      "      var tk = e.target.closest(\"[data-dmt]\");\n"
      "      if(tk){\n"
      "        var i = Number(tk.dataset.dmt);\n"
      "        if(!dm.rec.tasks[i]) return;\n"
      "        dm.rec.tasks[i].done = !dm.rec.tasks[i].done;\n"
      "        mmTaskSyncDone(dm.rec.tasks[i]);\n"
      "        save(); renderDayModal();\n"
      "        return;\n"
      "      }")
patch("dm-del",
      "      var t = e.target.closest(\"[data-dmtx]\");\n      if(t){ collectDayModal(); dm.rec.tasks.splice(Number(t.dataset.dmtx), 1); renderDayModal(); return; }",
      "      var t = e.target.closest(\"[data-dmtx]\");\n"
      "      if(t){\n"
      "        collectDayModal();\n"
      "        var ti = Number(t.dataset.dmtx);\n"
      "        if(dm.rec.tasks[ti]) mmTaskUnlink(dm.rec.tasks[ti]);\n"
      "        dm.rec.tasks.splice(ti, 1);\n"
      "        save(); renderDayModal();\n"
      "        return;\n"
      "      }")

# 날짜 팝업 저장 — 할 일 이름·완료를 회의록에도
patch("dm-save",
      "    DB.days[dm.key] = dm.rec;\n    if(dm.key === TODAY_ISO) markManualTimetable(dm.rec);\n    save();",
      "    DB.days[dm.key] = dm.rec;\n    if(dm.key === TODAY_ISO) markManualTimetable(dm.rec);\n    mmPullDayTasks(dm.rec);\n    save();")

# 오늘 탭 할 일 — 체크·삭제·이름이 회의록에도
patch("today-del",
      "      var del = e.target.closest(\"[data-delt]\");\n      if(del){\n        ensureDay(todayViewISO()).tasks.splice(Number(del.dataset.delt), 1);\n        save(); renderTasks(); renderWeek(); toast(\"할 일을 지웠어요.\");\n        return;\n      }",
      "      var del = e.target.closest(\"[data-delt]\");\n"
      "      if(del){\n"
      "        var tlist = ensureDay(todayViewISO()).tasks;\n"
      "        var gone = tlist[Number(del.dataset.delt)];\n"
      "        if(gone) mmTaskUnlink(gone);\n"
      "        tlist.splice(Number(del.dataset.delt), 1);\n"
      "        save(); renderTasks(); renderWeek(); toast(\"할 일을 지웠어요.\");\n"
      "        return;\n"
      "      }")
patch("today-cb",
      "      if(cb){ ensureDay(todayViewISO()).tasks[Number(cb.closest(\".todo\").dataset.i)].done ^= true; save(); renderTasks(); return; }",
      "      if(cb){\n"
      "        var ct = ensureDay(todayViewISO()).tasks[Number(cb.closest(\".todo\").dataset.i)];\n"
      "        if(!ct) return;\n"
      "        ct.done ^= true;\n"
      "        mmTaskSyncDone(ct);\n"
      "        save(); renderTasks();\n"
      "        return;\n"
      "      }")
patch("today-tx",
      "        if(ok && v){ item.t = v; save(); renderWeek(); }",
      "        if(ok && v){ item.t = v; mmTaskSyncText(item); save(); renderWeek(); }")

# 클라우드 병합 — 새 회의록 필드(agenda·discuss·decision·roles·todos·plans·sketch)가 유실되지 않게
patch("merge-meetings",
      "  function mergeCloudMeetings(rem){\n"
      "    if(!Array.isArray(rem) || !rem.length) return;\n"
      "    if(!Array.isArray(DB.meetings)) DB.meetings = [];\n"
      "    var ids = {};\n"
      "    DB.meetings.forEach(function(m){ if(m && m.id != null) ids[String(m.id)] = true; });\n"
      "    rem.forEach(function(m){ if(m && m.id != null && !ids[String(m.id)]) DB.meetings.push(m); });\n"
      "  }",
      "  function mergeCloudMeetings(rem){\n"
      "    if(!Array.isArray(rem) || !rem.length) return;\n"
      "    if(!Array.isArray(DB.meetings)) DB.meetings = [];\n"
      "    var ids = {};\n"
      "    DB.meetings.forEach(function(m){ if(m && m.id != null) ids[String(m.id)] = true; });\n"
      "    rem.forEach(function(m){ if(m && m.id != null && !ids[String(m.id)]) DB.meetings.push(m); });\n"
      "    /* v3.7.0 — 같은 회의록이 양쪽에 있어도 비어 있는 칸은 백업 값으로 채워, 4칸·손메모가 유실되지 않게 */\n"
      "    rem.forEach(function(m){\n"
      "      if(!m || m.id == null) return;\n"
      "      var local = null;\n"
      "      DB.meetings.forEach(function(x){ if(x && String(x.id) === String(m.id)) local = x; });\n"
      "      if(!local || local === m) return;\n"
      "      ['agenda', 'discuss', 'decision', 'body'].forEach(function(k){\n"
      "        if(!String(local[k] || '').trim() && String(m[k] || '').trim()) local[k] = m[k];\n"
      "      });\n"
      "      if(!hasVisibleStrokes(local.sketch, 520, 240) && hasVisibleStrokes(m.sketch, 520, 240)) local.sketch = m.sketch;\n"
      "      ['roles', 'todos', 'plans'].forEach(function(k){\n"
      "        if(!(Array.isArray(local[k]) && local[k].length) && Array.isArray(m[k]) && m[k].length) local[k] = m[k];\n"
      "      });\n"
      "      if(!local.title && m.title) local.title = m.title;\n"
      "      if(!local.date && m.date) local.date = m.date;\n"
      "    });\n"
      "  }")

# 밤 모드·화면 톤이 바뀔 때 손메모 캔버스도 다시 칠하기
patch("theme-fit",
      "    try{ if(typeof fitCanvases === \"function\") fitCanvases(); }catch(e){}",
      "    try{ if(typeof fitCanvases === \"function\") fitCanvases(); }catch(e){}\n"
      "    try{ if(typeof mskFit === \"function\") mskFit(); }catch(e){}")

# 화면 표기 버전
patch("ver-chip", '<span class="hd-chip blue">v3.6.0</span>', '<span class="hd-chip blue">v3.7.0</span>')
if src.count("학급일지 v3.6.0 에서 내보냄") != 2: sys.exit("ver-foot count")
src = src.replace("학급일지 v3.6.0 에서 내보냄", "학급일지 v3.7.0 에서 내보냄")

SRC.write_text(src, encoding="utf-8")
print("js ok", len(src))
