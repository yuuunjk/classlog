# -*- coding: utf-8 -*-
"""v3.1.0 r11 — 구글 드라이브 5개 폴더 분리 연결 (학급일지 백업 / 주간학습안내 / 수행평가 계획 / 자리배치 / 학생명부)
   downloads/classlog_apps-script.gs 를 최신화합니다."""
import pathlib

GS = pathlib.Path("/workspace/downloads/classlog_apps-script.gs")
s = GS.read_text(encoding="utf-8")

# ---------------------------------------------------------------- 1) 머리말
old = """ * - doGet : action=ping | sync | roster | info | files | timetable | evalfiles | evalhwpx | backupList | backupGet
 *           (JSON / JSONP 모두 지원 — callback 파라미터)
 *   · evalfiles : 드라이브 폴더의 .hwpx 중 수행평가 계획 파일 목록 (v2.9.0)
 *   · evalhwpx  : 고른 .hwpx 안의 표를 행/칸 글자로 돌려줌 → 앱이 수행평가 항목을 만듭니다"""
new = """ * - doGet : action=ping | sync | roster | info | files | timetable | evalfiles | evalhwpx | backupList | backupGet | folders
 *           (JSON / JSONP 모두 지원 — callback 파라미터)
 *   · files     : 주간학습안내 폴더(+예전 백업 폴더)의 .hwpx 목록 — v3.1.0 r11
 *   · timetable : 파일 하나의 표를 돌려줌 (id 없으면 주간학습안내 폴더에서 시간표/주간학습안내 .hwpx)
 *   · evalfiles : 수행평가 계획 폴더의 .hwpx 목록 (v2.9.0)
 *   · evalhwpx  : 고른 .hwpx 안의 표를 행/칸 글자로 돌려줌 → 앱이 수행평가 항목을 만듭니다
 *   · folders   : 다섯 폴더(백업·주간학습안내·수행평가·자리배치·학생명부)가 잘 열리는지 확인"""
assert old in s
s = s.replace(old, new, 1)

# ---------------------------------------------------------------- 2) 폴더 ID 다섯 개
old = """const BACKUP_FOLDER = '학급일지 백업';
const BACKUP_FOLDER_ID = '1f_qqFTuBE6kil0ZhBvFVrwBB5SDJ8mgW';
const TIMETABLE_FOLDER_ID = BACKUP_FOLDER_ID;   // 시간표 한글 파일을 두는 폴더(기본: 백업 폴더)
const TIMETABLE_KEYWORD = '시간표';             // 파일 이름에 이 낱말이 들어간 .hwpx 를 먼저 찾습니다
const EVAL_KEYWORD = '평가';                    // 수행평가 계획 .hwpx 를 찾을 때 쓰는 낱말 (v2.9.0)
const EVAL_FOLDER_ID = TIMETABLE_FOLDER_ID;     // 평가 계획 한글 파일도 같은 드라이브 폴더에서 찾습니다"""
new = """const BACKUP_FOLDER = '학급일지 백업';
/* v3.1.0 r11 — 사용자가 정리한 드라이브 폴더 다섯 개를 따로 씁니다.
   · 학급일지 백업   : classlog-backup-날짜.json (자동 백업)
   · 주간학습안내     : 주차별 .hwpx 시간표·주간학습안내 (자동 채우기가 여기서 골라요)
   · 수행평가 계획     : 수행평가 계획 .hwpx
   · 자리배치         : 자리배치 관련 한글·이미지 파일
   · 학생명부         : 학생 명부 한글·엑셀 파일 */
const BACKUP_FOLDER_ID   = '1I33TD6kWhYpIFrGeDjPBSJ6DnY6IvSRu';   // 학급일지 백업
const WEEKLY_FOLDER_ID   = '1vOsMPiGLToLcE7hAjjKwNu-lxphIbNc5';   // 주간학습안내
const EVAL_FOLDER_ID     = '1U2QOlDXbpVXxCBWZV4KLFss86wKSpago';   // 수행평가 계획
const SEATING_FOLDER_ID  = '1H7BSXKpQwa2o-IZExwVfCU6skWIjc6oV';   // 자리배치
const ROSTER_FOLDER_ID   = '1jjlNhGz_S-vOJmVsjHwqmn7JhQ6E0UJj';   // 학생명부
const TIMETABLE_FOLDER_ID = WEEKLY_FOLDER_ID;   // 시간표·주간학습안내를 두는 폴더 (v3.1.0 r11)
const TIMETABLE_KEYWORD = '시간표';             // 파일 이름에 이 낱말이 들어간 .hwpx 를 먼저 찾습니다
const WEEKLY_KEYWORD = '주간학습';              // 주간학습안내 .hwpx (v3.1.0 r11)
const EVAL_KEYWORD = '평가';                    // 수행평가 계획 .hwpx 를 찾을 때 쓰는 낱말 (v2.9.0)"""
assert old in s
s = s.replace(old, new, 1)

