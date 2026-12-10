"""r9 검증용 시드 — 27명 · 여러 달 출결(결석/지각/조퇴/체험학습/서류) · 12개 평가"""
import json

NAMES = ["김하준","이서연","박도윤","최지우","정민서","강예준","김민준","윤시우","임하린","한지호",
         "오채원","서준혁","신다은","권태윤","이서아","장민재","조은설","백승우","문지안","유건우",
         "남서윤","홍도현","전하은","고은찬","문수아","양준서","배하율"]

students = []
for i, nm in enumerate(NAMES):
    students.append({"no": i+1, "name": nm, "gender": "남" if i % 2 == 0 else "여",
                     "birth": "", "phone": "", "memo": "",
                     "health": "② 우유" if i % 9 == 0 else ""})

def day(periods=None, att=None, memo=""):
    return {"periods": periods or [], "notices": [], "tasks": [], "memo": memo,
            "strokes": [], "pnotes": {}, "attendance": att or [],
            "journal": "", "work": {"memo": "", "strokes": []}}

def a(no, s, sub="", reason="", docs=None, time=""):
    o = {"no": no, "s": s, "sub": sub, "reason": reason}
    if docs is not None:
        o["docs"] = docs
    if time:
        o["time"] = time
    return o

P6 = [{"p": i+1, "sub": sub, "prog": "", "pages": "", "t1": "", "t2": ""}
      for i, sub in enumerate(["국어", "수학", "사회", "과학", "영어", "체육"])]

days = {}
days["2026-03-04"] = day(P6, [
    a(3, "abs", "인정", "독감"),
    a(7, "late", "병지각", "병원", time="09:35"),
    a(12, "early", "병조퇴", "치과", time="13:00"),
])
days["2026-04-08"] = day(P6, [
    a(5, "field", "체험", "체험", {"apply": True, "report": True}),
    a(9, "abs", "미인정", "무단", {}),
    a(21, "abs", "경조사", "조부상", {"paper": True, "proof": "submitted"}),
])
days["2026-05-12"] = day(P6, [
    a(2, "late", "미인정", "늦잠", time="09:20"),
    a(15, "field", "가족여행", "가족여행", {"apply": True}),
    a(27, "early", "가정사정", "가정사정", time="11:30"),
])
days["2026-06-10"] = day(P6, [
    a(4, "abs", "병결", "복통"),
    a(11, "abs", "병결", "장염"),
    a(18, "late", "경조사", "가정사정", time="09:10"),
])
days["2026-07-16"] = day(P6, [
    a(6, "field", "견학", "견학", {"apply": True, "report": True}),
    a(23, "early", "병조퇴", "몸살", time="14:00"),
])
days["2026-09-02"] = day(P6, [
    a(1, "abs", "인정", "고열"),
    a(13, "late", "병지각", "버스 지연", time="09:45"),
    a(20, "field", "체험", "체험", {"apply": True, "report": True}),
])
days["2026-09-23"] = day(P6, [
    a(8, "abs", "미인정", "미인정"),
    a(16, "early", "경조사", "가정사정", time="12:10"),
])
days["2026-10-14"] = day(P6, [
    a(10, "field", "친인척방문", "친인척방문", {"apply": True, "report": False}),
    a(19, "abs", "병결", "독감"),
    a(25, "late", "미인정", "늦잠", time="09:30"),
])
days["2026-11-05"] = day(P6, [
    a(14, "abs", "경조사", "경조사", {"paper": True, "proof": "none"}),
    a(22, "early", "병조퇴", "병원", time="13:20"),
    a(26, "late", "병지각", "병원", time="09:25"),
])
days["2026-12-09"] = day(P6, [
    a(17, "abs", "병결", "감기"),
    a(24, "field", "체험", "체험", {"apply": True, "report": True}),
    a(27, "late", "미인정", "버스 지연", time="09:15"),
])

def grades(pattern):
    out = {}
    for i, nm in enumerate(NAMES):
        out[i+1] = pattern[i % len(pattern)]
    return out

def scores(base):
    return {i+1: base[i % len(base)] for i in range(len(NAMES))}

G = ["very", "good", "mid", "low", "good", "very", "mid"]
B = [95, 88, 72, 100, 64, 91, 78, 83, 55, 97, 86, 69, 92, 74, 81, 98, 60, 88, 93, 76, 84, 90, 58, 71, 96, 82, 68]

def unit(idv, sem, subj, title, date, base=None, miss=None):
    return {"id": idv, "sem": sem, "type": "unit", "subject": subj, "title": title, "date": date,
            "grades": grades(G), "scores": scores(base or B),
            "tiers": {i+1: ("deep" if B[i % 27] >= 88 else "basic" if B[i % 27] >= 76 else "found") for i in range(27)},
            "miss": miss or {}, "retest": {}}

def perf(idv, sem, subj, title, date, content="", method="", miss=None):
    return {"id": idv, "sem": sem, "type": "perf", "subject": subj, "title": title, "date": date,
            "grades": grades(G), "scores": {}, "content": content, "method": method,
            "miss": miss or {}, "retest": {}}

evals = [
    unit("ev1", "1", "수학", "1단원 분수의 나눗셈", "2026-03-27"),
    unit("ev2", "1", "국어", "2단원 자료를 활용한 발표", "2026-04-17", [88, 92, 75, 96, 60, 84, 71, 90, 66, 94, 80, 73, 89, 77, 85, 97, 62, 86, 91, 74, 82, 93, 59, 69, 95, 79, 70]),
    perf("ev3", "1", "국어", "토의로 문제 해결하기", "2026-05-08", "모둠 토의 후 해결안 발표", "관찰·발표"),
    perf("ev4", "1", "과학", "실험 보고서 쓰기", "2026-06-19", "용해와 용액 실험", "보고서"),
    unit("ev5", "2", "수학", "3단원 소수의 나눗셈", "2026-09-16"),
    perf("ev6", "2", "사회", "우리 지역 문제 해결 프로젝트", "2026-09-30", "모둠 프로젝트", "산출물"),
    unit("ev7", "2", "영어", "7단원 What do you want to be?", "2026-10-21"),
    perf("ev8", "2", "음악", "리코더 합주", "2026-11-11", "2중주 발표", "실기"),
    unit("ev9", "2", "과학", "4단원 물체의 운동", "2026-11-25", None, {6: True, 19: True}),
    perf("ev10", "2", "체육", "줄넘기 2단 복식", "2026-12-04", "기록 측정", "실기", {13: True}),
    unit("ev11", "2", "국어", "6단원 근거를 들어 글쓰기", "2026-12-09"),
    perf("ev12", "2", "수학", "수학 탐구 활동", "2026-12-08", "생활 속 비율 탐구", "포트폴리오"),
]

db = {
    "v": 2, "mode": "mine", "className": "6학년 2반",
    "students": students, "days": days, "counsel": [], "checks": [],
    "evals": evals,
    "evalSubjects": ["국어", "수학", "사회", "과학", "영어", "도덕", "실과", "음악", "미술", "체육", "창체"],
    "info": {"school": [], "rooms": [], "roomTable": [], "jeonTable": []},
    "events": [],
    "settings": {"pw": "1234", "lockMin": 0, "backupMs": 3600000, "lastBackup": 0},
    "meta": {"lastSync": "-", "calName": "", "calId": "", "appUrl": "",
             "rosterSheet": "학생기초자료", "infoSheet": "정보"},
}

if __name__ == "__main__":
    print(json.dumps(db, ensure_ascii=False)[:200])
