/* 우리 반 학급일지 service worker */
/* v3.6.0 r7 — 🗣️ 회의록 날짜·제목 위주 간결 목록(눌러서 펼침) · 🖍️ 형광펜 0.34 · 📐 확대 500% · ↩ 이전/↪ 복원 · 🧽 획 단위 지우개 · 🖊️ S펜 버튼 지우개 */
var CACHE = "classlog-v3.6.0-r7";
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
