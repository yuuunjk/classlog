#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r12 검사용 DB — 실제 기록(db.json)에 ① 한 학생 상담 여러 건 ② 미실시 학생이 있는 평가
③ 모둠 안 번호(desk.n)를 매긴 자리배치를 더해 만듭니다(검사용 사본)."""
import json, pathlib, copy

SRC = pathlib.Path("/workspace/work/classlog-print-mock/db.json")
OUT = pathlib.Path(__file__).resolve().parent / "out" / "testdb.json"

db = json.loads(SRC.read_text(encoding="utf-8"))

# ── ① 학생 12(오세훈) 상담 기록 4건 더하기 ──────────────────────────────
extra = [
    {"id": "cn900", "dateISO": "2026-04-08", "no": 12, "method": "면담", "topic": "학습",
     "target": "student", "followup": False,
     "parts": {"fact": "수학 단원평가 뒤 풀이를 포기하고 빈칸으로 내는 일이 있었다고 함.",
               "voice": "“틀려도 괜찮은데, 다 틀리면 창피해서 못 쓰겠어요.”",
               "guide": "틀린 문제부터 다시 풀어 보게 하고, 한 문제만 맞혀도 칭찬하기로 함.",
               "plan": "다음 단원평가 전날 10분 보충 지도 예정."}},
    {"id": "cn901", "dateISO": "2026-06-11", "no": 12, "method": "전화", "topic": "가정·돌봄",
     "target": "parent", "followup": False,
     "parts": {"fact": "어머님께서 최근 늦게까지 학원에 남는 아이의 피로를 걱정하심.",
               "voice": "“숙제를 다 못 해 와도 괜찮다고 했는데 아이가 자꾸 미안하다고 해요.”",
               "guide": "숙제는 꼭 다 하지 않아도 된다는 것을 함께 정하고, 잠자리 시간을 10시로 맞추기로 함.",
               "plan": "2주 뒤 아이의 컨디션을 다시 확인하기로 함."}},
    {"id": "cn902", "dateISO": "2026-09-16", "no": 12, "method": "면담", "topic": "교우관계",
     "target": "student", "followup": True,
     "parts": {"fact": "체육 시간에 짝을 정할 때 먼저 다가가지 못해 혼자 남았다고 함.",
               "voice": "“먼저 말을 거는 게 어려워요.”",
               "guide": "같이 놀고 싶은 친구에게 말을 거는 연습을 역할극으로 해 봄.",
               "plan": "이번 주 모둠 활동에서 먼저 인사했는지 확인하기."}},
    {"id": "cn903", "dateISO": "2026-11-05", "no": 12, "method": "메시지", "topic": "생활습관",
     "target": "parent", "followup": False,
     "parts": {"fact": "준비물을 자주 잊어 가정에 알려 드렸고, 어머님께서 가정에서 함께 점검해 주시기로 하심.",
               "voice": "“알림장을 아이가 봤는지 같이 확인해 볼게요.”",
               "guide": "알림장에 준비물을 아이 손으로 표시하는 방법을 안내함.",
               "plan": "다음 주까지 준비물 누락 여부를 살펴보기."}},
]
have = {r["id"] for r in db["counsel"]}
db["counsel"] = [r for r in db["counsel"] if r["id"] not in {"cn900", "cn901", "cn902", "cn903"}] + extra

# ── ② 미실시 학생이 있는 평가 만들기 ───────────────────────────────────
# e109(2학기 수학 단원) 3명, e113(2학기 실과 수행) 2명, e116(2학기 국어 수행) 1명
drop = {"e109": [3, 7, 18], "e113": [5, 22], "e116": [12]}
for e in db["evals"]:
    if e["id"] in drop:
        for no in drop[e["id"]]:
            e.get("grades", {}).pop(str(no), None)
            e.get("scores", {}).pop(str(no), None)

# ── ③ 모둠 안 번호(desk.n)를 매긴 자리배치 ──────────────────────────────
students = [s["no"] for s in db["students"]]
desks = []
gn = 6
per = [len([i for i, _ in enumerate(students) if i % gn == g]) for g in range(gn)]
for i, no in enumerate(students):
    g = i % gn + 1
    k = sum(1 for j in range(i) if j % gn == g)
    col = (g - 1) % 3
    row = (g - 1) // 3
    dx = (k % 2) * 96
    dy = (k // 2) * 62
    desks.append({"no": no, "g": g, "n": k + 1,
                  "x": 24 + col * 260 + dx, "y": 14 + row * 190 + dy})
db["seating"] = {
    "cur": {"mode": "free", "desks": desks},
    "history": [], "fixed": [], "avoid": [], "past": {}, "pastG": {},
    "last": {}, "saves": [], "template": None,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")
print("saved", OUT, "counsel", len(db["counsel"]), "desks", len(desks))
