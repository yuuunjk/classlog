/* 우리 반 학급일지 service worker */
/* v3.6.0 r10 — 🧹 공개 코드의 예시 학생 명단을 비우고 빈 명단으로 시작(빈 명단에서도 오류 0) */
/* v3.6.0 r11 — 🏠 2026-12-18 — 보던 탭·화면 기억(localStorage)을 sessionStorage 로 옮겨, 앱을 끝까지 닫았다 새로 열면 기본 홈 화면부터 연다 (같은 창 새로고침은 그대로). 화면 버전 그대로, 캐시만 올림 */
/* v3.6.0 r12 — 📅 주간학습안내 .hwpx 한 파일에 표가 여러 개(1쪽=이번 주, 2쪽=다음 주)면 표마다 주를 읽어 각 날짜에 채움 · 미리보기에 주 구분 헤더 · 캐시만 올림 */
/* v3.6.0 r13 — 🔢 자리배치 모둠원 번호가 출석번호로 보이던 문제 수정(모둠별 자동 매김 · 기본 틀에 번호 기억 · 안내 줄) · 캐시만 올림 */
/* v3.6.0 r14 — 🔒 앱 전체 잠금 화면을 시안(파스텔 교무수첩 2단 스튜디오 — 칠판·출석부·연필·꽃화분 인라인 SVG · 우측 우드 프레임 비번/패턴 세그먼트 · 스텔스 키패드 · 3×3 패턴)으로 교체 · 6색 파스텔 테마 + 나이트 모드 연동 · 잠금 화면 학년·반을 설정(DB.className)에서 자동 표시 · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r15 — ✏️ 잠금 화면 책상 위 연필 방향 수정(뾰족한 심이 좌상단 · 분홍 지우개가 우하단을 향하도록 가로 반전, 위치 미세 조정) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r16 — ✏️ 잠금 화면 연필을 둥글고 귀엽게(나무 원뿔을 짧고 통통하게 · 검은 심 끝을 반원으로 둥글게) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r17 — 🗓️ 업무 캘린더 ‘쉬는 날’ 판별 규칙 정교화(방학 안내·방학 전 안전교육·방학 중 돌봄 같은 수업일 일정은 빼지 않음) · 📋 학교장허가 교외체험학습 하이톡 승인 문구 자동 생성·복사(등록 직후 팝업 · 출결 상세 · 출결 목록 · 학생 통합 보기) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r18 — 🧮 학교장허가 교외체험학습 누적 일수 합산 수정(fieldDays 속성이 없어도 sub 문구의 ‘(2일간)’·반일 0.5일을 읽어 합산 · 번호 Number 비교 · 백업 병합에서 체험학습 기간·일수 보존) · 🗓️ 학사일정은 설정에 입력한 재량휴업일만 기준(업무 캘린더 일정 제목으로 휴업일 추측 제거) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r19 — 📋 경조사 출석인정결석 안내 문구 자동 생성·복사(가족상·결혼 양식 · 사유 칩 · 등록 직후 팝업 · 출결 상세/목록/학생 통합 보기 다시 열기) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r20 — 📋 교무수첩 › 안내 문구 보관함(기본 학교안전공제회 보상 청구 안내 · 추가/수정/삭제 · 학생 이름 받침 치환 · 복사 · 드라이브 병합) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r21 — 🧹 안내 문구 미리보기 아래 복사 버튼 왼쪽의 중복 설명 문구(.nt-vhint) 제거 · 복사 버튼 우측 정렬 · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r22 — 📅 오늘 탭 하루씩 날짜 넘기기(헤더 ‹ 날짜 › 오늘 · 날짜별 출결·시간표·캘린더·알림장·할 일·메모 연동 · 새로 열면 오늘부터) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r23 — 🔄 학급일지 ↔ 미니 학급일지 실시간 양방향 동기화 (저장 1초 디바운스 자동 업로드 · 12초 폴링 · 화면 복귀·포커스·온라인 시 즉시 · 입력·모달 편집 중이면 미뤄서 반영 · 테마·밤 모드·반 이름·수정분 양방향 · 잠금 비번·패턴은 기기에만) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r24 — ✏️ 지각·조퇴 출결 서류 표기 ‘확인서’ (진단서→확인서 · 확인서 제출 ✓/확인서 미제출 기록용 칩 · 서류 미제출에는 세지 않음 · 통합 보기·보관본·달력 🗂️ 반영) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r25 — ⚙️ 경조사 사유 칩 편집(추가·삭제 · 기본값 EVENT_REASON_PRESETS · 키 abs_event) · 기존 경조사 기록 수정 시 사유 칩/직접 입력 반영 · 자주 쓰는 사유 변경을 드라이브 동기화에 실어 미니 학급일지와 공유 · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r26 — 🧮 체험학습 동기화/파싱 수정(출결 등록·수정이 드라이브로 자동 업로드 · 미니 r6 과 같은 파싱·수업일수 계산·중복 span 1회·excludedDates 차감·병합 보존) · 💬 상담 4칸 자주 쓰는 상용구 칩 · 🧒 출결·상담 학생 초성/번호 빠른 찾기 · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r27 — ⚙️ 상담 페이지 헤더 한 곳의 '⚙️ 빠른체크' 단추 → 팝업에서 4칸 빠른체크 문구 한꺼번에 추가·삭제·기본값 복원(DB.settings.counselChips · 미니 학급일지 r2 와 드라이브 양방향 동기화) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r28 — 🗓️ 공휴일엔 주간일지에 자동으로 입력하지 않음(휴일 칸 표시 · 시간표·알림장 자동 채우기·회의 할 일 연동 차단 · 2026~2027학년도 공휴일/대체공휴일 보강) · 📢 주간학습안내 준비물은 다음 수업일이 아니라 직전 수업일 알림장에(공휴일·주말 건너뜀) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r30 — 🏥 법정감염병 출석인정결석 안내 문구(결석 › 법정전염병 · 사유 프리셋 독감·코로나19·수두·전염성 눈병 · 등록 직후 팝업·출결 상세/목록/통합 보기 복사 · 교무수첩 › 안내 문구 보관함 고정 항목) · 결석 세부 구분 5종 정비(질병·경조사·법정전염병·미인정 + 체험학습, 옛 병결·인정 호환) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
/* v3.6.0 r29 — ✏️ 출결 수정에서 하루 기록을 여러 날(기간)로 변경 가능(수정 때도 🔁 여러 날 연속 켜기 · 시작일~종료일 수정 · 확대·축소·옮기기 · 기간 기록 start~end·days · 기간 첫 수업일 한 건 저장 후 수업일마다 펼침 · 기간 안 옛 단일 기록 정리 · 미니와 병합 시 기간 정보 보존) · 화면 버전 v3.6.0 유지, 캐시만 올림 */
var CACHE = "classlog-v3.6.0-r30";
var ASSETS = ["./", "./index.html", "./manifest.webmanifest",
  "./assets/PretendardVariable.woff2", "./assets/NanumPenScript.ttf",
  "./vendor/html2canvas.min.js", "./vendor/jspdf.umd.min.js",
  "./icon-180.png", "./icon-192.png", "./icon-512.png", "./icon-512-maskable.png"];

self.addEventListener("install", function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){ return c.addAll(ASSETS); }).then(function(){ return self.skipWaiting(); }));
});

self.addEventListener("activate", function(e){
  e.waitUntil(caches.keys().then(function(keys){
    return Promise.all(keys.filter(function(k){ return k !== CACHE; }).map(function(k){ return caches.delete(k); }));
  }).then(function(){ return self.clients.claim(); }));
});

self.addEventListener("fetch", function(e){
  var req = e.request;
  if(req.method !== "GET") return;
  var url;
  try{ url = new URL(req.url); }catch(err){ return; }
  if(url.origin !== self.location.origin) return;   /* Apps Script 등 외부 요청은 그대로 */
  if(req.mode === "navigate"){
    e.respondWith(
      fetch(req).then(function(res){
        var copy = res.clone();
        caches.open(CACHE).then(function(c){ c.put("./index.html", copy); });
        return res;
      }).catch(function(){ return caches.match("./index.html"); })
    );
    return;
  }
  e.respondWith(
    caches.match(req).then(function(hit){
      if(hit) return hit;
      return fetch(req).then(function(res){
        var copy = res.clone();
        caches.open(CACHE).then(function(c){ c.put(req, copy); });
        return res;
      });
    })
  );
});
