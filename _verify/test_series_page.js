const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');

const ARTIFACT_DIR = 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe';
const BASE_URL = 'http://127.0.0.1:5001';

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const errors = [];

  async function loginAndSetStorage(page, email, password) {
    const res = await page.request.post(`${BASE_URL}/api/login`, {
      data: { email, password }
    });
    if (!res.ok()) {
      throw new Error(`Login failed for ${email}: ${res.status()} ${await res.text()}`);
    }
    const data = await res.json();
    await page.goto(`${BASE_URL}/landing.html`);
    await page.evaluate(({ user, token }) => {
      localStorage.setItem('cricketUser', JSON.stringify(user));
      localStorage.setItem('cricketToken', token);
    }, { user: data.user, token: data.token });
    return data.user;
  }

  try {
    console.log('--- Step 1: Admin Desktop Verification (1440x900) ---');
    const ctxDesktop = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const pageAdmin = await ctxDesktop.newPage();

    pageAdmin.on('pageerror', err => {
      console.error('Browser Page Error:', err.message);
      errors.push(err.message);
    });

    pageAdmin.on('console', msg => {
      if (msg.type() === 'error') {
        console.error('Console Error:', msg.text());
        errors.push(msg.text());
      }
    });

    await loginAndSetStorage(pageAdmin, 'admin@cricket.com', 'admin123');
    await pageAdmin.goto(`${BASE_URL}/series.html`);
    await pageAdmin.waitForSelector('.card, .empty');
    await pageAdmin.waitForTimeout(500);

    // Verify Title & Eyebrow
    const eyebrow = await pageAdmin.textContent('.eyebrow');
    const h1 = await pageAdmin.textContent('h1');
    console.log('Eyebrow:', eyebrow.trim());
    console.log('H1:', h1.trim());

    // Verify Create Button visible for Admin
    const createBtnVisible = await pageAdmin.isVisible('#create-series-btn');
    console.log('Create Series button visible for Admin:', createBtnVisible);

    // Verify Filter Tabs
    const tabTexts = await pageAdmin.$$eval('.tab', tabs => tabs.map(t => t.textContent.trim()));
    console.log('Filter Tabs:', tabTexts);

    // Verify Cards
    const cardCount = await pageAdmin.$$eval('.card', cards => cards.length);
    console.log(`Rendered ${cardCount} series cards.`);

    if (cardCount > 0) {
      // Test Card Title and Trophy
      const firstCardTitle = await pageAdmin.$eval('.card .ttl h3', el => el.textContent.trim());
      console.log('First series title:', firstCardTitle);

      // Test Squad Readiness Bar
      const segsCount = await pageAdmin.$$eval('.card:first-child .segs i', els => els.length);
      console.log('First card team segment count:', segsCount);

      // Test Admin Status Menu popup
      console.log('Testing Admin status dropdown toggle...');
      await pageAdmin.click('.card:first-child .st.edit');
      await pageAdmin.waitForTimeout(200);
      const menuVisible = await pageAdmin.isVisible('.card:first-child .menu');
      console.log('Status dropdown menu visible on click:', menuVisible);

      // Close menu by clicking outside
      await pageAdmin.click('body', { position: { x: 50, y: 50 } });
      await pageAdmin.waitForTimeout(100);

      // Test "View full squads" modal
      console.log('Testing View full squads modal...');
      await pageAdmin.click('.card:first-child [data-a="view"]');
      await pageAdmin.waitForSelector('#squadViewModal.active, #squadViewModal.open');
      await pageAdmin.waitForTimeout(300);
      const squadViewTitle = await pageAdmin.textContent('#squadViewTitle');
      console.log('Squad View Modal Title:', squadViewTitle.trim());
      await pageAdmin.click('[data-close="squadViewModal"]');
      await pageAdmin.waitForTimeout(200);

      // Test "Select squad" modal
      const pickBtn = await pageAdmin.$('.card:first-child [data-a="pick"]');
      if (pickBtn) {
        console.log('Testing Select squad modal...');
        await pickBtn.click();
        await pageAdmin.waitForSelector('#squadSelectModal.active, #squadSelectModal.open');
        await pageAdmin.waitForTimeout(300);
        const teamInfo = await pageAdmin.textContent('#ss-team-info');
        console.log('Squad Selector Modal:', teamInfo.trim());
        await pageAdmin.click('[data-close="squadSelectModal"]');
        await pageAdmin.waitForTimeout(200);
      }
    }

    // Test Search Filter
    console.log('Testing Search filter...');
    await pageAdmin.fill('#q', 'Pakistan');
    await pageAdmin.waitForTimeout(200);
    const filteredCount = await pageAdmin.$$eval('.card', cards => cards.length);
    console.log(`Filtered for "Pakistan": ${filteredCount} series.`);
    await pageAdmin.fill('#q', '');
    await pageAdmin.waitForTimeout(200);

    // Capture Desktop Screenshot
    const desktopShotPath = path.join(ARTIFACT_DIR, 'series_page_desktop.png');
    await pageAdmin.screenshot({ path: desktopShotPath, fullPage: true });
    console.log('Saved desktop screenshot:', desktopShotPath);
    await ctxDesktop.close();

    console.log('\n--- Step 2: Mobile Viewport Verification (375x812) ---');
    const ctxMobile = await browser.newContext({ viewport: { width: 375, height: 812 } });
    const pageMobile = await ctxMobile.newPage();
    await loginAndSetStorage(pageMobile, 'admin@cricket.com', 'admin123');
    await pageMobile.goto(`${BASE_URL}/series.html`);
    await pageMobile.waitForSelector('.card, .empty');
    await pageMobile.waitForTimeout(400);

    const hasOverflow = await pageMobile.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    console.log('Mobile horizontal overflow detected:', hasOverflow);

    const mobileShotPath = path.join(ARTIFACT_DIR, 'series_page_mobile.png');
    await pageMobile.screenshot({ path: mobileShotPath, fullPage: true });
    console.log('Saved mobile screenshot:', mobileShotPath);
    await ctxMobile.close();

    console.log('\n--- Step 3: Manager Role Verification ---');
    const ctxMgr = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const pageMgr = await ctxMgr.newPage();
    await loginAndSetStorage(pageMgr, 'manager@pakistan.com', 'manager123');
    await pageMgr.goto(`${BASE_URL}/series.html`);
    await pageMgr.waitForSelector('.card, .empty');
    await pageMgr.waitForTimeout(400);

    const mgrSub = await pageMgr.textContent('#sub');
    console.log('Manager Subtitle:', mgrSub.trim());
    const mgrCreateBtn = await pageMgr.isVisible('#create-series-btn');
    console.log('Create Series button hidden for Manager:', !mgrCreateBtn);

    const ownTeamHighlights = await pageMgr.$$eval('.tr.mine', els => els.length);
    console.log(`Manager has ${ownTeamHighlights} highlighted team rows (.tr.mine).`);
    await ctxMgr.close();

    console.log('\n--- Step 4: Fan Role Verification ---');
    const ctxFan = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const pageFan = await ctxFan.newPage();
    // Set localStorage as fan
    await pageFan.goto(`${BASE_URL}/landing.html`);
    await pageFan.evaluate(() => {
      localStorage.setItem('cricketUser', JSON.stringify({ fullname: 'Cricket Fan', role: 'fan' }));
    });
    await pageFan.goto(`${BASE_URL}/series.html`);
    await pageFan.waitForSelector('.card, .empty');
    await pageFan.waitForTimeout(400);

    const fanSub = await pageFan.textContent('#sub');
    console.log('Fan Subtitle:', fanSub.trim());
    const fanCreateBtn = await pageFan.isVisible('#create-series-btn');
    console.log('Create Series button hidden for Fan:', !fanCreateBtn);

    const fanStatusClickable = await pageFan.$$eval('.st.edit', els => els.length);
    console.log('Fan has editable status tags:', fanStatusClickable > 0);

    const fanPickBtns = await pageFan.$$eval('[data-a="pick"]', els => els.length);
    console.log('Fan has "Select squad" buttons:', fanPickBtns > 0);
    await ctxFan.close();

    console.log('\n=== TEST VERIFICATION COMPLETED SUCCESSFULLY ===');
    console.log('Collected browser console/page errors:', errors.length);
    if (errors.length > 0) {
      console.log('Errors:', errors);
    }
  } catch (err) {
    console.error('Verification script failed:', err);
    process.exit(1);
  } finally {
    await browser.close();
  }
})();
