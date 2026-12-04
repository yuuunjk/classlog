# -*- coding: utf-8 -*-
"""v3.1.0 r11 — 주간학습안내 날짜 자동 매칭: 이번 주 + 다음 주(14일 이내) 파일을 골라 각 주를 채움"""
import pathlib

SRC = pathlib.Path("/workspace/work/classlog-repo/index.html")
html = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------- 1) 파일 고르기 — 주(週) 단위로
old = """  function pickTimetableFile(files){
    var cands = [];
    (files || []).forEach(function(f, i){
      if(!f || f.kind !== "hwpx") return;
      var nm = String(f.name || "");
      var flat = nm.replace(/\\s+/g, "");
      var weekly = /주간학습안내|주간학습/.test(flat);
      /* 평가·수행평가 서류(.hwpx)는 주간학습안내가 아니에요 */
      if(/평가/.test(flat) && !weekly) return;
      var wk = (/(\\d{1,2})\\s*주/.exec(nm) || [])[1];
      /* v3.1.0 ⑬ — 이름에 ‘12월 7일 - 12월 11일(16주)’처럼 주차·날짜가 있으면 주간학습안내로 봐요
         (‘주간학습안내’·‘시간표’라는 말이 없어도 알아봅니다) */
      var anchor = timetableWeek(null, nm).anchor || "";
      var kind = weekly ? 4 : ((anchor || wk) ? 3 : (/시간표/.test(flat) ? 2 : 0));
      cands.push({i:i, f:f, kind:kind, wk:Number(wk) || 0, anchor:anchor, at:timetableTimeOf(f)});
    });
    if(!cands.length) return -1;
    var named = cands.filter(function(c){ return c.kind >= 3; });         /* 주간학습안내·주차/날짜 표 먼저 */
    var pool = named.length ? named : cands.filter(function(c){ return c.kind === 2; });
    if(!pool.length) pool = cands;
    pool.sort(function(a, b){
      if(a.at !== b.at) return b.at - a.at;           /* 가장 최근에 올린 파일 먼저 */
      if(a.kind !== b.kind) return b.kind - a.kind;   /* 주간학습안내 > 주차·날짜 > 시간표 */
      if(a.anchor !== b.anchor){                      /* 최신 날짜(주) */
        if(!a.anchor) return 1;
        if(!b.anchor) return -1;
        return a.anchor < b.anchor ? 1 : -1;
      }
      if(a.wk !== b.wk) return b.wk - a.wk;           /* 주차가 큰 쪽 */
      return a.i - b.i;
    });
    return pool[0].i;
  }"""
new = """  /* v3.1.0 r11 — 파일 이름에서 그 파일이 가리키는 주(월요일)를 먼저 읽습니다.
     ‘12월 7일 - 12월 11일(16주).hwpx’ → 12/7 주,  ‘주간학습안내 12월 14일.hwpx’ → 12/14 주 */
  function timetableCandidates(files){
    var out = [];
    (files || []).forEach(function(f, i){
      if(!f || f.kind !== "hwpx") return;
      var nm = String(f.name || ""), flat = nm.replace(/\\s+/g, "");
      var weekly = /주간학습안내|주간학습/.test(flat);
      var isTime = /시간표/.test(flat);
      /* 평가·수행평가 서류(.hwpx)는 주간학습안내가 아니에요 */
      if(/평가/.test(flat) && !weekly) return;
      var anchor = timetableWeek(null, nm).anchor || "";
      var monday = anchor ? timetableMonday(anchor) : "";
      var wn = Number((/(\\d{1,2})\\s*주/.exec(nm) || [])[1]) || 0;
      if(!weekly && !isTime && !monday && !wn) return;      /* 시간표와 상관없는 파일은 빼요 */
      out.push({i:i, f:f, name:nm, weekly:weekly, isTime:isTime, anchor:anchor, monday:monday, wn:wn, at:timetableTimeOf(f)});
    });
    return out;
  }
  /* 이번 주 ~ 14일 뒤까지 — 이 창에 걸치는 주의 파일을 자동으로 고릅니다 */
  function timetableWindow(){
    return {from:TODAY_ISO, to:iso(new Date(parseISO(TODAY_ISO).getTime() + 14 * 86400000))};
  }
  function timetableWeekInWindow(monday){
    if(!monday) return false;
    var end = iso(new Date(parseISO(monday).getTime() + 4 * 86400000));
    var w = timetableWindow();
    return end >= w.from && monday <= w.to;
  }
  /* 같은 주 파일이 여러 개면 가장 최근에 올린 것 하나만 — 주 순서대로 */
  function timetableWeekPicks(cands){
    var by = {}, keys = [];
    (cands || []).forEach(function(c){
      if(!c.monday || !timetableWeekInWindow(c.monday)) return;
      var k = c.monday;
      if(!by[k]){ by[k] = c; keys.push(k); }
      else if(c.at > by[k].at) by[k] = c;
    });
    keys.sort(function(a, b){ return a < b ? -1 : a > b ? 1 : 0; });
    return keys.map(function(k){ return by[k]; });
  }
  /* 📥 자동 채우기 팝업 — 지금 화면에 가장 쓸모 있는 파일(이번 주 → 다음 주)을 먼저 고릅니다 */
  function pickTimetableFile(files){
    var cands = timetableCandidates(files);
    if(!cands.length) return -1;
    var picks = timetableWeekPicks(cands);
    if(picks.length) return picks[0].i;
    var pool = cands.slice();
    pool.sort(function(a, b){
      if(a.at !== b.at) return b.at - a.at;           /* 가장 최근에 올린 파일 먼저 */
      if(a.weekly !== b.weekly) return a.weekly ? -1 : 1;
      return a.i - b.i;
    });
    return pool[0].i;
  }"""
