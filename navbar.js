// navbar.js: renders the capsule navigation into <div id="app-header">.
//   data-variant="public"  landing, login, signup (Login / Register Now)
//   data-variant="app"     dashboard, players, teams (user chip / Sign Out)
//   data-current           public: "landing" | "login" | "signup". App: optional route override.
(function () {
    'use strict';

    const mount = document.getElementById('app-header');
    if (!mount) return;

    const variant = mount.dataset.variant === 'app' ? 'app' : 'public';
    const current = mount.dataset.current || '';

    // Icons are drawn for their labels, in the same 2px rounded stroke as the logo.
    const ICONS = {
        home:      '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
        info:      '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 7.5h.01"/>',
        inside:    '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
        steps:     '<circle cx="5" cy="6" r="1.6"/><circle cx="5" cy="12" r="1.6"/><circle cx="5" cy="18" r="1.6"/><path d="M10 6h10M10 12h10M10 18h10"/>',
        dashboard: '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
        player:    '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        team:      '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
        login:     '<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><path d="M10 17l5-5-5-5"/><path d="M15 12H3"/>',
        logout:    '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/>',
        arrow:     '<path d="M5 12h14M13 6l6 6-6 6"/>',
        menu:      '<path d="M4 7h16M4 12h16M4 17h16"/>'
    };

    function icon(name, size) {
        const s = size || 18;
        return '<svg class="cr-ico" width="' + s + '" height="' + s + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
               'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONS[name] + '</svg>';
    }

    // Logo: lime tile, dark ball, diagonal seam with stitches.
    const LOGO =
        '<span class="cr-mark"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true">' +
        '<circle cx="12" cy="12" r="9.5" fill="#232326"/>' +
        '<path d="M6.9 17.1L17.1 6.9" stroke="#b6ff2e" stroke-width="3" stroke-linecap="round"/>' +
        '<path d="M8.3 12.7l1.4 1.4M10.9 10.1l1.4 1.4M13.5 7.5l1.4 1.4" stroke="#232326" stroke-width="1.1" stroke-linecap="round"/>' +
        '</svg></span>';

    function esc(v) {
        return String(v == null ? '' : v)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }

    function getUser() {
        try { return JSON.parse(localStorage.getItem('cricketUser')); }
        catch (e) { return null; }
    }

    const ROLE_LABEL = { Admin: 'Admin', TeamManager: 'Team Manager', Manager: 'Team Manager', Fan: 'Fan' };
    const user = getUser();

    // ── Link sets ──
    const base = current === 'landing' ? '' : 'landing.html';
    const PUBLIC_LINKS = [
        { href: base + '#top',    icon: 'home',   label: 'Home' },
        { href: base + '#about',  icon: 'info',   label: 'About' },
        { href: base + '#inside', icon: 'inside', label: "What's Inside" },
        { href: base + '#how',    icon: 'steps',  label: 'How It Works' }
    ];
    const APP_LINKS = [
        { href: 'index.html',   icon: 'dashboard', label: 'Dashboard' },
        { href: 'players.html', icon: 'player',    label: 'Players' },
        { href: 'teams.html',   icon: 'team',      label: 'Teams' }
    ];

    function appRoute() {
        if (current) return current;
        const last = window.location.pathname.split('/').pop();
        return !last || last === 'dashboard' ? 'index.html' : last;
    }

    function linkHtml(l, activeHref) {
        const on = activeHref && l.href === activeHref;
        return '<a class="cr-link' + (on ? ' cr-link-on' : '') + '" href="' + l.href + '"' + (on ? ' aria-current="page"' : '') + '>' +
               icon(l.icon) + '<span>' + l.label + '</span></a>';
    }

    function linksHtml(list) {
        // On the landing page Home starts active and the scroll-spy moves it. Elsewhere none is active.
        const active = variant === 'app' ? appRoute() : (current === 'landing' ? base + '#top' : '');
        return list.map(l => linkHtml(l, active)).join('');
    }

    // ── Right-hand side ──
    function publicActions() {
        if (user) {
            const name = user.fullname || 'Fan';
            return {
                bar:
                    '<a class="cr-btn cr-btn-o" id="nav-login-btn" href="index.html">' + icon('dashboard') + '<span>Dashboard</span></a>' +
                    '<a class="cr-btn cr-btn-p" id="nav-register-btn" href="index.html"><span class="cr-name">Hi, ' + esc(name) + '</span>' + icon('arrow', 16) + '</a>',
                menu:
                    '<a class="cr-link" href="index.html">' + icon('dashboard') + '<span>Dashboard</span></a>' +
                    '<a class="cr-btn cr-btn-p" href="index.html"><span class="cr-name">Hi, ' + esc(name) + '</span>' + icon('arrow', 16) + '</a>'
            };
        }
        const loginCur = current === 'login' ? ' aria-current="page"' : '';
        const regCur = current === 'signup' ? ' aria-current="page"' : '';
        return {
            bar:
                '<a class="cr-btn cr-btn-o" id="nav-login-btn" href="login.html"' + loginCur + '>' + icon('login') + '<span>Login</span></a>' +
                '<a class="cr-btn cr-btn-p" id="nav-register-btn" href="signup.html"' + regCur + '><span>Register Now</span>' + icon('arrow', 16) + '</a>',
            menu:
                '<a class="cr-btn cr-btn-o" href="login.html"' + loginCur + '>' + icon('login') + '<span>Login</span></a>' +
                '<a class="cr-btn cr-btn-p" href="signup.html"' + regCur + '><span>Register Now</span>' + icon('arrow', 16) + '</a>'
        };
    }

    function render() {
        const wordmark = '<span>Cricket <b>Registry</b></span>';
        const brand = '<a class="cr-brand" href="' + (current === 'landing' ? '#top' : 'landing.html') + '" aria-label="Cricket Registry home">' + LOGO + wordmark + '</a>';

        let links, sep, actions, panel;

        if (variant === 'app') {
            if (!user) { mount.innerHTML = ''; return; }
            const name = user.fullname || user.email || 'User';
            const role = ROLE_LABEL[user.role] || user.role || 'Fan';
            links = linksHtml(APP_LINKS);
            sep = '<span class="cr-sep" aria-hidden="true"></span>';
            actions =
                '<div class="cr-user">' +
                    '<span class="cr-avatar" id="user-avatar" aria-hidden="true">' + esc(name.charAt(0).toUpperCase()) + '</span>' +
                    '<span class="cr-user-text"><span class="cr-user-name" id="user-name-display">' + esc(name) + '</span>' +
                    '<span class="cr-user-role" id="user-role-display">' + esc(role) + '</span></span>' +
                '</div>' +
                '<button type="button" class="cr-btn cr-btn-o" id="sign-out-btn">' + icon('logout') + '<span>Sign Out</span></button>';
            panel =
                '<div class="cr-menu-user"><b>' + esc(name) + '</b>' + esc(role) + '</div>' +
                '<a class="cr-link" href="landing.html">' + icon('home') + '<span>Home</span></a>' +
                links +
                '<div class="cr-menu-rule" aria-hidden="true"></div>' +
                '<button type="button" class="cr-link" id="sign-out-mob">' + icon('logout') + '<span>Sign Out</span></button>';
        } else {
            const act = publicActions();
            links = linksHtml(PUBLIC_LINKS);
            sep = '<span class="cr-sep" aria-hidden="true"></span>';
            actions = act.bar;
            panel = links + '<div class="cr-menu-rule" aria-hidden="true"></div>' + act.menu;
        }

        mount.innerHTML =
            '<header class="cr-nav cr-' + variant + '">' +
              '<div class="cr-bar">' +
                brand +
                '<nav class="cr-links" aria-label="Main">' + links + '</nav>' +
                sep +
                '<div class="cr-actions">' + actions + '</div>' +
                '<details class="cr-menu" id="cr-menu">' +
                  '<summary class="cr-menu-btn" aria-label="Open menu">' + icon('menu', 22) + '</summary>' +
                  '<div class="cr-menu-panel">' + panel + '</div>' +
                '</details>' +
              '</div>' +
            '</header>';
    }

    function logout() {
        localStorage.removeItem('cricketUser');
        window.location.href = 'login.html';
    }

    function wire() {
        const menu = document.getElementById('cr-menu');
        if (!menu) return;

        ['sign-out-btn', 'sign-out-mob'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener('click', logout);
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && menu.open) {
                menu.open = false;
                menu.querySelector('summary').focus();
            }
        });
        document.addEventListener('click', (e) => {
            if (menu.open && !menu.contains(e.target)) menu.open = false;
        });
        menu.querySelector('.cr-menu-panel').addEventListener('click', (e) => {
            if (e.target.closest('a')) menu.open = false;
        });
    }

    render();
    wire();
})();
