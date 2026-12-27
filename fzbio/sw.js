/* 发育生物学期末复习 PWA —— 离线缓存 */
var CACHE = 'fzbio-v4';
var ASSETS = ['index.html', 'manifest.webmanifest',
  'icon-180.png', 'icon-192.png', 'icon-512.png'];

/* 从本地缓存取页面：优先 index.html，其次原请求 */
function fromCache(req) {
  return caches.open(CACHE).then(function (c) {
    return c.match('index.html', { ignoreSearch: true }).then(function (hit) {
      return hit || c.match(req, { ignoreSearch: true });
    });
  }).then(function (hit) {
    return hit || new Response(
      '<!doctype html><meta charset="utf-8"><title>离线</title>' +
      '<body style="font-family:system-ui;padding:2em">本地缓存为空，请联网后重新打开一次。</body>',
      { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
  });
}

/* 安装：逐个预缓存，单个失败不影响整体（预览链接过期时也允许装好） */
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) {
    return Promise.all(ASSETS.map(function (u) {
      return c.add(new Request(u, { cache: 'reload' })).catch(function () {
        return c.add(u).catch(function () {});
      });
    }));
  }).then(function () {
    return self.skipWaiting();
  }));
});

/* 激活：清掉旧版本缓存，立即接管页面 */
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k.indexOf('fzbio-') === 0 && k !== CACHE; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () {
    return self.clients.claim();
  }));
});

function putSafe(req, resp) {
  try {
    var cp = resp.clone();
    caches.open(CACHE).then(function (c) {
      c.put(req, cp).catch(function () {});
    });
  } catch (err) {}
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;

  /* 导航请求：联网时优先取新版本；断网、或预览链接过期返回 401 时回落缓存 */
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(function (resp) {
      if (resp && resp.ok) {
        putSafe('index.html', resp.clone());
        putSafe(req, resp);
        return resp;
      }
      return fromCache(req);
    }).catch(function () {
      return fromCache(req);
    }));
    return;
  }

  /* 静态资源：缓存优先，成功后回写 */
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) {
    if (hit) return hit;
    return fetch(req).then(function (resp) {
      if (resp && resp.ok) putSafe(req, resp);
      return resp;
    });
  }));
});