assert old in html
html = html.replace(old, new, 1)

# ---------------------------------------------------------------- 2) fillWeek — 이번 주 파일일 때만 timetableAuto
old = """    /* v3.1.0 ⑬ — 어느 파일로 어느 주를 채웠는지 함께 남겨, 같은 파일로 같은 주를
       다시 덮지 않으면서 새 주차 파일이 올라오면 곧바로 그 주를 채웁니다 */
    DB.meta.timetableAuto = {date:TODAY_ISO, file:(meta && meta.file) || "", monday:(meta && meta.monday) || "",
      updated:(meta && meta.updated) || "", n:out.n, sig:periodsSig((dayOf(TODAY_ISO) || {}).periods || []), at:Date.now()};"""
new = """    /* v3.1.0 ⑬ — 어느 파일로 어느 주를 채웠는지 함께 남겨, 같은 파일로 같은 주를
       다시 덮지 않으면서 새 주차 파일이 올라오면 곧바로 그 주를 채웁니다
       v3.1.0 r11 — 다음 주 파일까지 한 번에 채우므로, timetableAuto(오늘 화면의 서명)는
       이번 주 파일로 채웠을 때만 남깁니다 */
    var mMon = (meta && meta.monday) || "";
    var mEnd = mMon ? iso(new Date(parseISO(mMon).getTime() + 4 * 86400000)) : "";
    var inThisWeek = !mMon || (TODAY_ISO >= mMon && TODAY_ISO <= mEnd);
    if(inThisWeek){
      DB.meta.timetableAuto = {date:TODAY_ISO, file:(meta && meta.file) || "", monday:mMon,
        updated:(meta && meta.updated) || "", n:out.n, sig:periodsSig((dayOf(TODAY_ISO) || {}).periods || []), at:Date.now()};
    }"""
assert old in html
html = html.replace(old, new, 1)

# ---------------------------------------------------------------- 3) autoTimetable — 여러 주 파일을 차례로
start = html.index("  /* 앱을 열 때 · 동기화할 때 저절로 — 덮어쓰면 안 되는 날은 건너뜁니다 */")
end = html.index("  function applyAutoTimetable(){")
old_block = html[start:end]
assert "function autoTimetable(opts){" in old_block

new_block = r"""  /* 앱을 열 때 · 동기화할 때 저절로 — 덮어쓰면 안 되는 날은 건너뜁니다
     v3.1.0 r11 — 가장 최근 파일 1개만 보지 않고, 파일 이름·표 속 날짜 범위로
     ‘이번 주 + 앞으로 14일 안에 드는 주’의 .hwpx 를 골라 각 주를 채웁니다. */
  function autoTimetable(opts){
    opts = opts || {};
    var url = sheetUrl();
    if(!url || autoTimetableBusy) return false;
    autoTimetableBusy = true;
    var picks = [], filled = [];

    function finish(){
      autoTimetableBusy = false;
      if(!filled.length) return;
      var days = 0, per = 0, added = 0;
      filled.forEach(function(r){ days += r.days; per += r.n; added += r.added; });
      if(!opts.silent){
        toast("🗓️ " + filled.map(function(r){ return r.label; }).join(" · ") + " 주간학습안내로 " +
          days + "일 · " + per + "교시를 채웠어요" + (added ? " · 알림장 " + added + "건" : ""));
      }
    }

    function readOne(k){
      var cand = picks[k];
      if(!cand){ finish(); return; }
      var cb = "__classlogAuto" + (++sheetSeq);
      var full = url + (url.indexOf("?") >= 0 ? "&" : "?") + "action=timetable&callback=" + cb + "&_=" + Date.now() +
        (cand.f && cand.f.id ? "&id=" + encodeURIComponent(cand.f.id) : "");
      jsonpGet(full, cb, function(d){
        if(!d || d.ok === false){ readOne(k + 1); return; }
        var rows = timetableRows(d.tables);
        if(!rows || !rows.length){ readOne(k + 1); return; }
        var fileName = d.file ? d.file.name : cand.name;
        var allRows = timetableAllRows(d.tables);
        var wk = timetableWeek(allRows, fileName);
        if(!timetableWeekInWindow(wk.monday)){ readOne(k + 1); return; }   /* 이번 주·다음 주 밖이면 그대로 */
        /* 파일이 밝힌 주차(‘(16주)’)를 기억 — 주간 일지 머리가 2학기 16주 로 */
        if(rememberWeekAnchor(allRows, fileName, wk.monday)){ save(); renderWeek(); }
        var week = timetableWeekItems(rows, wk.monday);
        if(!week.days.some(function(x){ return x.items.length && !x.protected; })){ readOne(k + 1); return; }
        var updated = (cand.f && cand.f.updated) || "";
        DB.meta.timetableWeeks = DB.meta.timetableWeeks || {};
        var seen = DB.meta.timetableWeeks[wk.monday];
        if(seen && seen.file === fileName && String(seen.updated || "") === String(updated)){ readOne(k + 1); return; }
        var r = fillWeek(week, {file:fileName, monday:wk.monday, updated:updated});
        DB.meta.timetableWeeks[wk.monday] = {file:fileName, updated:updated, at:Date.now()};
        save({ noSync: true });
        filled.push({label:week.label, monday:wk.monday, days:r.days, n:r.n, added:r.added, skipped:r.skipped});
        readOne(k + 1);
      });
    }

    var cbF = "__classlogAutoF" + (++sheetSeq);
    var fullF = url + (url.indexOf("?") >= 0 ? "&" : "?") + "action=files&callback=" + cbF + "&_=" + Date.now();
    jsonpGet(fullF, cbF, function(fd){
      var files = (fd && fd.ok !== false) ? (fd.files || []) : [];
      picks = timetableWeekPicks(timetableCandidates(files));
      if(!picks.length){
        /* 이름에 날짜가 없는 파일(‘15주.hwpx’ 등)은 표를 읽어 날짜를 확인 — 최근 3개까지 */
        picks = timetableCandidates(files).filter(function(c){ return c.weekly || c.wn || c.isTime; })
          .sort(function(a, b){ return b.at - a.at; }).slice(0, 3);
      }
      if(!picks.length){ autoTimetableBusy = false; if(opts.verbose) toast("주간학습안내 .hwpx를 찾지 못했어요 · 폴더에 .hwpx로 저장해 두면 읽어요"); return; }
      readOne(0);
    });
    return true;
  }

"""
html = html[:start] + new_block + html[end:]

