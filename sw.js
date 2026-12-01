/* 心绪随记 Service Worker
 *
 * BUILD 由 build.py 自动写入（index.html 的内容哈希），内容一变缓存名就变，
 * 旧缓存在 activate 时清掉。不缓存 api.github.com——日记数据走页面自己的本机缓存。
 */
const BUILD = "734d48109f76";
const CACHE = "mind-journal-" + BUILD;

const SHELL = [
  "./", "./index.html", "./manifest.json",
  "./icon-180.png", "./icon-192.png", "./icon-512.png"
];
const FONT_HOSTS = ["https://fonts.googleapis.com", "https://fonts.gstatic.com"];

self.addEventListener("install", function(e){
  e.waitUntil(
    caches.open(CACHE)
      .then(function(c){ return c.addAll(SHELL); })
      .then(function(){ return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function(e){
  e.waitUntil(
    caches.keys()
      .then(function(keys){
        /* 只清旧版本的页面缓存；mj-images（日记图片）跨版本保留 */
        return Promise.all(keys.filter(function(k){ return k.indexOf("mind-journal-") === 0 && k !== CACHE; })
                               .map(function(k){ return caches.delete(k); }));
      })
      .then(function(){ return self.clients.claim(); })
  );
});

/* 页面本体网络优先：联网时永远是最新版，断网退回缓存 */
function networkFirst(req){
  var timeout = new Promise(function(res){ setTimeout(function(){ res(null); }, 3500); });
  /* no-cache：每次都带 ETag 问服务器。GitHub Pages 给页面 max-age=600，
     不加这个的话发布后 10 分钟内拿到的可能还是浏览器缓存里的旧页面 */
  var net = fetch(req, {cache:"no-cache"}).then(function(r){
    var copy = r.clone();
    caches.open(CACHE).then(function(c){ c.put(req, copy); });
    return r;
  })["catch"](function(){ return null; });
  return Promise.race([net, timeout]).then(function(r){
    if(r) return r;
    return caches.match(req).then(function(hit){ return hit || caches.match("./index.html"); });
  });
}

function cacheFirst(req, isFont){
  return caches.match(req).then(function(hit){
    if(hit) return hit;
    return fetch(req).then(function(res){
      if(isFont && (res.ok || res.type === "opaque")){
        var copy = res.clone();
        caches.open(CACHE).then(function(c){ c.put(req, copy); });
      }
      return res;
    })["catch"](function(){ return Response.error(); });
  });
}

self.addEventListener("fetch", function(e){
  var req = e.request;
  if(req.method !== "GET") return;
  var url = new URL(req.url);
  var isFont = FONT_HOSTS.indexOf(url.origin) >= 0;
  if(url.origin !== self.location.origin && !isFont) return;
  if(req.mode === "navigate" || url.pathname.slice(-5) === ".html"){
    e.respondWith(networkFirst(req));
  } else {
    e.respondWith(cacheFirst(req, isFont));
  }
});
