# -*- coding: utf-8 -*-
"""v3.5.0 r9 — 보관본(.html) 출결 하위 탭 · 평가 탭 분리 · ✓ 완료 배지 데님 블루"""
import io, os, sys

P = "/workspace/work/classlog-repo/index.html"
s = io.open(P, encoding="utf-8").read()
orig = s

# ─────────────────────────────────────────────────────────────
# 1. 출결 섹션 (하위 탭·월·보기 전환)
# ─────────────────────────────────────────────────────────────
ATT_OLD_START = "    /* 2. 출결 */"
ATT_OLD_END = "    /* 3. 학생기초자료 */"
i0 = s.index(ATT_OLD_START)
i1 = s.index(ATT_OLD_END)

ATT_NEW = r'''    /* 2. 출결 — v3.5.0 r9: 하위 탭(결석·지각·조퇴·체험학습·서류 미제출)과 월·보기 전환이 실제로 눌러지게 */
    function attChip(k, label, n, pin){
      var on = (k === "all");
      return "<button class=\"stat" + (on ? " on" : "") + (pin ? " pin" : "") + "\" type=\"button\" role=\"tab\" data-attf=\"" + k +
        "\" aria-selected=\"" + (on ? "true" : "false") + "\">" + label + "<b>" + n + "</b></button>";
    }
    function attDocTxt(a){
      if(!a.needDoc) return "—";                       /* 지각·조퇴는 출결 서류가 없어요 */
      if(a.dstate === "submitted") return "제출";
      if(a.dstate === "skip") return "불필요";
      return "<span class=\"pg\">미제출</span>";
    }
    function attMLabel(m){ return Number(m.slice(5, 7)) + "월"; }
    var at = "<div class=\"ph\">📋 출결 기록 <small id=\"attCount\">" + att.length + "건</small></div>";
    at += "<div class=\"stats\" role=\"tablist\" aria-label=\"출결 하위 탭\">" +
      attChip("all", "전체", att.length, false) +
      attChip("abs", "결석", ac.abs, false) +
      attChip("late", "지각", ac.late, false) +
      attChip("early", "조퇴", ac.early, false) +
      attChip("field", "체험학습", ac.field, false) +
      attChip("nodoc", "📄 서류 미제출", ac.nodoc, !!ac.nodoc) +
      "</div>";
    at += "<div class=\"seg\" role=\"tablist\" aria-label=\"출결 보기\">" +
      "<button class=\"on\" type=\"button\" role=\"tab\" data-attview=\"date\" aria-selected=\"true\">🗓️ 일자별</button>" +
      "<button type=\"button\" role=\"tab\" data-attview=\"student\" aria-selected=\"false\">👦 학생별</button></div>";
    at += "<div class=\"mchips\" role=\"tablist\" aria-label=\"출결 달 고르기\">" +
      "<button class=\"mchip on\" type=\"button\" data-m=\"all\">전체<b>" + att.length + "</b></button>" +
      attMonths.map(function(m){
        var c = att.filter(function(a){ return a.m === m; }).length;
        return "<button class=\"mchip\" type=\"button\" data-m=\"" + m + "\">" + attMLabel(m) + "<b>" + c + "</b></button>";
      }).join("") + "</div>";

    at += "<div data-attpane=\"date\">";
    at += att.length
      ? "<div class=\"tblwrap\"><table class=\"g\"><thead><tr><th>날짜</th><th>번호</th><th>이름</th><th>상태</th><th>세부</th><th>사유</th><th>서류</th></tr></thead><tbody>" +
        att.map(function(a){
          var sc = (STATUS[a.s] || {}).label || a.s;
          var fine = (a.time && (a.s === "late" || a.s === "early")) ? (a.sub ? a.sub + " · " + a.time : a.time) : a.sub;
          return "<tr data-b=\"" + E(a.b) + "\" data-m=\"" + E(a.m) + "\" data-doc=\"" + (a.nodoc ? "1" : "0") + "\"" +
            dS(mdLabel(a.date) + " " + a.no + " " + a.name + " " + sc + " " + a.sub + " " + a.reason + " " + (a.nodoc ? "미제출" : "제출")) + ">" +
            "<td class=\"c\">" + E(mdLabel(a.date)) + "</td><td class=\"c\">" + a.no + "</td><td>" + E(a.name) + "</td><td class=\"c\">" +
            E(sc) + "</td><td>" + E(fine) + "</td><td>" + E(a.reason) + "</td><td class=\"c\">" + attDocTxt(a) + "</td></tr>";
        }).join("") + "</tbody></table></div>"
      : "<p class=\"none\">기록 없음</p>";
    at += "<p class=\"none attempty\" style=\"display:none\">이 조건에 맞는 출결 기록이 없어요.</p></div>";
    at += "<div data-attpane=\"student\" style=\"display:none\"><div class=\"tblwrap\"><table class=\"g attstu\"><thead><tr><th>번호</th><th>이름</th>" +
      "<th class=\"c\">결석</th><th class=\"c\">지각</th><th class=\"c\">조퇴</th><th class=\"c\">체험학습</th><th class=\"c\">서류 미제출</th>" +
      "</tr></thead><tbody></tbody></table></div>" +
      "<p class=\"note\">고른 달 기준이에요. 결석·체험학습 서류가 남은 학생은 <b>서류 미제출</b>에 셉니다. 지각·조퇴는 출결 서류가 없어요.</p>" +
      "<p class=\"none attstuempty\" style=\"display:none\">이 조건에 맞는 학생이 없어요.</p></div>";
    h += "<section class=\"panel" + (att.length ? "" : " empty") + "\" id=\"p-att\" role=\"tabpanel\" aria-hidden=\"true\" aria-label=\"출결\">" + at +
      "<p class=\"none qnone\" style=\"display:none\">이 탭에서 찾는 출결이 없어요.</p></section>";

'''
s = s[:i0] + ATT_NEW + s[i1:]

