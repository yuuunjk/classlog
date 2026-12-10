#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r13 검사용 DB — 실제 기록(db.json)에 ‘본문에 다른 학생 이름이 나오는’ 상담을 더합니다.
   · 12번 오세훈 기록 4건: 다른 학생 실명(김민준·장서준·안유진·남지안) + 다른 반(박서연)
     + 본인 이름(오세훈)이 본문에 나오는 기록
   · 쓰는 파일은 검사용 사본(out/testdb.json)뿐 — 실제 기록은 건드리지 않습니다."""
import json, pathlib

SRC = pathlib.Path("/workspace/work/classlog-print-mock/db.json")
OUT = pathlib.Path(__file__).resolve().parent / "out" / "testdb.json"

db = json.loads(SRC.read_text(encoding="utf-8"))

extra = [
    {"id": "cn910", "dateISO": "2026-04-14", "no": 12, "method": "면담", "topic": "교우관계",
     "target": "student", "followup": False,
     "parts": {"fact": "쉬는 시간에 김민준과 장서준이 다퉜고, 오세훈이 말리다가 팔을 맞았다고 함.",
               "voice": "“김민준이 먼저 제 물건을 가져갔어요. 저는 그냥 말렸어요.”",
               "guide": "김민준·장서준과 오세훈을 따로 불러 이야기를 들었고, 3반 박서연과도 있었던 일이라 3반 담임과 통화함.",
               "plan": "안유진에게도 상황을 물어보고, 내일 아침 모둠에서 남지안과 함께 역할극."}},
    {"id": "cn911", "dateISO": "2026-06-02", "no": 12, "method": "전화", "topic": "가정·돌봄",
     "target": "parent", "followup": False,
     "parts": {"fact": "어머님께서 오세훈이 요즘 늦게 잠든다고 걱정하심. 놀이터에서 장서준과 늦게까지 노는 날이 많다고 함.",
               "voice": "“김민준 엄마와도 이야기했는데 다들 비슷하다고 하더라고요.”",
               "guide": "저녁 9시 이후에는 밖에 나가지 않기로 함께 정함.",
               "plan": "2주 뒤 오세훈이의 잠자는 시간을 다시 확인하기."}},
    {"id": "cn912", "dateISO": "2026-09-08", "no": 12, "method": "면담", "topic": "학습",
     "target": "student", "followup": True,
     "parts": {"fact": "모둠 발표 준비에서 김민준과 역할을 나누는 일로 갈등이 있었다고 함.",
               "voice": "“제가 맡은 부분을 김민준이 자꾸 바꾸려고 했어요.”",
               "guide": "역할을 종이에 적어 나누고, 서로 바꾸고 싶으면 먼저 물어보기로 함.",
               "plan": "다음 모둠 활동에서 오세훈이와 김민준이 함께 발표하는지 확인."}},
    {"id": "cn913", "dateISO": "2026-11-10", "no": 12, "method": "메시지", "topic": "생활습관",
     "target": "parent", "followup": False,
     "parts": {"fact": "준비물 누락이 이어져 가정에 알림. 안유진 어머님께도 같은 안내를 드림.",
               "voice": "“알림장을 같이 확인해 보겠습니다.”",
               "guide": "가방 점검표를 만들어 스스로 표시하도록 안내함.",
               "plan": "다음 주까지 누락 여부 확인."}},
]
have = {r["id"] for r in db["counsel"]}
db["counsel"] = [r for r in db["counsel"] if r["id"] not in {r["id"] for r in extra}] + extra

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")
print("saved", OUT, "counsel", len(db["counsel"]),
      [s["name"] for s in db["students"] if s["no"] == 12])
