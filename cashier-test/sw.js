/* GOGO Cashier — offline app shell.
   Rules: the shell is cached under a cache name tied to the app version; a new
   version is picked up on the next open when online (navigation is network-first,
   the cache is only a fallback); a new worker never takes over a page that is
   already open (no skipWaiting, no forced reload), so a sale in progress is never
   interrupted; any cache failure is swallowed so the network path still works. */
var VER="2026.12.07.627";
var C="gogo-"+VER+"-t24158";
var SHELL=["./","index.html","manifest.webmanifest","icon.svg"];
self.addEventListener("install",function(e){
  e.waitUntil(caches.open(C).then(function(c){
    return Promise.all(SHELL.map(function(u){
      return fetch(new Request(u,{cache:"reload"})).then(function(r){if(r&&r.ok)return c.put(u,r)}).catch(function(){});
    }));
  }).catch(function(){}));
});
self.addEventListener("activate",function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){return (k.indexOf("gogo-")===0||k==="jojo-pos-v28")&&k!==C}).map(function(k){return caches.delete(k)}));
  }).catch(function(){}).then(function(){try{return self.clients.claim()}catch(x){}}).catch(function(){}));
});
self.addEventListener("message",function(e){try{if(e.data&&e.data.type==="skip")self.skipWaiting()}catch(x){}});
self.addEventListener("fetch",function(e){
  var q=e.request;
  if(q.method!=="GET")return;
  var u;
  try{u=new URL(q.url)}catch(x){return}
  if(u.origin!==location.origin)return;
  var nav=(q.mode==="navigate")||/\/(index\.html)?$/.test(u.pathname);
  if(nav){
    e.respondWith((function(){
      var net=Promise.race([fetch(q,{cache:"no-store"}),new Promise(function(_,j){setTimeout(j,3500)})]);
      return net.then(function(r){
        if(r&&r.ok){try{caches.open(C).then(function(c){c.put("index.html",r.clone())}).catch(function(){})}catch(x){}}
        return r;
      }).catch(function(){
        return caches.match("index.html",{ignoreSearch:true}).then(function(m){
          if(m)return m;
          return caches.match("./").then(function(m2){
            if(m2)return m2;
            return new Response("<!doctype html><meta charset=utf-8><div style=\"font:700 18px Tahoma;padding:24px;direction:rtl\">البرنامج مش محمّل على الجهاز ده. اتصل بالنت وافتحه مرة واحدة.</div>",{status:503,headers:{"Content-Type":"text/html;charset=utf-8"}});
          });
        }).catch(function(){
          return new Response("offline",{status:503,headers:{"Content-Type":"text/plain;charset=utf-8"}});
        });
      });
    })());
    return;
  }
  e.respondWith((function(){
    return caches.match(q,{ignoreSearch:true}).then(function(m){
      if(m)return m;
      return fetch(q).then(function(r){
        if(r&&r.ok){try{caches.open(C).then(function(c){c.put(q,r.clone())}).catch(function(){})}catch(x){}}
        return r;
      });
    }).catch(function(){return fetch(q)});
  })());
});
