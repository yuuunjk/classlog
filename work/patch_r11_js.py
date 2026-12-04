# -*- coding: utf-8 -*-
"""v3.1.0 r11 — 🔍 통합 검색 · 🎓 D-day 동작(JS) + 초기화 연결"""
import pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
SRC = REPO / "index.html"
html = SRC.read_text(encoding="utf-8")

JS = r"""
  /* ============================================================
     v3.1.0 r11 — 🔍 학급일지 전체 통합 검색
     ------------------------------------------------------------
     흩어져 있던 누가기록 · 상담 · 출결·서류 · 메모·알림장 · 회의·체크리스트를
     한 번에 훑어 날짜 최신순 한 줄 카드로 보여 주고, 누르면 그 탭/날짜로 이동합니다.
     ============================================================ */
  var SRCH_CATS = [
    {k:"all",     label:"전체"},
    {k:"rec",     label:"누가기록"},
    {k:"counsel", label:"상담"},
    {k:"att",     label:"출결·서류"},
    {k:"memo",    label:"메모·알림장"},
    {k:"meet",    label:"회의·체크리스트"}
  ];
  var srchCat = "all", srchQ = "", srchRows = [];

  function srchAdd(out, o){ if(o && (o.title || o.text)) out.push(o); }
  function srchItems(){
    var out = [];
    /* 누가기록 */
    records().forEach(function(r){
      if(!r) return;
      var txt = recPlain(r.text), c = recCatOf(r.cat), nm = nameOf(r.no);
      srchAdd(out, {cat:"rec", date:String(r.date || ""), icon:"🖍️", badge:"누가기록",
        title:nm + " · " + c.label, text:txt,
        hay:nm + " " + c.label + " " + String(r.text || ""),
        nav:{view:"record", no:Number(r.no), id:String(r.id || ""), date:String(r.date || "")}});
    });
    /* 상담 */
    (DB.counsel || []).forEach(function(r){
      if(!r) return;
      var nm = nameOf(r.no), date = counselISO(r) || "";
      srchAdd(out, {cat:"counsel", date:date, icon:"💬", badge:"상담",
        title:nm + " · " + (r.type || counselMethodOf(r) || "상담"),
        text:[r.title, r.body, r.next].filter(Boolean).join(" · "),
        hay:[nm, r.type, r.title, r.body, r.next, r.topic, r.date].filter(Boolean).join(" "),
        nav:{view:"counsel", id:String(r.id), date:date}});
    });
    /* 출결 · 서류 */
    allAttendance().forEach(function(a){
      var nm = nameOf(a.no), st = STATUS[a.s] ? STATUS[a.s].label : "출결";
      var docTxt = (a.docs && Object.keys(a.docs).length) ? "서류 기록 있음" : "";
      srchAdd(out, {cat:"att", date:a.date, icon:"👥", badge:"출결·서류",
        title:nm + " · " + st + (a.sub ? "(" + a.sub + ")" : "") + (a.time ? " " + a.time : ""),
        text:[a.reason, docTxt].filter(Boolean).join(" · "),
        hay:nm + " " + st + " " + (a.sub || "") + " " + (a.reason || "") + " " + (a.time || "") + " 출결 서류",
        nav:{view:"att", date:a.date}});
    });
    /* 메모 · 알림장 · 할 일 (오늘 일지의 날짜별 기록) */
    Object.keys(DB.days || {}).forEach(function(k){
      var rec = DB.days[k];
      if(!rec || !/^\d{4}-\d{2}-\d{2}$/.test(k)) return;
      if(String(rec.memo || "").trim()){
        srchAdd(out, {cat:"memo", date:k, icon:"📝", badge:"생활 메모",
          title:mdLabel(k) + " 생활 메모", text:String(rec.memo).replace(/#[가-힣]{2,4}/g, function(m){ return m; }),
          hay:String(rec.memo), nav:{view:"day", date:k}});
      }
      (rec.notices || []).forEach(function(n){
        if(!n || !String(n.t || "").trim()) return;
        srchAdd(out, {cat:"memo", date:k, icon:"📢", badge:"알림장",
          title:"📢 " + String(n.t).slice(0, 30), text:[n.due ? "기한 " + n.due : "", mdLabel(k)].filter(Boolean).join(" · "),
          hay:String(n.t) + " " + String(n.due || "") + " 알림장", nav:{view:"day", date:k}});
      });
      (rec.tasks || []).forEach(function(t){
        if(!t || !String(t.t || "").trim()) return;
        srchAdd(out, {cat:"memo", date:k, icon:"🔔", badge:"할 일",
          title:"🔔 " + String(t.t).slice(0, 30), text:[t.tm ? t.tm : "", t.done ? "끝냄" : "남음", mdLabel(k)].filter(Boolean).join(" · "),
          hay:String(t.t) + " " + String(t.tm || "") + " 할일 할 일", nav:{view:"day", date:k}});
      });
      var pn = rec.pnotes;
      if(pn && typeof pn === "object" && !Array.isArray(pn)){
        Object.keys(pn).forEach(function(pno){
          var m = pn[pno] && pn[pno].memo;
          if(!String(m || "").trim()) return;
          srchAdd(out, {cat:"memo", date:k, icon:"✏️", badge:"수업 필기",
            title:mdLabel(k) + " " + pno + "교시 수업 필기", text:String(m),
            hay:String(m), nav:{view:"day", date:k}});
        });
      }
    });
    /* 회의 · 업무 메모 */
    workMemoItems().forEach(function(x){
      srchAdd(out, {cat:"meet", date:x.date, icon:"💼", badge:"업무 메모",
        title:mdLabel(x.date) + " 업무 메모", text:String(x.text || ""),
        hay:String(x.text || "") + " 업무 메모", nav:{view:"meet", date:x.date}});
    });
    meetingItems().forEach(function(x){
      srchAdd(out, {cat:"meet", date:x.date, icon:"🗣️", badge:"회의",
        title:String(x.title || "회의 기록"), text:String(x.text || ""),
        hay:String(x.title || "") + " " + String(x.text || "") + " 회의",
        nav:{view:"meet", date:x.date}});
    });
    /* 체크리스트 */
    (DB.checks || []).forEach(function(c){
      if(!c || !String(c.title || "").trim()) return;
      var d = c.doneAt ? iso(new Date(c.doneAt)) : (c.createdAt ? iso(new Date(c.createdAt)) : "");
      srchAdd(out, {cat:"meet", date:d, icon:"✅", badge:"체크리스트",
        title:String(c.title), text:"O " + ((c.marks || []).length) + "명" + (c.doneAt ? " · 끝냄" : " · 진행 중"),
        hay:String(c.title) + " 체크리스트", nav:{view:"check"}});
    });
    /* 최신 날짜 먼저 — 같은 날은 누가기록·상담 같은 ‘기록’이 먼저 */
    var ORD = {rec:0, counsel:1, att:2, memo:3, meet:4};
    out.sort(function(a, b){
      if(a.date !== b.date) return String(b.date).localeCompare(String(a.date));
      var o = (ORD[a.cat] || 0) - (ORD[b.cat] || 0);
      return o || String(a.title).localeCompare(String(b.title));
    });
    return out;
  }
  function srchMatch(it, q){
    if(!q) return true;
    var toks = q.toLowerCase().split(/\s+/).filter(Boolean);
    var hay = (it.hay + " " + it.title + " " + it.text + " " + it.date + " " + mdLabel(it.date)).toLowerCase();
    return toks.every(function(t){ return hay.indexOf(t) >= 0; });
  }
  function srchHi(text, q){
    var s = esc(String(text || ""));
    if(!q) return s;
    q.toLowerCase().split(/\s+/).filter(Boolean).forEach(function(t){
      var re = new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig");
      s = s.replace(re, "<mark>$1</mark>");
    });
    return s;
  }
  function renderSrchChips(){
    var host = $("#srchChips");
    if(!host) return;
    host.innerHTML = SRCH_CATS.map(function(c){
      return '<button class="fchip' + (c.k === srchCat ? " on" : "") + '" type="button" data-srch="' + c.k + '">' + c.label + '</button>';
    }).join("");
  }
  function renderSrch(){
    var host = $("#srchList");
    if(!host) return;
    var q = String(srchQ || "").trim();
    var all = srchRows.filter(function(it){ return srchCat === "all" || it.cat === srchCat; })
                      .filter(function(it){ return srchMatch(it, q); });
    var LIM = 80;
    if($("#srchSum")){
      $("#srchSum").textContent = q
        ? "‘" + q + "’ · " + all.length + "건" + (all.length > LIM ? " 중 최근 " + LIM + "건" : "")
        : "최근 기록 " + Math.min(all.length, LIM) + "건 · 낱말을 넣으면 좁혀져요";
    }
    if(!all.length){
      host.innerHTML = '<div class="srch-empty">' + (q
        ? "‘" + esc(q) + "’가 들어간 기록이 없어요.<br>학생 이름 · 낱말 · 날짜(12월 4일)로 다시 찾아보세요."
        : "아직 찾을 기록이 없어요.") + '</div>';
      return;
    }
    host.innerHTML = all.slice(0, LIM).map(function(it, i){
      var d = it.date ? (mdLabel(it.date) + "(" + DOW[parseISO(it.date).getDay()] + ")") : "";
      return '<button type="button" class="srch-row" data-sr="' + i + '">' +
        '<span class="sr-badge">' + it.icon + ' ' + it.badge + '</span>' +
        '<span class="sr-b2"><span class="sr-t">' + srchHi(it.title, q) + '</span>' +
          (it.text ? '<span class="sr-x">' + srchHi(it.text, q) + '</span>' : '') +
          (d ? '<span class="sr-d">' + esc(d) + '</span>' : '') +
        '</span></button>';
    }).join("");
    host._rows = all.slice(0, LIM);
  }
  function openSearch(q){
    srchRows = srchItems();
    srchQ = (q == null ? "" : String(q));
    srchCat = "all";
    if($("#srchInput")) $("#srchInput").value = srchQ;
    renderSrchChips();
    renderSrch();
    openModal("#srchModal");
    setTimeout(function(){ if($("#srchInput")) $("#srchInput").focus(); }, 80);
  }
  function srchFlash(el){
    if(!el) return;
    try{ el.scrollIntoView({block:"center", behavior:"smooth"}); }catch(e){ el.scrollIntoView(); }
    el.classList.add("srch-hit");
    setTimeout(function(){ el.classList.remove("srch-hit"); }, 1800);
  }
  function srchGo(it){
    if(!it) return;
    closeModal("#srchModal");
    var nav = it.nav || {};
    if(nav.view === "record"){
      recQ = ""; recSelNo = nav.no;
      if($("#rcSearch")) $("#rcSearch").value = "";
      showView("record");
      setTimeout(function(){ srchFlash(document.querySelector('[data-rcrec="' + nav.id + '"]')); }, 140);
      return;
    }
    if(nav.view === "counsel"){
      cSearchQ = "";
      if($("#cSearch")) $("#cSearch").value = "";
      showView("counsel");
      setTimeout(function(){ srchFlash(document.querySelector('[data-cid="' + nav.id + '"]')); }, 140);
      return;
    }
    if(nav.view === "att"){
      showView("att");
      setTimeout(function(){ try{ openAttDayModal(nav.date); }catch(e){} }, 150);
      return;
    }
    if(nav.view === "meet"){
      showView("info");
      setTimeout(function(){ try{ setWtTab("meet"); }catch(e){} }, 120);
      return;
    }
    if(nav.view === "check"){ showView("check"); return; }
    /* 날짜 기록 → 그 날 일지 팝업 */
    showView(nav.date === TODAY_ISO ? "today" : "week");
    setTimeout(function(){ try{ openDayModal(nav.date); }catch(e){} }, 120);
  }

  /* ============================================================
     v3.1.0 r11 — 🎓 D-day (DB.meta.ddays · 드라이브 백업·JSON에 함께)
     ============================================================ */
  function ddays(){
    if(!Array.isArray(DB.meta.ddays)) DB.meta.ddays = [];
    return DB.meta.ddays;
  }
  function ddayDiff(date){ return Math.round((parseISO(date) - parseISO(TODAY_ISO)) / 86400000); }
  function ddayLabel(date){
    if(!/^\d{4}-\d{2}-\d{2}$/.test(String(date || ""))) return "—";
    var d = ddayDiff(date);
    return d === 0 ? "D-DAY" : (d > 0 ? "D-" + d : "D+" + Math.abs(d));
  }
  function ddayUpcoming(){
    return ddays().filter(function(x){ return x && /^\d{4}-\d{2}-\d{2}$/.test(String(x.date || "")) && x.date >= TODAY_ISO; })
      .sort(function(a, b){
        if(!!a.pin !== !!b.pin) return a.pin ? -1 : 1;
        if(a.date !== b.date) return a.date < b.date ? -1 : 1;
        return String(a.title).localeCompare(String(b.title));
      });
  }
  function renderDday(){
    var host = $("#ddayStrip");
    if(!host) return;
    var up = ddayUpcoming().slice(0, 2);
    var html = up.map(function(x){
      return '<button class="dday-chip' + (x.pin ? " on" : "") + '" type="button" data-ddopen="' + esc(String(x.id)) + '" title="' + esc(x.title + " · " + mdLabel(x.date)) + '">' +
        '<span class="dd-n' + (x.pin ? " pin" : "") + '">' + (x.pin ? "⭐ " : "") + ddayLabel(x.date) + '</span>' +
        '<span class="dd-t">' + esc(x.title) + '</span>' +
        '<span class="dd-d">' + esc(mdLabel(x.date)) + '</span></button>';
    }).join("");
    html += '<button class="dday-add" id="ddayOpenBtn" type="button" title="D-day 관리">' +
      (ddays().length ? "🎓 D-day 관리" : "🎓 D-day 추가") + '</button>';
    host.innerHTML = html;
  }
  function renderDdayList(){
    var host = $("#ddayList");
    if(!host) return;
    var list = ddays().slice().sort(function(a, b){
      var pa = a.date < TODAY_ISO, pb = b.date < TODAY_ISO;
      if(pa !== pb) return pa ? 1 : -1;
      if(!!a.pin !== !!b.pin) return a.pin ? -1 : 1;
      return String(a.date).localeCompare(String(b.date));
    });
    if(!list.length){
      host.innerHTML = '<div class="dday-empty">아직 D-day가 없어요.<br>위에 <b>제목</b>과 <b>날짜</b>를 적고 <b>＋ 추가</b>를 눌러 주세요.</div>';
      return;
    }
    host.innerHTML = list.map(function(x){
      var past = x.date < TODAY_ISO;
      return '<div class="dday-row' + (past ? " past" : "") + '" data-ddid="' + esc(String(x.id)) + '">' +
        '<span class="dd-n' + (x.pin ? " pin" : "") + '">' + ddayLabel(x.date) + '</span>' +
        '<input type="text" maxlength="40" value="' + esc(x.title) + '" data-ddt="' + esc(String(x.id)) + '" aria-label="D-day 제목">' +
        '<input type="date" value="' + esc(x.date) + '" data-ddd="' + esc(String(x.id)) + '" aria-label="D-day 날짜">' +
        '<button type="button" class="pinbtn' + (x.pin ? " on" : "") + '" data-ddp="' + esc(String(x.id)) + '">' + (x.pin ? "⭐ 고정" : "☆ 고정") + '</button>' +
        '<button type="button" class="del" data-ddx="' + esc(String(x.id)) + '" aria-label="삭제">✕</button>' +
      '</div>';
    }).join("");
  }
  function ddaySave(){
    save();
    renderDday();
    renderDdayList();
  }
  function openDday(){
    if($("#ddayNewDate") && !$("#ddayNewDate").value) $("#ddayNewDate").value = TODAY_ISO;
    if($("#ddayNewTitle")) $("#ddayNewTitle").value = "";
    if($("#ddayNewPin")) $("#ddayNewPin").checked = false;
    renderDdayList();
    openModal("#ddayModal");
    setTimeout(function(){ if($("#ddayNewTitle")) $("#ddayNewTitle").focus(); }, 90);
  }
  function ddayAdd(){
    var t = String(($("#ddayNewTitle") || {}).value || "").trim();
    var d = String(($("#ddayNewDate") || {}).value || "").trim();
    if(!t){ toast("D-day 제목을 적어 주세요."); if($("#ddayNewTitle")) $("#ddayNewTitle").focus(); return; }
    if(!/^\d{4}-\d{2}-\d{2}$/.test(d)){ toast("D-day 날짜를 골라 주세요."); if($("#ddayNewDate")) $("#ddayNewDate").focus(); return; }
    ddays().push({id:"dd" + Date.now() + Math.random().toString(36).slice(2, 5), title:t, date:d,
      pin:!!(($("#ddayNewPin") || {}).checked), madeAt:Date.now()});
    ddaySave();
    $("#ddayNewTitle").value = ""; $("#ddayNewPin").checked = false;
    toast("🎓 D-day ‘" + t + "’ · " + ddayLabel(d) + " 를 더했어요");
    if($("#ddayNewTitle")) $("#ddayNewTitle").focus();
  }
"""