# ---------------------------------------------------------------- 3) files / timetable / folders 액션
old = """    if (action === 'files') {
      return out_({ ok: true, ts: now_(), folder: TIMETABLE_FOLDER_ID, files: listFolderFiles_(p.folder || TIMETABLE_FOLDER_ID) }, p.callback);
    }"""
new = """    if (action === 'files') {
      /* v3.1.0 r11 — 주간학습안내 폴더를 먼저, 예전에 백업 폴더에 넣어 둔 파일도 함께(하위 호환) */
      var wf = p.folder ? listFolderFiles_(p.folder) : listWeeklyFiles_();
      return out_({ ok: true, ts: now_(), folder: p.folder || WEEKLY_FOLDER_ID,
        folderName: WEEKLY_FOLDER_NAME, files: wf }, p.callback);
    }
    if (action === 'folders') {
      return out_({ ok: true, ts: now_(), folders: folderReport_() }, p.callback);
    }"""
assert old in s
s = s.replace(old, new, 1)

old = """    if (action === 'timetable') {
      var tf = pickTimetableFile_(p.folder || TIMETABLE_FOLDER_ID, p.id);
      if (!tf) return out_({ ok: false, error: '폴더에 .hwpx 시간표 파일이 없어요. 한글에서 .hwpx 로 저장해 두면 찾을 수 있어요.' }, p.callback);
      var parsed = readHwpxTimetable_(tf);
      return out_({ ok: true, ts: now_(), folder: TIMETABLE_FOLDER_ID, file: { id: tf.getId(), name: tf.getName() }, tables: parsed }, p.callback);
    }"""
new = """    if (action === 'timetable') {
      var tf = pickTimetableFile_(p.folder || '', p.id);
      if (!tf) return out_({ ok: false, error: '주간학습안내 폴더에 .hwpx 파일이 없어요. 한글에서 .hwpx 로 저장해 두면 찾을 수 있어요.' }, p.callback);
      var parsed = readHwpxTimetable_(tf);
      return out_({ ok: true, ts: now_(), folder: WEEKLY_FOLDER_ID, file: { id: tf.getId(), name: tf.getName() }, tables: parsed }, p.callback);
    }"""
assert old in s
s = s.replace(old, new, 1)

# ---------------------------------------------------------------- 4) 목록 함수 — 폴더 하나 / 합친 목록
old = """function listFolderFiles_(folderId) {
  var folder = getFolder_(folderId);
  var it = folder.getFiles();"""
new = """/** v3.1.0 r11 — 폴더 이름 (응답에 함께 돌려줌) */
const WEEKLY_FOLDER_NAME = '주간학습안내';

/** 폴더 하나의 파일 목록 (없는 폴더면 빈 목록) */
function listFolderFilesIn_(folder) {
  var it = folder.getFiles();"""
assert old in s
s = s.replace(old, new, 1)