# ─────────────────────────────────────────────────────────────
# 2. 평가 섹션 (학기·종류·과목 하위 탭)
# ─────────────────────────────────────────────────────────────
EV_OLD_START = "    /* 6. 평가 */"
EV_OLD_END = "    /* 7. 회의 · 예산 */"
j0 = s.index(EV_OLD_START)
j1 = s.index(EV_OLD_END)

EV_NEW = r'''    /* 6. 평가 — v3.5.0 r9: 학기·종류·과목 하위 탭으로 한 번에 찾기 */
    function evFlt(attr, opts, cur){
      return opts.map(function(o){
        var on = (String(o[0]) === String(cur));
        return "<button class=\"mchip" + (on ? " on" : "") + "\" type=\"button\" role=\"tab\" data-" + attr + "=\"" + o[0] +
          "\" aria-selected=\"" + (on ? "true" : "false") + "\">" + o[1] + "<b>" + o[2] + "</b></button>";
      }).join("");
    }
    function evFltRow(label, attr, opts, cur){
      return "<div class=\"fltrow\"><span class=\"fltlab\">" + label + "</span>" + evFlt(attr, opts, cur) + "</div>";
    }
    var evSubs = evalSubjects().filter(function(sj){
      return ev.some(function(r){ return r.subject === sj; });
    });
    ev.forEach(function(r){
      if(r.subject && evSubs.indexOf(r.subject) < 0) evSubs.push(r.subject);
    });
    function evCnt(fn){ return ev.filter(fn).length; }
    var evs = "<div class=\"ph\">📊 평가 기록 <small id=\"evCount\">" + ev.length + "개</small></div>";
    evs += ev.length ? "<div class=\"flt\" role=\"tablist\" aria-label=\"평가 하위 탭\">" +
      evFltRow("학기", "evsem", [["all","전체",ev.length],["1","1학기",evCnt(function(r){ return String(r.sem || "1") === "1"; })],
        ["2","2학기",evCnt(function(r){ return String(r.sem || "1") === "2"; })]], "all") +
      evFltRow("종류", "evtype", [["all","전체",ev.length],["unit","단원평가",evCnt(function(r){ return !evIsPerf(r); })],
        ["perf","수행평가",evCnt(function(r){ return evIsPerf(r); })]], "all") +
      evFltRow("과목", "evsubj", [["all","전체",ev.length]].concat(evSubs.map(function(sj){
        return [sj, sj, evCnt(function(r){ return r.subject === sj; })];
      })), "all") +
      "</div>" : "";
    evs += ev.length ? ev.map(function(r){
      var t = evTotals(r);
      var perf = evIsPerf(r);
      var semL = evSemLabel(r.sem);
      var head = "<article class=\"card\" data-sem=\"" + E(String(r.sem || "1")) + "\" data-type=\"" + (perf ? "perf" : "unit") +
        "\" data-subj=\"" + E(r.subject || "") + "\"" +
        dS(r.subject + " " + semL + " " + (r.title || "") + " " + (perf ? ((r.content || "") + " " + (r.method || "")) : "단원평가")) + ">" +
        "<div class=\"ev-h\"><span class=\"badge" + (perf ? " perf" : "") + "\">" + (perf ? "수행" : "단원") + "</span>" +
        "<b>" + E(r.subject || "") + "</b><span>" + E(semL) + " · " + E(r.title || "") + "</span></div>";
      var sub = perf
        ? (r.content ? "<p class=\"ln\"><b>내용</b> " + E(r.content) + "</p>" : "") + (r.method ? "<p class=\"ln\"><b>방법</b> " + E(r.method) + "</p>" : "")
        : "<p class=\"ln\"><b>통계</b> 평균 " + (t.avg == null ? "—" : (Math.round(t.avg*10)/10)) + "점 · 최고 " + (t.hi == null ? "—" : t.hi) +
          "점 · 최저 " + (t.lo == null ? "—" : t.lo) + "점" + (t.mode ? " · 최다 구간 " + E(t.mode.label) + "(" + t.mode.n + "명)" : "") + "</p>" +
          (evTierStats(r).any ? "<p class=\"ln\"><b>단계</b> " + evTierLine(r) + "</p>" : "");
      /* v3.0.0 ③④ — 응시율·채점현황을 적고, 보지 않은 학생(수행 🚫 미응시 · 단원 ❌ 제외)이 있으면 칸을 하나 더 둡니다 */
      var apArc = evAbsentMeta(r);
      sub += "<p class=\"ln\"><b>응시</b> 응시율 " + evPctTxt(t.attPct) + " · 채점 " + t.graded + "/" + t.applied + "명" +
        (t.absent ? " · " + apArc.label + " " + t.absent + "명" : "") + "</p>";
      var anyAbs = stuList.some(function(st){ return evMissOf(r, st.no); });
      function evTable(list){
        return "<table class=\"g ev\"><thead><tr><th>번호</th><th>이름</th>" + (perf ? "<th>등급</th>" : "<th>단계</th>") + (anyAbs ? "<th>" + apArc.label + "</th>" : "") + "<th>점수</th></tr></thead><tbody>" +
          list.map(function(st){
            var g = evGradeOf(r, st.no), sc = evScoreOf(r, st.no);
            var gLabel = g ? (((EVAL_GRADES.filter(function(G){ return G.k === g; })[0] || {}).mark) || "") : "";
            var tLabel = (EVAL_TIERS.filter(function(T){ return T.k === evTierOf(r, st.no); })[0] || {}).label || "";
            var ab = evMissOf(r, st.no);
            return "<tr" + dS(st.no + " " + st.name + " " + gLabel + " " + tLabel + " " + (sc == null ? "" : sc) + (ab ? " " + apArc.label : "")) + "><td class=\"c\">" + st.no + "</td><td>" + E(st.name) + "</td>" +
              (perf ? "<td>" + E(gLabel) + "</td>" : "<td>" + E(tLabel) + "</td>") +
              (anyAbs ? "<td class=\"c\">" + (ab ? apArc.ic : "") + "</td>" : "") +
              "<td class=\"c\">" + (sc == null ? "" : sc) + "</td></tr>";
          }).join("") + "</tbody></table>";
      }
      var half = Math.ceil(stuList.length / 2);
      var tables = stuList.length ? "<div class=\"ev2\">" + evTable(stuList.slice(0, half)) +
        (stuList.length > half ? evTable(stuList.slice(half)) : "") + "</div>" : "";
      return head + sub + tables + "</article>";
    }).join("") : "<p class=\"none\">기록 없음</p>";
    evs += "<p class=\"none evnone\" style=\"display:none\">이 조건에 맞는 평가가 없어요.</p>";
    h += "<section class=\"panel" + (ev.length ? "" : " empty") + "\" id=\"p-eval\" role=\"tabpanel\" aria-hidden=\"true\" aria-label=\"평가\">" + evs +
      "<p class=\"none qnone\" style=\"display:none\">이 탭에서 찾는 평가가 없어요.</p></section>";

'''
s = s[:j0] + EV_NEW + s[j1:]

