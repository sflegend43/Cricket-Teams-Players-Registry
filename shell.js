// shell.js: session guard and small helpers for the logged-in pages.
// The header itself is rendered by navbar.js.
(function () {
    'use strict';

    function getUser() {
        try { return JSON.parse(localStorage.getItem('cricketUser')); }
        catch { return null; }
    }

    function clearAuth() {
        localStorage.removeItem('cricketUser');
        localStorage.removeItem('cricketToken');
    }

    function logout() {
        clearAuth();
        window.location.href = 'login.html';
    }

    function handleUnauthorized() {
        clearAuth();
        if (!window.location.pathname.endsWith('login.html')) {
            window.location.href = 'login.html';
        }
    }

    function esc(value) {
        return String(value ?? '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function toast(message, type) {
        let box = document.getElementById('flash-container');
        if (!box) {
            box = document.createElement('div');
            box.id = 'flash-container';
            box.setAttribute('role', 'status');
            box.setAttribute('aria-live', 'polite');
            document.body.appendChild(box);
        }
        const el = document.createElement('div');
        el.className = 'flash' + (type === 'error' ? ' flash-error' : '');
        el.textContent = message;
        box.appendChild(el);
        setTimeout(() => el.remove(), 3500);
    }

    // Live change polling: refreshes the page data when the server reports a change.
    function startChangePolling() {
        const u = getUser();
        const token = localStorage.getItem('cricketToken') || (u && u.token) || '';
        if (!token) return;
        let lastSeq = null;
        let busy = false;

        function canRefresh() {
            if (document.hidden) return false;
            if (document.querySelector('.modal-overlay.active')) return false;
            const a = document.activeElement;
            if (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) return false;
            return typeof window.CricketRefresh === 'function';
        }

        async function poll() {
            if (busy) return;
            busy = true;
            try {
                const since = lastSeq == null ? 0 : lastSeq;
                const res = await fetch('/api/changes?since=' + since, {
                    headers: { 'Authorization': 'Bearer ' + token }
                });
                if (!res.ok) return;
                const head = parseInt(res.headers.get('X-Change-Seq') || '0', 10) || 0;
                const events = await res.json().catch(() => []);
                if (lastSeq == null) {
                    lastSeq = head;
                    return;
                }
                const maxSeq = Array.isArray(events) ? events.reduce((m, e) => Math.max(m, e.seq || 0), lastSeq) : lastSeq;
                lastSeq = Math.max(head, maxSeq);
                if (Array.isArray(events) && events.length && canRefresh()) {
                    window.CricketRefresh();
                }
            } catch (e) {
                // Polling is best-effort; ignore network errors.
            } finally {
                busy = false;
            }
        }

        poll();
        setInterval(poll, 8000);
    }

    window.CricketShell = { getUser, logout, handleUnauthorized, esc, toast };

    startChangePolling();

    if (!getUser()) window.location.href = 'landing.html';
})();
