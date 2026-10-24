const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const { spawn } = require('child_process');
const fs = require('fs');
const BASE = 'http://localhost:5055/';
const OUT = 'C:/Users/E-TIME/pw-tmp/shots';
const results = [];
const ok = (name, cond, extra = '') => { results.push([cond ? 'PASS' : 'FAIL', name, extra]); if (!cond) console.log('FAIL', name, extra); };

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const srv = spawn('python', ['C:/Users/E-TIME/Cricket Team & Player Registry/_verify/serve.py'], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 4500));
  const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const errors = [];
  async function newPage(w, h, loggedIn) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h || 800 } });
    await ctx.route(/fonts\.g|flagcdn/, r => r.abort());
    const page = await ctx.newPage();
    page.on('console', m => { if (m.type() === 'error') errors.push(page.url().split('/').pop() + ': ' + m.text()); });
    page.on('pageerror', e => errors.push('PAGEERROR ' + page.url().split('/').pop() + ': ' + e.message));
    if (loggedIn) {
      await page.goto(BASE + 'login.html');
      await page.evaluate((u) => localStorage.setItem('cricketUser', JSON.stringify(u)), loggedIn);
    }
    return page;
  }
  const ADMIN = { fullname: 'System Admin', role: 'Admin', token: 'x' };
  const section = async (name, fn) => { console.log('>> section', name, Date.now() % 100000); try { await fn(); } catch (e) { results.push(['FAIL', 'SCRIPT ERROR in ' + name, e.message.split('\n')[0]]); } };

  // ---------- LAYOUT MATRIX ----------
  const pages = [
    ['landing.html', false], ['login.html', false], ['signup.html', false],
    ['index.html', true], ['players.html', true], ['teams.html', true]
  ];
  const widths = [1440, 1180, 1100, 1024, 820, 768, 480, 375, 320];
  await section('layout', async () => {
    for (const w of widths) {
      for (const [file, auth] of pages) {
        const p = await newPage(w, 800, auth ? ADMIN : null);
        await p.goto(BASE + file);
        await p.waitForSelector('.cr-bar');
        await p.waitForTimeout(150);
        const m = await p.evaluate(() => {
          const bar = document.querySelector('.cr-bar').getBoundingClientRect();
          const kids = [...document.querySelector('.cr-bar').children]
            .filter(e => getComputedStyle(e).display !== 'none')
            .map(e => { const r = e.getBoundingClientRect(); return { c: e.className, l: r.left, r: r.right, h: r.height }; });
          let overlap = false;
          for (let i = 1; i < kids.length; i++) if (kids[i].l < kids[i - 1].r - 0.5) overlap = true;
          const btns = [...document.querySelectorAll('.cr-bar a, .cr-bar button, .cr-bar summary')]
            .filter(e => e.offsetParent !== null).map(e => e.getBoundingClientRect().height);
          return {
            overflowX: document.documentElement.scrollWidth > window.innerWidth + 1,
            barRight: bar.right, barLeft: bar.left, barH: bar.height, vw: window.innerWidth,
            overlap, minTarget: Math.min(...btns), kids: kids.map(k => k.c.split(' ')[0]).join(',')
          };
        });
        const tag = `${file}@${w}`;
        ok(`${tag}: no horizontal overflow`, !m.overflowX);
        ok(`${tag}: capsule inside viewport`, m.barLeft >= 0 && m.barRight <= m.vw + 0.5, `${m.barLeft}-${m.barRight}/${m.vw}`);
        ok(`${tag}: capsule single row (h<=80)`, m.barH <= 80, String(m.barH));
        ok(`${tag}: no overlap`, !m.overlap, m.kids);
        ok(`${tag}: targets >=44px`, m.minTarget >= 43.5, String(m.minTarget));
        if (file === 'landing.html' || file === 'index.html' || file === 'login.html') await p.screenshot({ path: `${OUT}/${file.replace('.html', '')}-${w}.png` });
        await p.context().close();
      }
    }
  });

  // ---------- LANDING BEHAVIOUR ----------
  await section('landing', async () => {
    const p = await newPage(1280);
    await p.goto(BASE + 'landing.html');
    ok('landing: Home active at top', (await p.textContent('.cr-link-on')).trim() === 'Home');
    await p.click('.cr-links >> text=About');
    await p.waitForTimeout(900);
    ok('landing: About click scrolls + becomes active', (await p.textContent('.cr-link-on')).trim() === 'About');
    ok('landing: aria-current on active', (await p.getAttribute('.cr-link-on', 'aria-current')) === 'page');
    const top = await p.$eval('#about', e => e.getBoundingClientRect().top);
    ok('landing: About section lands below capsule', top >= 60 && top < 200, String(top));
    await p.click('.cr-links >> text=How It Works'); await p.waitForTimeout(1200);
    ok('landing: How It Works active', (await p.textContent('.cr-link-on')).trim().includes('How It Works'));
    await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(500);
    ok('landing: scroll-spy returns to Home', (await p.textContent('.cr-link-on')).trim() === 'Home');
    await p.evaluate(() => window.scrollTo(0, 1500)); await p.waitForTimeout(300);
    const stuck = await p.$eval('#app-header', e => e.getBoundingClientRect().top);
    ok('landing: capsule is sticky', stuck === 0, String(stuck));
    await Promise.all([p.waitForURL('**/login.html'), p.click('#nav-login-btn')]);
    ok('landing: Login button -> login.html', true);
    await p.goBack();
    await Promise.all([p.waitForURL('**/signup.html'), p.click('#nav-register-btn')]);
    ok('landing: Register Now -> signup.html', true);
    await p.click('.cr-brand'); await p.waitForURL('**/landing.html');
    ok('login/signup brand -> landing', true);
    // focus ring
    await p.goto(BASE + 'landing.html');
    await p.focus('.cr-links a:nth-child(2)');
    const ow = await p.$eval('.cr-links a:nth-child(2)', e => getComputedStyle(e).outlineStyle);
    ok('landing: keyboard focus ring visible', ow !== 'none');
    await p.context().close();
  });

  await section('landing logged in', async () => {
    const p = await newPage(1280, 800, ADMIN);
    await p.goto(BASE + 'landing.html');
    ok('landing(in): Login -> Dashboard', (await p.textContent('#nav-login-btn')).includes('Dashboard'));
    ok('landing(in): Register -> Hi, name', (await p.textContent('#nav-register-btn')).includes('Hi, System Admin'));
    ok('landing(in): hero swap still works', (await p.textContent('#hero-reg-btn')).includes('Open Dashboard'));
    await Promise.all([p.waitForURL('**/index.html'), p.click('#nav-register-btn')]);
    ok('landing(in): button opens dashboard', true);
    await p.context().close();
  });

  // ---------- AUTH PAGES ----------
  await section('auth', async () => {
    const p = await newPage(1280);
    await p.goto(BASE + 'login.html');
    ok('login: Login button aria-current', (await p.getAttribute('#nav-login-btn', 'aria-current')) === 'page');
    ok('login: no link marked active', (await p.$$('.cr-link-on')).length === 0);
    await p.click('.cr-links >> text=About');
    await p.waitForURL('**/landing.html#about');
    await p.waitForTimeout(700);
    ok('login: About link -> landing#about', p.url().endsWith('landing.html#about'));
    await p.goto(BASE + 'signup.html');
    ok('signup: Register aria-current', (await p.getAttribute('#nav-register-btn', 'aria-current')) === 'page');
    await p.click('.cr-links >> text=Home');
    await p.waitForURL('**/landing.html#top');
    ok('signup: Home link -> landing#top', true);
    await p.context().close();
  });

  // ---------- APP PAGES ----------
  await section('app', async () => {
    const p = await newPage(1280, 800, ADMIN);
    for (const [file, label] of [['index.html', 'Dashboard'], ['players.html', 'Players'], ['teams.html', 'Teams']]) {
      await p.goto(BASE + file); await p.waitForSelector('.cr-bar');
      ok(`${file}: active = ${label}`, (await p.textContent('.cr-link-on')).trim() === label);
    }
    ok('app: user chip shows name', (await p.textContent('#user-name-display')).includes('System Admin'));
    await Promise.all([p.waitForURL('**/players.html'), p.click('.cr-links >> text=Players')]);
    ok('app: Players link navigates', true);
    await Promise.all([p.waitForURL('**/login.html'), p.click('#sign-out-btn')]);
    ok('app: Sign Out -> login', true);
    ok('app: session cleared', (await p.evaluate(() => localStorage.getItem('cricketUser'))) === null);
    await p.context().close();
  });

  // ---------- MOBILE MENUS ----------
  await section('menus', async () => {
    for (const [file, auth, w] of [['landing.html', false, 375], ['landing.html', false, 820], ['login.html', false, 375], ['index.html', true, 375], ['players.html', true, 820]]) {
      const p = await newPage(w, 800, auth ? ADMIN : null);
      await p.goto(BASE + file); await p.waitForSelector('.cr-bar');
      const tag = `${file}@${w} menu`;
      ok(`${tag}: inline links hidden`, !(await p.isVisible('.cr-links')));
      await p.click('.cr-menu summary');
      ok(`${tag}: opens`, await p.isVisible('.cr-menu-panel'));
      if (file === 'landing.html' && w === 375) await p.screenshot({ path: `${OUT}/menu-landing-375.png` });
      if (file === 'index.html') await p.screenshot({ path: `${OUT}/menu-app-375.png` });
      const inside = await p.$eval('.cr-menu-panel', e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= window.innerWidth; });
      ok(`${tag}: panel fits viewport`, inside);
      await p.keyboard.press('Escape');
      ok(`${tag}: Escape closes`, !(await p.isVisible('.cr-menu-panel')));
      await p.click('.cr-menu summary');
      await p.mouse.click(5, 400);
      ok(`${tag}: outside click closes`, !(await p.isVisible('.cr-menu-panel')));
      await p.click('.cr-menu summary');
      const first = await p.$('.cr-menu-panel a.cr-link');
      const href = await first.getAttribute('href');
      if (file === 'landing.html') {
        await first.click(); await p.waitForTimeout(300);
        ok(`${tag}: link click closes menu`, !(await p.isVisible('.cr-menu-panel')));
      }
      await p.context().close();
    }
    const p = await newPage(375, 800, ADMIN);
    await p.goto(BASE + 'teams.html'); await p.waitForSelector('.cr-bar');
    await p.click('.cr-menu summary');
    await Promise.all([p.waitForURL('**/login.html'), p.click('#sign-out-mob')]);
    ok('app menu: Sign Out works', true);
    await p.context().close();
    const q = await newPage(375);
    await q.goto(BASE + 'landing.html'); await q.waitForSelector('.cr-bar');
    await q.click('.cr-menu summary');
    await Promise.all([q.waitForURL('**/signup.html'), q.click('.cr-menu-panel >> text=Register Now')]);
    ok('public menu: Register Now works', true);
    await q.context().close();
  });

  await browser.close();
  srv.kill();
  const fails = results.filter(r => r[0] === 'FAIL');
  console.log(`TOTAL ${results.length}  PASS ${results.length - fails.length}  FAIL ${fails.length}`);
  for (const r of fails) console.log(r.join(' | '));
  const real = errors.filter(e => !/fonts\.g|flagcdn|ERR_NAME|ERR_INTERNET|Failed to load resource/.test(e));
  console.log('\nCONSOLE/PAGE ERRORS (excluding network resource noise):', real.length ? '\n' + [...new Set(real)].join('\n') : 'none');
  process.exit(0);
})();
