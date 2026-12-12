#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r17 — 코드 점검: ① 모든 인라인 <script> 문법 검사(esprima) ② 상담 저장 로직을 quickjs 로 실제 실행

브라우저(Playwright)가 이 환경에서 뜨지 않아, index.html 의 저장 핸들러 본문을 그대로 떼어
가짜 DB·가짜 폼으로 돌려 ‘수정하며 관련 학생 추가’의 결과를 값으로 확인합니다.
"""
import json, pathlib, re, sys
import esprima
import quickjs

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
HTML = (REPO / "index.html").read_text(encoding="utf-8")

ok, bad = [], []
def chk(name, cond, extra=""):
    (ok if cond else bad).append(name)
    print(("  OK  " if cond else " FAIL ") + name + ((" — " + str(extra)) if extra else ""))

# ---------- ① 인라인 스크립트 문법 ----------
print("[문법] 인라인 <script> 전체")
blocks = re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", HTML, re.S)
nlines = 0
errs = []
for attrs, body in blocks:
    if "application/json" in attrs:
        continue
    nlines += body.count("\n")
    try:
        esprima.parseScript(body)
    except Exception as e:
        errs.append((e.description if hasattr(e, "description") else str(e), getattr(e, "lineNumber", None)))
chk("인라인 스크립트 %d개 · %d줄 문법 통과" % (len(blocks), nlines), not errs, errs[:3])

# ---------- 저장 핸들러 본문 떼기 ----------
MARK = 'if($("#cSave")) $("#cSave").addEventListener("click", function(){'
i = HTML.index(MARK) + len(MARK)
depth = 1
j = i
while depth:
    c = HTML[j]
    if c == "{": depth += 1
    elif c == "}": depth -= 1
    j += 1
BODY = HTML[i:j - 1]
chk("저장 핸들러 본문 추출 (%d줄)" % BODY.count("\n"), "wasEdit" in BODY and "vinNext" not in BODY)

k = HTML.index("function cnNextCounselId(offset){")
d2, m = 1, HTML.index("{", k) + 1
while d2:
    c = HTML[m]
    if c == "{": d2 += 1
    elif c == "}": d2 -= 1
    m += 1
NEXTID = HTML[k:m]

STUB = r"""
var TODAY_ISO = "2026-12-12";
var DOW = ["일","월","화","수","목","금","토"];
var CN_KEYS = ["fact","voice","guide","plan"];
function parseISO(s){ var p = String(s).split("-"); return new Date(+p[0], +p[1]-1, +p[2]); }
function pad(n){ return (n<10?"0":"")+n; }
function mdLabel(s){ var d = parseISO(s); return (d.getMonth()+1)+"월 "+d.getDate()+"일"; }
var STU = {24:"권아린",26:"남지안",27:"심하람",21:"송도현",22:"홍시은",10:"임하윤",12:"한지민",14:"문준서"};
function nameOf(no){ return STU[no] || ("?"+no); }
var TOASTS = [];
function toast(m){ TOASTS.push(m); }
var saved = null, lastSaveOK = true;
var cFilter = null, cTargetFilter = "all", cSearchQ = "";
function counselHit(r){ return true; }
function isFollow(r){ return !!(r && r.followup); }
function targetOfCounsel(r){ return (r && r.target) || "student"; }
function save(){ SAVES++; } var SAVES = 0;
function renderCounsel(){ RENDERS++; } var RENDERS = 0;
var cPhotos = [];
function cnPhotoCommit(){}
function cnPhotoGc(){}
var SEL = [], QUAD = {fact:"",voice:"",guide:"",plan:""};
function cnWhoList(){ return SEL.slice(); }
function cnQuadGet(){ return {fact:QUAD.fact, voice:QUAD.voice, guide:QUAD.guide, plan:QUAD.plan}; }
var FIELDS = {cDate:"2026-11-05", cTarget:"student", cMethod:"면담", cTopic:"교우관계", cFollow:false};
function $(sel){
  if(sel === "#cDate") return {value:FIELDS.cDate};
  if(sel === "#cTarget") return {value:FIELDS.cTarget};
  if(sel === "#cMethod") return {value:FIELDS.cMethod};
  if(sel === "#cTopic") return {value:FIELDS.cTopic};
  if(sel === "#cFollow") return {checked:FIELDS.cFollow};
  if(sel === "#cSave") return {};
  return {hidden:false, value:"", checked:false, classList:{add:function(){}, remove:function(){}}};
}
var DB = {counsel:[]};
"""

def run(js):
    ctx = quickjs.Context()
    ctx.eval(js)
    return ctx

base = STUB + NEXTID + "\nfunction handleSave(){" + BODY + "}\nfunction getDB(){ return JSON.parse(JSON.stringify(DB)); }\nfunction getToasts(){ return TOASTS; }\nfunction reset(){ TOASTS = []; cFilter = null; cTargetFilter = 'all'; SAVES = 0; RENDERS = 0; }\n"

def mk(recs, sel, quad, fields, edit_id):
    js = base
    js += "\nDB.counsel = %s;" % json.dumps(recs, ensure_ascii=False)
    js += "\nSEL = %s;" % json.dumps(sel)
    js += "\nQUAD = %s;" % json.dumps(quad, ensure_ascii=False)
    js += "\nFIELDS = Object.assign(FIELDS, %s);" % json.dumps(fields, ensure_ascii=False)
    js += "\ncEditId = %s;" % ("null" if edit_id is None else str(edit_id))
    js += "\nhandleSave();"
    return run(js)

PART = {"fact": "쉬는 시간에 다퉜음", "voice": "서운했다고 함", "guide": "서로 말해 보기", "plan": "내일 확인"}
REC = [{"id": 1013, "no": 24, "target": "parent", "method": "전화", "topic": "교우관계",
        "date": "11월 5일", "dateISO": "2026-11-05", "parts": dict(PART), "followup": False}]

print("\n[로직 1] 수정 + 관련 학생 1명 추가")
c = mk(REC, [24, 26], PART, {"cDate": "2026-11-05", "cTarget": "parent", "cMethod": "전화", "cTopic": "교우관계"}, 1013)
db = json.loads(c.eval("JSON.stringify(getDB())"))
cs = db["counsel"]
rec = [r for r in cs if r["id"] == 1013][0]
added = [r for r in cs if r["no"] == 26]
chk("기존 기록 그대로 1건 유지(수정)", rec["id"] == 1013 and rec["no"] == 24, (rec["id"], rec["no"]))
chk("추가 학생 26 기록 1건", len(added) == 1, len(added))
chk("전체 1 → 2건", len(cs) == 2, len(cs))
if added:
    a = added[0]
    chk("같은 날짜·대상·방법·주제", (a["dateISO"], a["target"], a["method"], a["topic"]) == (rec["dateISO"], rec["target"], rec["method"], rec["topic"]),
        (a["dateISO"], a["target"], a["method"], a["topic"]))
    chk("4칸 내용 같음", a["parts"] == rec["parts"], a["parts"])
    chk("id 겹치지 않음", a["id"] != 1013 and a["id"] not in [x["id"] for x in cs if x is not a], a["id"])
chk("토스트", "권아린 외 1명" in c.eval("JSON.stringify(getToasts())") and "수정·추가" in c.eval("JSON.stringify(getToasts())"), c.eval("JSON.stringify(getToasts())"))
chk("저장·그리기 1회씩", c.eval("SAVES") == 1 and c.eval("RENDERS") == 1, (c.eval("SAVES"), c.eval("RENDERS")))

print("\n[로직 2] 원래 학생 해제 → 다른 학생 두 명만")
REC2 = [{"id": 1012, "no": 27, "target": "student", "method": "면담", "topic": "정서·마음",
         "date": "10월 21일", "dateISO": "2026-10-21", "parts": dict(PART), "followup": False}]
c = mk(REC2, [21, 22], PART, {"cDate": "2026-10-21", "cTarget": "student", "cMethod": "면담", "cTopic": "정서·마음"}, 1012)
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
rec = [r for r in cs if r["id"] == 1012][0]
chk("기록이 첫 학생(21) 기록으로", rec["no"] == 21, rec["no"])
chk("학생 22 새 기록", len([r for r in cs if r["no"] == 22]) == 1, [(r["no"], r["id"]) for r in cs])
chk("학생 27에게 남는 기록 없음", not [r for r in cs if r["no"] == 27], [(r["no"], r["id"]) for r in cs])
chk("전체 2건", len(cs) == 2, len(cs))
chk("토스트 — 수정·추가", "수정·추가" in c.eval("JSON.stringify(getToasts())"), c.eval("JSON.stringify(getToasts())"))

print("\n[로직 2b] 원래 학생 해제 → 다른 학생 한 명만")
c = mk(REC2, [21], PART, {"cDate": "2026-10-21", "cTarget": "student", "cMethod": "면담", "cTopic": "정서·마음"}, 1012)
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
chk("기록이 학생 21 것으로 옮겨감", len(cs) == 1 and cs[0]["id"] == 1012 and cs[0]["no"] == 21, [(r["no"], r["id"]) for r in cs])
chk("토스트 — 학생을 바꿔", "학생을 바꿔" in c.eval("JSON.stringify(getToasts())"), c.eval("JSON.stringify(getToasts())"))

print("\n[로직 3] 한 명만 고쳐 저장 (새 기록 없음)")
c = mk(REC, [24], PART, {"cDate": "2026-11-05", "cTarget": "parent", "cMethod": "전화", "cTopic": "학습"}, 1013)
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
chk("기록 수 그대로 1건", len(cs) == 1, len(cs))
chk("주제가 고쳐짐", cs[0]["topic"] == "학습", cs[0]["topic"])
t = c.eval("JSON.stringify(getToasts())")
chk("토스트 — 수정했어요", "수정했어요" in t and "외 " not in t, t)

print("\n[로직 4] 후속 확인을 켜고 두 명 저장")
c = mk(REC, [24, 26], PART, {"cDate": "2026-11-05", "cTarget": "parent", "cMethod": "전화", "cTopic": "교우관계", "cFollow": True}, 1013)
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
chk("두 기록 모두 후속 확인", all(r["followup"] for r in cs) and len(cs) == 2, [(r["no"], r["followup"]) for r in cs])

print("\n[로직 5] 사진이 붙은 기록을 두 명에게")
c = mk(REC, [24, 26], PART, {"cDate": "2026-11-05", "cTarget": "parent", "cMethod": "전화", "cTopic": "교우관계"}, 1013)
c.eval("cPhotos = [{id:'ph1'},{id:'ph2'}]; SEL=[24,26]; cEditId=1013; DB.counsel=[{id:1013,no:24,target:'parent',method:'전화',topic:'교우관계',dateISO:'2026-11-05',parts:%s,followup:false}]; TOASTS=[]; handleSave();"
       % json.dumps(PART, ensure_ascii=False))
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
chk("두 기록 모두 같은 사진 id", all(r.get("photos") == ["ph1", "ph2"] for r in cs) and len(cs) == 2, [(r["no"], r.get("photos")) for r in cs])

print("\n[로직 6] 새 상담(수정 아님) 다중 저장 — 예전 동작 그대로")
c = mk([], [24, 26, 27], PART, {"cDate": "2026-12-12", "cTarget": "student", "cMethod": "면담", "cTopic": "교우관계"}, None)
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
chk("학생 수만큼 3건", len(cs) == 3, len(cs))
chk("토스트 — 각각 저장", "3건을 각각 저장" in c.eval("JSON.stringify(getToasts())"), c.eval("JSON.stringify(getToasts())"))
chk("id 모두 다름", len({r["id"] for r in cs}) == 3, [r["id"] for r in cs])

print("\n[로직 7] 고치던 기록이 사라진 경우 (다른 기기에서 삭제)")
c = mk([], [24, 26], PART, {"cDate": "2026-11-05", "cTarget": "parent", "cMethod": "전화", "cTopic": "교우관계"}, 9999)
cs = json.loads(c.eval("JSON.stringify(getDB())"))["counsel"]
chk("새 기록 2건으로 남김", len(cs) == 2 and {r["no"] for r in cs} == {24, 26}, [(r["no"], r["id"]) for r in cs])

print("\n=== %d OK / %d FAIL ===" % (len(ok), len(bad)))
if bad:
    print("FAIL:", bad)
    sys.exit(1)
