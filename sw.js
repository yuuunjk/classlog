/* 우리 반 학급일지 service worker */
/* v3.5.0 r21 — 🗓️ 출결 등록: 체험학습 누적 일수를 ‘저장되는 날(기간 시작일)’ 기준으로 세어 팝업에 보이는 누적과 저장되는 누적이 늘 같게 */
var CACHE = "classlog-v3.5.0-r21";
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
