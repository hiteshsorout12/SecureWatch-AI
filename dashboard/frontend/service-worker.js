// This service worker used to cache /style.css and /app.js with a
// stale-while-revalidate strategy. That caused a real, hard-to-debug
// bug: a stuck/outdated version of this file (which browsers can keep
// running for a long time once installed) started intercepting
// style.css requests and repeatedly failing to revalidate them in the
// background, which surfaced in the browser as
// net::ERR_TOO_MANY_RETRIES and a dashboard that loaded with no
// styling at all.
//
// For a live security/monitoring dashboard, asset freshness matters
// far more than the minor offline-caching benefit this was providing,
// so interception is removed entirely - this file now only exists to
// clean up any previously-installed caches and hand control straight
// back to the network.

self.addEventListener("install", () => {
    self.skipWaiting();
});

self.addEventListener("activate", event => {

    event.waitUntil(
        // Remove every cache this service worker (in any earlier
        // version) may have created, then take control of already-open
        // tabs immediately so a stale version doesn't keep running in
        // the background.
        caches.keys().then(names =>
            Promise.all(names.map(name => caches.delete(name)))
        ).then(() => self.clients.claim())
    );

});

// No fetch handler - every request goes straight to the network,
// exactly as if this service worker weren't installed at all.