# ─────────────────────────────────────────────────────────────
# 3. att-json (학생별 표를 그리는 데이터) — 보관본 JSON 옆에
# ─────────────────────────────────────────────────────────────
ANCHOR = '''    h += "<script type=\\"application/json\\" id=\\"classlog-archive-data\\">" +'''
assert s.count(ANCHOR) == 1
ATT_JSON = r'''    h += "<script type=\"application/json\" id=\"att-json\">" +
      JSON.stringify({
        students: stuList.map(function(s){ return {no:s.no, name:s.name}; }),
        rows: att.map(function(a){ return {d:a.date, m:a.m, n:a.no, b:a.b, doc:a.nodoc ? 1 : 0}; })
      }).replace(/<\//g, "<\\/") + "<\/script>";
'''
s = s.replace(ANCHOR, ATT_JSON + ANCHOR)

# ─────────────────────────────────────────────────────────────
# 4. 보관본 CSS — 누를 수 있는 칩·보기 전환·필터 줄
# ─────────────────────────────────────────────────────────────
CSS_OLD = "    '.stat{border:1px solid var(--line);background:#fff;border-radius:999px;padding:4px 10px;font-size:11.5px;color:#6B5B39}',"
CSS_NEW = ("    '.stat{border:1px solid var(--line);background:#fff;border-radius:999px;padding:4px 10px;font:inherit;font-size:11.5px;"
           "color:#6B5B39;cursor:pointer;line-height:1.5}',\n"
           "    '.stat:hover{background:#FFFBEC}',\n"
           "    '.stat.on{background:var(--butter);border-color:var(--honey);color:#5A4410}',\n"
           "    '.stat.on b{color:var(--gold)}',\n"
           "    '.seg{display:flex;flex-wrap:wrap;gap:5px;margin:0 0 8px}',\n"
           "    '.seg button{border:1px solid var(--line);background:#fff;border-radius:999px;padding:5px 11px;font:inherit;font-size:11.5px;"
           "font-weight:700;color:#7A6A48;cursor:pointer}',\n"
           "    '.seg button:hover{background:#FFFBEC}',\n"
           "    '.seg button.on{background:var(--butter);border-color:var(--honey);color:#5A4410}',\n"
           "    '.flt{display:flex;flex-direction:column;gap:5px;margin:0 0 10px}',\n"
           "    '.fltrow{display:flex;align-items:center;gap:5px;flex-wrap:wrap}',\n"
           "    '.fltlab{font-size:11px;font-weight:800;color:var(--muted);min-width:26px}',\n"
           "    '.attstu th,.attstu td{text-align:center}',\n"
           "    '.attstu td:nth-child(2){text-align:left}',\n"
           "    '.attstu tr:hover td{background:#FFFBEC}',")