old = """    return a.name < b.name ? -1 : a.name > b.name ? 1 : 0;
  });
  return out;
}

/** 폴더에서 시간표로 쓸 .hwpx 고르기 — id 가 있으면 그 파일, 없으면 이름에 '시간표' 가 든 .hwpx */
function pickTimetableFile_(folderId, id) {
  if (id) {
    try { return DriveApp.getFileById(String(id)); } catch (e) { return null; }
  }
  var folder = getFolder_(folderId);
  var it = folder.getFiles();
  var first = null;
  while (it.hasNext()) {
    var f = it.next();
    var n = f.getName();
    if (!/\\.hwpx$/i.test(n)) continue;
    if (n.indexOf(TIMETABLE_KEYWORD) >= 0) return f;
    if (!first) first = f;
  }
  return first;
}"""
new = """    return a.name < b.name ? -1 : a.name > b.name ? 1 : 0;
  });
  return out;
}

/** 폴더 ID 로 목록 — 폴더가 없거나 권한이 없으면 빈 목록 */
function listFolderFiles_(folderId) {
  var id = folderId || TIMETABLE_FOLDER_ID;
  try { return listFolderFilesIn_(DriveApp.getFolderById(String(id))); } catch (e) { return []; }
}

/** v3.1.0 r11 — 주간학습안내 폴더 + (예전에 쓰던) 학급일지 백업 폴더를 합친 목록
 *  · 같은 파일은 한 번만, from 으로 어느 폴더에서 왔는지 알려 줍니다. */
function listWeeklyFiles_() {
  var out = [], seen = {};
  function put(list, src) {
    (list || []).forEach(function (f) {
      if (!f || seen[f.id]) return;
      seen[f.id] = 1;
      f.from = src;
      out.push(f);
    });
  }
  put(listFolderFiles_(WEEKLY_FOLDER_ID), 'weekly');
  put(listFolderFiles_(BACKUP_FOLDER_ID), 'backup');
  function rank(f) {
    var n = String(f.name || '');
    if (f.kind !== 'hwpx') return 9;
    if (n.indexOf(WEEKLY_KEYWORD) >= 0) return 0;
    if (n.indexOf(TIMETABLE_KEYWORD) >= 0) return 1;
    return 2;
  }
  out.sort(function (a, b) {
    var ra = rank(a), rb = rank(b);
    if (ra !== rb) return ra - rb;
    var ua = String(a.updated || ''), ub = String(b.updated || '');
    if (ua !== ub) return ua < ub ? 1 : -1;      /* 최근에 올린 파일 먼저 */
    return a.name < b.name ? -1 : a.name > b.name ? 1 : 0;
  });
  return out;
}

/** v3.1.0 r11 — 다섯 폴더가 잘 열리는지 확인 (action=folders) */
function folderReport_() {
  var defs = [
    { k: 'backup',  name: '학급일지 백업',   id: BACKUP_FOLDER_ID },
    { k: 'weekly',  name: WEEKLY_FOLDER_NAME, id: WEEKLY_FOLDER_ID },
    { k: 'eval',    name: '수행평가 계획',   id: EVAL_FOLDER_ID },
    { k: 'seating', name: '자리배치',        id: SEATING_FOLDER_ID },
    { k: 'roster',  name: '학생명부',        id: ROSTER_FOLDER_ID }
  ];
  return defs.map(function (d) {
    var r = { key: d.k, name: d.name, id: d.id, ok: false, files: 0 };
    try {
      var f = DriveApp.getFolderById(d.id);
      r.ok = true;
      r.name = f.getName();
      r.files = listFolderFilesIn_(f).length;
    } catch (e) { r.error = String((e && e.message) || e); }
    return r;
  });
}

/** 폴더에서 시간표로 쓸 .hwpx 고르기 — id 가 있으면 그 파일,
 *  없으면 (v3.1.0 r11) 주간학습안내 폴더 → 예전 백업 폴더 차례로 보며
 *  이름에 '주간학습' · '시간표' 가 든 .hwpx. */
function pickTimetableFile_(folderId, id) {
  if (id) {
    try { return DriveApp.getFileById(String(id)); } catch (e) { return null; }
  }
  var folders = [];
  if (folderId) folders.push(folderId);
  else { folders.push(WEEKLY_FOLDER_ID, BACKUP_FOLDER_ID); }
  var first = null;
  for (var i = 0; i < folders.length; i++) {
    var it;
    try { it = DriveApp.getFolderById(String(folders[i])).getFiles(); } catch (e) { continue; }
    while (it.hasNext()) {
      var f = it.next();
      var n = f.getName();
      if (!/\\.hwpx$/i.test(n)) continue;
      if (n.indexOf(WEEKLY_KEYWORD) >= 0) return f;
      if (n.indexOf(TIMETABLE_KEYWORD) >= 0) return f;
      if (!first) first = f;
    }
  }
  return first;
}"""
assert old in s
s = s.replace(old, new, 1)

# getFolder_ — 기본 폴더는 백업 폴더로 (없으면 주간학습안내 폴더 시도)
old = """function getFolder_(folderId) {
  var id = folderId || TIMETABLE_FOLDER_ID;
  if (id) {
    try { return DriveApp.getFolderById(String(id)); } catch (e) {}
  }"""
new = """function getFolder_(folderId) {
  var id = folderId || BACKUP_FOLDER_ID;
  if (id) {
    try { return DriveApp.getFolderById(String(id)); } catch (e) {}
  }"""
assert old in s
s = s.replace(old, new, 1)

# ---------------------------------------------------------------- 5) 수행평가 폴더 응답 이름
old = """    if (action === 'evalfiles') {
      return out_({ ok: true, ts: now_(), folder: EVAL_FOLDER_ID, files: listEvalFiles_(p.folder || EVAL_FOLDER_ID) }, p.callback);
    }"""
new = """    if (action === 'evalfiles') {
      return out_({ ok: true, ts: now_(), folder: EVAL_FOLDER_ID, folderName: '수행평가 계획',
        files: listEvalFiles_(p.folder || EVAL_FOLDER_ID) }, p.callback);
    }"""
assert old in s
s = s.replace(old, new, 1)

# ---------------------------------------------------------------- 6) setup — 폴더 안내
old = """function setup() {"""
new = """function setup() {
  /* v3.1.0 r11 — 다섯 폴더를 한 번 확인해 로그에 남깁니다: 백업 · 주간학습안내 · 수행평가 계획 · 자리배치 · 학생명부 */
  folderReport_().forEach(function (f) {
    Logger.log((f.ok ? 'OK   ' : 'FAIL ') + f.name + ' (' + f.id + ') files=' + f.files + (f.error ? ' · ' + f.error : ''));
  });"""
assert old in s
s = s.replace(old, new, 1)

GS.write_text(s, encoding="utf-8")
print("gs ok", len(s))