anchor = "  /* ---------------- v2.11.0 초기화 · 연결 ---------------- */"
assert anchor in html
html = html.replace(anchor, JS + "\n" + anchor, 1)

# ---------------------------------------------------------------- 초기화 연결
old_init = """    /* v3.1.0 r11 — 🌙/☀️ 한 번에 전환 */
    if($("#nightToggle")) $("#nightToggle").addEventListener("click", toggleNight);
    DB.settings.nightMode = !!DB.settings.nightMode;
    renderNightToggle();
"""
new_init = """    /* v3.1.0 r11 — 🌙/☀️ 한 번에 전환 */
    if($("#nightToggle")) $("#nightToggle").addEventListener("click", toggleNight);
    DB.settings.nightMode = !!DB.settings.nightMode;
    renderNightToggle();

    /* v3.1.0 r11 — 🔍 전체 검색 */
    if($("#searchBtn")) $("#searchBtn").addEventListener("click", function(){ openSearch(""); });
    if($("#srchClose")) $("#srchClose").addEventListener("click", function(){ closeModal("#srchModal"); });
    if($("#srchDone")) $("#srchDone").addEventListener("click", function(){ closeModal("#srchModal"); });
    if($("#srchInput")){
      $("#srchInput").addEventListener("input", function(){ srchQ = this.value; renderSrch(); });
      $("#srchInput").addEventListener("keydown", function(e){
        if(e.key === "Enter"){ e.preventDefault(); var b = $("#srchList").querySelector("[data-sr]"); if(b) b.click(); }
      });
    }
    if($("#srchChips")) $("#srchChips").addEventListener("click", function(e){
      var b = e.target.closest("[data-srch]"); if(!b) return;
      srchCat = b.dataset.srch; renderSrchChips(); renderSrch();
    });
    if($("#srchList")) $("#srchList").addEventListener("click", function(e){
      var b = e.target.closest("[data-sr]"); if(!b) return;
      var list = this._rows || [];
      srchGo(list[Number(b.dataset.sr)]);
    });
    document.addEventListener("keydown", function(e){
      if((e.ctrlKey || e.metaKey) && String(e.key).toLowerCase() === "k"){
        e.preventDefault();
        if($("#srchModal") && $("#srchModal").classList.contains("open")) closeModal("#srchModal");
        else openSearch("");
      }
    });

    /* v3.1.0 r11 — 🎓 D-day */
    if($("#ddayStrip")) $("#ddayStrip").addEventListener("click", function(e){
      if(e.target.closest("[data-ddopen]") || e.target.closest("#ddayOpenBtn")) openDday();
    });
    if($("#ddayClose")) $("#ddayClose").addEventListener("click", function(){ closeModal("#ddayModal"); });
    if($("#ddayDone")) $("#ddayDone").addEventListener("click", function(){ closeModal("#ddayModal"); });
    if($("#ddayAdd")) $("#ddayAdd").addEventListener("click", ddayAdd);
    if($("#ddayNewTitle")) $("#ddayNewTitle").addEventListener("keydown", function(e){
      if(e.key === "Enter"){ e.preventDefault(); ddayAdd(); }
    });
    if($("#ddayList")) $("#ddayList").addEventListener("click", function(e){
      var pin = e.target.closest("[data-ddp]");
      if(pin){
        var x = ddays().filter(function(v){ return String(v.id) === pin.dataset.ddp; })[0];
        if(x){ x.pin = !x.pin; ddaySave(); toast(x.pin ? "⭐ 상단에 고정했어요" : "고정을 풀었어요"); }
        return;
      }
      var del = e.target.closest("[data-ddx]");
      if(del){
        var y = ddays().filter(function(v){ return String(v.id) === del.dataset.ddx; })[0];
        if(!y) return;
        askConfirm("D-day 삭제", "‘" + y.title + "’ (" + mdLabel(y.date) + ")을 지울까요?", function(){
          DB.meta.ddays = ddays().filter(function(v){ return String(v.id) !== String(y.id); });
          ddaySave(); toast("🎓 D-day를 지웠어요");
        }, "지우기", "🎓");
      }
    });
    if($("#ddayList")){
      $("#ddayList").addEventListener("change", function(e){
        var t = e.target.closest("[data-ddt]"), d = e.target.closest("[data-ddd]");
        if(t){
          var x = ddays().filter(function(v){ return String(v.id) === t.dataset.ddt; })[0];
          if(x){ x.title = String(t.value || "").trim() || x.title; ddaySave(); }
          return;
        }
        if(d){
          var y = ddays().filter(function(v){ return String(v.id) === d.dataset.ddd; })[0];
          if(y && /^\d{4}-\d{2}-\d{2}$/.test(d.value)){ y.date = d.value; ddaySave(); }
        }
      });
    }
    renderDday();
"""
assert old_init in html
html = html.replace(old_init, new_init, 1)

# renderToday에서도 D-day 배지를 다시 (날짜가 바뀌거나 오늘 화면을 다시 그릴 때)
old_today = """    renderPeriods();
    renderTodayEvents();
    renderMemo();"""
new_today = """    renderPeriods();
    renderTodayEvents();
    renderMemo();
    try{ renderDday(); }catch(e){}"""
assert old_today in html
html = html.replace(old_today, new_today, 1)

# 검색 결과로 이동했을 때 잠깐 반짝이는 표시
old_css_anchor = """.srch-empty{padding:26px 6px;"""
new_css_anchor = """.srch-hit{animation:srchHit 1.8s ease-out;border-radius:14px}
@keyframes srchHit{0%,35%{box-shadow:0 0 0 3px #F1C860;background:#FFF6D8}100%{box-shadow:none}}
.srch-empty{padding:26px 6px;"""
assert old_css_anchor in html
html = html.replace(old_css_anchor, new_css_anchor, 1)

SRC.write_text(html, encoding="utf-8")
print("js patch ok", len(html))
