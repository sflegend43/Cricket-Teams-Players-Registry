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

    window.CricketShell = { getUser, logout, handleUnauthorized, esc, toast };

    if (!getUser()) window.location.href = 'landing.html';
})();