assert s.count(CSS_OLD) == 1
s = s.replace(CSS_OLD, CSS_NEW)

PRINT_OLD = "    '.tabbar,.toolbar,.mchips,.hit,.qnone{display:none!important}',"
PRINT_NEW = "    '.tabbar,.toolbar,.mchips,.seg,.flt,.hit,.qnone{display:none!important}',"
assert s.count(PRINT_OLD) == 1
s = s.replace(PRINT_OLD, PRINT_NEW)

# ─────────────────────────────────────────────────────────────
# 5. ARCHIVE_JS 통째 교체
# ─────────────────────────────────────────────────────────────
JS_START = "  var ARCHIVE_JS = ["
JS_END_MARK = '  ].join("\\n");'
js0 = s.index(JS_START)
js1 = s.index(JS_END_MARK, js0) + len(JS_END_MARK)

NEW_JS = r'''  var ARCHIVE_JS = String.raw`(function(){
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".tab"));
  var panels = Array.prototype.slice.call(document.querySelectorAll(".panel"));
  var q = document.getElementById("q"), hit = document.getElementById("hit");
  var active = "diary", month = "all", store = {};
  /* 하위 탭 상태 — af 출결 구분 · am 출결 달 · av 출결 보기 · es/et/ej 평가 학기·종류·과목 */
  var af = "all", am = "all", av = "date", es = "all", et = "all", ej = "all";
  var attPack = (function(){
    try{ return JSON.parse((document.getElementById("att-json") || {}).textContent || "{}"); }catch(e){ return {}; }
  })();
  var attStu = attPack.students || [], attRows = attPack.rows || [];
  var stuRows = null;

  function qv(){ return String((q && q.value) || "").replace(/\s+/g, " ").trim().toLowerCase(); }
  function show(el, yes){ if(el) el.style.display = yes ? "" : "none"; }
  function txt(el, v){ if(el) el.textContent = v; }
  function markall(sel, attr, val){
    var list = document.querySelectorAll(sel);
    for(var i = 0; i < list.length; i++){
      var on = list[i].getAttribute(attr) === val;
      list[i].classList.toggle("on", on);
      list[i].setAttribute("aria-selected", on ? "true" : "false");
    }
  }

  /* ── 일지·시간표 ───────────────────────────────────────── */
  function paintDiary(v){
    var p = document.getElementById("p-diary");
    if(!p) return 0;
    var ds = p.querySelectorAll(".day"), n = 0, i;
    for(i = 0; i < ds.length; i++){
      var el = ds[i];
      var okM = (month === "all" || el.getAttribute("data-m") === month);
      var okQ = !v || (el.getAttribute("data-s") || "").indexOf(v) >= 0;
      var on = okM && okQ;
      show(el, on);
      if(on) n++;
    }
    var hs = p.querySelectorAll(".mhead");
    for(i = 0; i < hs.length; i++) show(hs[i], (month === "all" && !v));
    markall("#p-diary .mchip", "data-m", month);
    return n;
  }

  /* ── 출결 — 하위 탭(구분) · 달 · 일자별/학생별 ──────────── */
  function buildStu(){
    if(stuRows) return stuRows;
    var tb = document.querySelector('#p-att [data-attpane="student"] tbody');
    if(!tb) return null;
    stuRows = attStu.map(function(s){
      var tr = document.createElement("tr");
      tr.setAttribute("data-sno", s.no);
      tr.setAttribute("data-s", s.no + " " + s.name);
      var cells = ["no", "name", "abs", "late", "early", "field", "doc"];
      for(var i = 0; i < cells.length; i++){
        var td = document.createElement("td");
        if(cells[i] === "no"){ td.className = "c"; td.textContent = s.no; }
        else if(cells[i] === "name"){ td.textContent = s.name; }
        else { td.className = "c"; td.setAttribute("data-c", cells[i]); td.textContent = "0"; }
        tr.appendChild(td);
      }
      tb.appendChild(tr);
      return tr;
    });
    return stuRows;
  }
  function paintStu(v){
    var rows = buildStu();
    if(!rows) return 0;
    var agg = {};
    for(var i = 0; i < attRows.length; i++){
      var r = attRows[i];
      if(am !== "all" && r.m !== am) continue;
      var o = agg[r.n] || (agg[r.n] = {abs:0, late:0, early:0, field:0, doc:0});
      if(o[r.b] != null) o[r.b]++;
      if(r.doc) o.doc++;
    }
    var n = 0;
    for(var j = 0; j < rows.length; j++){
      var tr = rows[j];
      var a = agg[tr.getAttribute("data-sno")] || {abs:0, late:0, early:0, field:0, doc:0};
      var cells = tr.querySelectorAll("[data-c]");
      for(var k = 0; k < cells.length; k++){
        var key = cells[k].getAttribute("data-c");
        cells[k].textContent = String(a[key] || 0);
      }
      var akey = (af === "nodoc") ? "doc" : af;
      var cnt = (af === "all") ? 1 : (a[akey] || 0);
      var okF = (af === "all") || cnt > 0;
      var okQ = !v || (tr.getAttribute("data-s") || "").indexOf(v) >= 0;
      var on = okF && okQ;
      show(tr, on);
      if(on) n++;
    }
    return n;
  }
  function paintAtt(v){
    var p = document.getElementById("p-att");
    if(!p) return 0;
    var rows = p.querySelectorAll('[data-attpane="date"] tbody tr');
    var n = 0;
    for(var i = 0; i < rows.length; i++){
      var r = rows[i];
      var okM = (am === "all" || r.getAttribute("data-m") === am);
      var okF = (af === "all") || (af === "nodoc" ? r.getAttribute("data-doc") === "1" : r.getAttribute("data-b") === af);
      var okQ = !v || (r.getAttribute("data-s") || "").indexOf(v) >= 0;
      var on = okM && okF && okQ;
      show(r, on);
      if(on) n++;
    }
    var sn = paintStu(v);
    var panes = p.querySelectorAll("[data-attpane]");
    for(var k = 0; k < panes.length; k++) show(panes[k], panes[k].getAttribute("data-attpane") === av);
    var em = p.querySelector(".attempty");
    if(em) em.style.display = (n || av !== "date") ? "none" : "";
    var se = p.querySelector(".attstuempty");
    if(se) se.style.display = (sn || av !== "student") ? "none" : "";
    markall("#p-att [data-attf]", "data-attf", af);
    markall("#p-att .mchip", "data-m", am);
    markall("#p-att [data-attview]", "data-attview", av);
    txt(document.getElementById("attCount"),
      (av === "student") ? (" 학생 " + sn + "명 · 출결 " + rows.length + "건")
        : ((af === "all" && am === "all" && !v) ? (rows.length + "건") : (n + " / " + rows.length + "건")));
    return av === "student" ? sn : n;
  }

  /* ── 평가 — 학기 · 종류 · 과목 ─────────────────────────── */
  function paintEval(v){
    var p = document.getElementById("p-eval");
    if(!p) return 0;
    var cards = p.querySelectorAll(".card[data-sem]");
    var n = 0;
    for(var i = 0; i < cards.length; i++){
      var c = cards[i];
      var ok = (es === "all" || c.getAttribute("data-sem") === es) &&
               (et === "all" || c.getAttribute("data-type") === et) &&
               (ej === "all" || c.getAttribute("data-subj") === ej) &&
               (!v || (c.getAttribute("data-s") || "").indexOf(v) >= 0);
      show(c, ok);
      if(ok) n++;
    }
    var none = p.querySelector(".evnone");
    if(none) none.style.display = n ? "none" : "";
    markall("#p-eval [data-evsem]", "data-evsem", es);
    markall("#p-eval [data-evtype]", "data-evtype", et);
    markall("#p-eval [data-evsubj]", "data-evsubj", ej);
    txt(document.getElementById("evCount"), (n === cards.length) ? (cards.length + "개") : (n + " / " + cards.length + "개"));
    return n;
  }

  /* ── 나머지 탭 — 검색만 ───────────────────────────────── */
  function paintGeneric(p, v){
    var its = p.querySelectorAll("[data-s]"), n = 0;
    for(var i = 0; i < its.length; i++){
      var ok = !v || (its[i].getAttribute("data-s") || "").indexOf(v) >= 0;
      show(its[i], ok);
      if(ok) n++;
    }
    return n;
  }

  function paint(){
    var p = document.querySelector(".panel.on");
    if(!p) return;
    var v = qv(), n = 0;
    if(p.id === "p-diary") n = paintDiary(v);
    else if(p.id === "p-att") n = paintAtt(v);
    else if(p.id === "p-eval") n = paintEval(v);
    else n = paintGeneric(p, v);
    if(hit) hit.textContent = v ? (n ? n + "건" : "없음") : "";
    var nores = p.querySelector(".qnone");
    if(nores) nores.style.display = (v && !n) ? "" : "none";
  }

  function setTab(id, quiet){
    var ok = false, i;
    for(i = 0; i < panels.length; i++){ if(panels[i].id === "p-" + id) ok = true; }
    if(!ok) id = "diary";
    if(q) store[active] = q.value;
    active = id;
    for(i = 0; i < tabs.length; i++){
      var t = tabs[i], on = t.getAttribute("data-tab") === id;
      t.classList.toggle("on", on);
      t.setAttribute("aria-selected", on ? "true" : "false");
    }
    for(i = 0; i < panels.length; i++){
      var pn = panels[i], on2 = pn.id === "p-" + id;
      pn.classList.toggle("on", on2);
      pn.setAttribute("aria-hidden", on2 ? "false" : "true");
    }
    if(q) q.value = store[id] || "";
    paint();
    try{ if(location.hash !== "#" + id) history.replaceState(null, "", "#" + id); }catch(e){}
    if(!quiet) window.scrollTo(0, 0);
  }

  for(var i = 0; i < tabs.length; i++){
    tabs[i].addEventListener("click", function(){ setTab(this.getAttribute("data-tab")); });
  }
  function bind(sel, attr, fn){
    var els = document.querySelectorAll(sel);
    for(var i = 0; i < els.length; i++){
      (function(el){ el.addEventListener("click", function(){ fn(el.getAttribute(attr)); }); })(els[i]);
    }
  }
  bind("#p-diary .mchip", "data-m", function(v){ month = v; paint(); });
  bind("#p-att .mchip", "data-m", function(v){ am = v; paint(); });
  bind("#p-att [data-attf]", "data-attf", function(v){ af = v; paint(); });
  bind("#p-att [data-attview]", "data-attview", function(v){ av = v; paint(); });
  bind("#p-eval [data-evsem]", "data-evsem", function(v){ es = v; paint(); });
  bind("#p-eval [data-evtype]", "data-evtype", function(v){ et = v; paint(); });
  bind("#p-eval [data-evsubj]", "data-evsubj", function(v){ ej = v; paint(); });

  if(q){
    q.addEventListener("input", paint);
    q.addEventListener("keydown", function(e){ if(e.key === "Escape"){ q.value = ""; paint(); } });
  }
  var saved = null;
  var pNow = document.getElementById("pNow"), pAll = document.getElementById("pAll");
  if(pNow) pNow.addEventListener("click", function(){ window.print(); });
  if(pAll) pAll.addEventListener("click", function(){
    saved = { q: q ? q.value : "", month: month, af: af, am: am, av: av, es: es, et: et, ej: ej };
    if(q) q.value = "";
    month = "all"; af = "all"; am = "all"; av = "date"; es = "all"; et = "all"; ej = "all";
    paint();
    var panes = document.querySelectorAll("[data-attpane]");
    for(var i = 0; i < panes.length; i++) panes[i].style.display = "";
    document.body.classList.add("printall");
    window.setTimeout(function(){ window.print(); }, 40);
  });
  window.addEventListener("afterprint", function(){
    document.body.classList.remove("printall");
    var panes = document.querySelectorAll("[data-attpane]");
    for(var i = 0; i < panes.length; i++) panes[i].style.display = "";
    if(saved){
      if(q) q.value = saved.q;
      month = saved.month; af = saved.af; am = saved.am; av = saved.av;
      es = saved.es; et = saved.et; ej = saved.ej;
      saved = null;
      paint();
    }
  });
  window.addEventListener("hashchange", function(){
    var id = String(location.hash || "").replace("#", "");
    if(id && id !== active) setTab(id, true);
  });
  setTab(String(location.hash || "").replace("#", "") || "diary", true);
})();`;'''
s = s[:js0] + NEW_JS + s[js1:]

