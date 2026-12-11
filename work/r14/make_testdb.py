#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r14 검사용 DB — 평가에 ‘평가 영역(area)’을 넣어 상세 정보 줄·보관본을 확인합니다.
   · 쓰는 파일은 검사용 사본(out/testdb.json)뿐 — 실제 기록은 건드리지 않습니다."""
import json, pathlib, shutil

SRC = pathlib.Path("/workspace/work/classlog-print-mock/db.json")
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "testdb.json"

db = json.loads(SRC.read_text(encoding="utf-8"))

AREAS = {
    "e102": "자료와 가능성",          # 수행 · 방법·내용 있음(1학기)
    "e104": "자료와 가능성",          # 수행 · 방법·내용 있음
    "e107": "듣기 · 말하기",          # 수행 · 방법·내용 있음
    "e105": "생활 속 문제 해결",      # 수행 · 방법·내용 있음
    "e100": "작품 감상",             # 단원 · 영역만
    "e106": "그래프 해석",            # 단원
}
for r in db["evals"]:
    if r["id"] in AREAS:
        r["area"] = AREAS[r["id"]]

# 영역은 있는데 방법만 있고 내용이 없는 수행평가 하나 (sp2 계산 확인)
base = dict(db["evals"][1])
base.update({"id": "e120", "type": "perf", "sem": "2", "subject": "수학",
             "title": "영역만 있는 수행평가", "area": "규칙과 관계",
             "method": "관찰", "content": "", "date": "2026-12-11",
             "grades": {}, "scores": {}})
db["evals"].append(base)

# 영역·방법·내용이 모두 없는 수행평가 (sp2 = 평가 내용이 두 열)
base2 = dict(base)
base2.update({"id": "e121", "title": "영역 없는 수행평가", "area": "",
              "method": "", "content": "근거를 들어 설명하기", "date": "2026-12-10"})
db["evals"].append(base2)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")
print("saved", OUT, "evals", len(db["evals"]),
      [r["id"] + ":" + str(r.get("area")) for r in db["evals"] if r.get("area")])