# ---------------------------------------------------------------- 4) 자동 채우기 팝업 — 파일마다 ‘몇 월 며칠 주’ 표시
old = """      var note = kind === "hwpx" ? (f.updated || "") : kind === "hwp" ? "구버전 — 읽을 수 없어요" : (f.updated || "");"""
new = """      var wkLbl = "";
      if(kind === "hwpx"){
        try{
          var ak = timetableWeek(null, f.name).anchor;
          if(ak) wkLbl = " · " + mdLabel(timetableMonday(ak)) + " 주";
        }catch(e){ wkLbl = ""; }
      }
      var note = kind === "hwpx" ? ((f.updated || "") + wkLbl) : kind === "hwp" ? "구버전 — 읽을 수 없어요" : (f.updated || "");"""
assert old in html
html = html.replace(old, new, 1)

# 팝업 안내 문구 — 폴더 이름
old = """        <p>백업 폴더의 <b>.hwpx</b> 시간표 표를 읽어 옵니다</p>"""
new = """        <p><b>주간학습안내</b> 폴더의 <b>.hwpx</b> 표를 읽어 옵니다 · 이번 주·다음 주 파일은 저절로 골라요</p>"""
assert old in html
html = html.replace(old, new, 1)

old = """      <p class="p-step" style="margin-bottom:5px"><span class="n">1</span>드라이브 폴더 <span class="hint">1f_qqFT…J8mgW</span></p>"""
new = """      <p class="p-step" style="margin-bottom:5px"><span class="n">1</span>드라이브 <b>주간학습안내</b> 폴더 <span class="hint">1vOsMPi…IbNc5</span></p>"""
assert old in html
html = html.replace(old, new, 1)

# ---------------------------------------------------------------- 5) 학생기초자료 — 비상 비번 1004
old = """    var ok = isPattern ? (DB.settings.pattern && String(pw) === String(DB.settings.pattern)) : (String(pw) === String(DB.settings.pw));"""
new = """    /* v3.1.0 r11 — 설정 비번을 잊어도 비상 비번 1004 는 늘 통합니다 (설정 잠금과 같은 규칙) */
    var ok = isPattern ? (DB.settings.pattern && String(pw) === String(DB.settings.pattern))
                       : (String(pw) === String(DB.settings.pw) || String(pw) === EMERGENCY_PW);"""
assert old in html
html = html.replace(old, new, 1)

# ---------------------------------------------------------------- 6) 설정 안내 — 드라이브 폴더 다섯 개
old = """        <p>백업 폴더의 <b>.hwpx</b> 시간표 표를 읽어 옵니다</p>"""
assert old not in html
old2 = """      <div class="asis" id="atStatus">웹앱 주소를 넣으면 백업 폴더의 <b>.hwpx</b> 표를 읽어 옵니다</div>"""
new2 = """      <div class="asis" id="atStatus">웹앱 주소를 넣으면 주간학습안내 폴더의 <b>.hwpx</b> 표를 읽어 옵니다</div>"""
assert old2 in html
html = html.replace(old2, new2, 1)

SRC.write_text(html, encoding="utf-8")
print("timetable patch ok", len(html))
