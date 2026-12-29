var C='videora-8942';
self.addEventListener('install',function(e){self.skipWaiting();});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x!==C&&x.indexOf('videora-alib')!==0&&x.indexOf('nish-')!==0}).map(function(x){return caches.delete(x)}))}));self.clients.claim();});
self.addEventListener('fetch',function(e){var u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.indexOf('/nish/')>=0)return;e.respondWith(fetch(e.request).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(e.request,cp)});}return res;}).catch(function(){return caches.match(e.request);}));});
