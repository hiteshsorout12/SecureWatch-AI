// ==========================================
// SecureWatch AI
// auth-guard.js
//
// Include this as the FIRST script in <head>, before any CSS/other
// scripts, on every page except login.html. It runs synchronously
// (no defer/async, no waiting for DOMContentLoaded) so it redirects
// before the browser has a chance to paint the page at all - closing
// the gap where the dashboard shell used to load fully, then just
// silently show empty/broken data if you weren't logged in.
//
// This is a UX improvement, not the real security boundary - the
// actual enforcement already happens server-side (every protected
// route requires a valid token, checked in services/auth_service.py).
// This only checks that a token is PRESENT, not that it's still valid;
// an expired/invalid token still gets caught by the existing
// handleAuthFailure() 401 handling in each page's own script once it
// tries to actually fetch data.
// ==========================================

(function () {

    var token = localStorage.getItem("securewatch_token");

    if (!token) {

        window.location.replace("/login");

    }

})();