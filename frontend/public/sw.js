
const CACHE_NAME = "smart-farming-static-v2";

const STATIC_ASSETS = [
  "/",
  "/dashboard",
  "/dashboard/history",
  "/icons/icon-192x192.png",
  "/icons/icon-512x512.png",
];

const OFFLINE_DASHBOARD_ROUTES = [
  "/dashboard",
  "/dashboard/history",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(STATIC_ASSETS);
    })
  );

  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames
          .filter(
            (name) =>
              name.startsWith("smart-farming-static-") &&
              name !== CACHE_NAME
          )
          .map((name) => caches.delete(name))
      );
    })
  );

  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const url = new URL(request.url);

  if (
    request.method !== "GET" ||
    url.origin !== self.location.origin ||
    url.pathname.startsWith("/api/")
  ) {
    return;
  }

  if (request.mode === "navigate") {
    event.respondWith(
      (async () => {
        try {
          const response = await fetch(request);

          if (
            response.ok &&
            OFFLINE_DASHBOARD_ROUTES.includes(url.pathname)
          ) {
            const cache = await caches.open(CACHE_NAME);
            await cache.put(request, response.clone());
          }

          return response;
        } catch (error) {
          if (OFFLINE_DASHBOARD_ROUTES.includes(url.pathname)) {
            const cachedPage = await caches.match(request, {
              ignoreSearch: true,
            });

            if (cachedPage) {
              return cachedPage;
            }
          }

          const offlinePage = await caches.match("/");

          if (offlinePage) {
            return offlinePage;
          }

          return new Response("You are offline.", {
            status: 503,
            headers: {
              "Content-Type": "text/plain",
            },
          });
        }
      })()
    );

    return;
  }

  if (
    url.pathname.startsWith("/icons/") ||
    url.pathname.startsWith("/_next/static/")
  ) {
    event.respondWith(
      caches.match(request).then((cachedResponse) => {
        return (
          cachedResponse ||
          fetch(request).then((response) => {
            if (response.ok) {
              const responseToCache = response.clone();

              caches.open(CACHE_NAME).then((cache) => {
                cache.put(request, responseToCache);
              });
            }

            return response;
          })
        );
      })
    );
  }
});