# ─────────────────────────────────────────────────────────────
# 6. ✓ 완료 배지 — 차분한 데님 블루
# ─────────────────────────────────────────────────────────────
BADGE_OLD = ".ev-st-bdg.done{color:#FFFFFF;background:#1D6FD6;border-color:#1D6FD6;box-shadow:0 1px 2px rgba(29,111,214,.22)}   /* v3.5.0 r8 — 완료 배지: 선명한 블루 채움 + 흰 글씨 */"
BADGE_NEW = ".ev-st-bdg.done{color:#FFFFFF;background:#4474B4;border-color:#4474B4;box-shadow:0 1px 2px rgba(68,116,180,.20)}   /* v3.5.0 r9 — 완료 배지: 차분한 데님 블루 채움 + 흰 글씨 */"
assert s.count(BADGE_OLD) == 1, s.count(BADGE_OLD)
s = s.replace(BADGE_OLD, BADGE_NEW)

NB_OLD = '    ".ev-st-bdg.done{background:#1D6FD6;border-color:#3B8BEF;color:#FFFFFF}" +   /* v3.5.0 r8 — 밤에도 선명한 블루 채움 + 흰 글씨 */'
NB_NEW = '    ".ev-st-bdg.done{background:#3B68A4;border-color:#5A89C7;color:#FFFFFF}" +   /* v3.5.0 r9 — 밤에도 차분한 데님 블루 채움 + 흰 글씨 */'
assert s.count(NB_OLD) == 1, s.count(NB_OLD)
s = s.replace(NB_OLD, NB_NEW)

io.open(P, "w", encoding="utf-8").write(s)
print("patched", len(orig), "->", len(s))
