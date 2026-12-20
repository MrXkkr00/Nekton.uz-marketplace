import json

from django.http import HttpResponse
from django.shortcuts import render
from django.templatetags.static import static


def contact(request):
    return render(request, "pages/contact.html")


def dealers(request):
    return render(request, "pages/dealers.html")


def about(request):
    return render(request, "pages/about.html")


def manifest(request):
    data = {
        "name": "Nekton.uz",
        "short_name": "Nekton",
        "description": "Nekton qush vitaminlari",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#17853b",
        "icons": [
            {"src": static("icons/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("icons/icon-512.png"), "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    return HttpResponse(json.dumps(data), content_type="application/manifest+json")


SERVICE_WORKER = """
const CACHE = "nekton-static-v4";
self.addEventListener("install", (e) => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(
  caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim())
));
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;
  // Static files: cache first. Cart, checkout, orders and admin are never cached.
  if (url.pathname.startsWith("/static/")) {
    e.respondWith(caches.open(CACHE).then((c) => c.match(e.request).then((hit) =>
      hit || fetch(e.request).then((r) => { if (r.ok) c.put(e.request, r.clone()); return r; }))));
    return;
  }
  if (/^\\/(cart|checkout|orders|admin|auth|profile|logout)/.test(url.pathname)) return;
  // Pages: network first, fall back to the last copy when offline.
  e.respondWith(fetch(e.request).then((r) => {
    if (r.ok && e.request.mode === "navigate") { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request)));
});
"""


def service_worker(request):
    resp = HttpResponse(SERVICE_WORKER, content_type="application/javascript")
    resp["Service-Worker-Allowed"] = "/"
    resp["Cache-Control"] = "no-cache"
    return resp
