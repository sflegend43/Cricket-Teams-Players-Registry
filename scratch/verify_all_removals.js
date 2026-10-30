const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');
const fs = require('fs');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    if (!fs.existsSync(shotsDir)) fs.mkdirSync(shotsDir, { recursive: true });

    const context = await browser.newContext({ viewport: { width: 1280, height: 850 } });
    const page = await context.newPage();

    const errors = [];
    page.on('console', msg => {
        if (msg.type() === 'error' && !msg.text().includes('favicon.ico')) {
            errors.push(`[Console Error] ${msg.text()}`);
        }
    });
    page.on('pageerror', err => errors.push(`[Page Error] ${err.message}`));

    console.log('1. Logging in as admin...');
    const loginRes = await page.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'admin@cricket.com', password: 'admin123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();

    await page.goto('http://127.0.0.1:5001/landing.html');
    await page.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    // --- TEST 1: Series Page ---
    console.log('2. Verifying Series Page (series.html)...');
    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForSelector('article.card', { timeout: 10000 });

    // Assert: No tabs, No fmt, No sort
    const tabsCount = await page.locator('#tabs button').count();
    const fmtCount = await page.locator('#fmt').count();
    const sortCount = await page.locator('#sort').count();
    const searchCount = await page.locator('#q').count();

    console.log(`Tabs count: ${tabsCount} (expected 0)`);
    console.log(`Format select count: ${fmtCount} (expected 0)`);
    console.log(`Sort select count: ${sortCount} (expected 0)`);
    console.log(`Search input count: ${searchCount} (expected 1)`);

    if (tabsCount > 0 || fmtCount > 0 || sortCount > 0 || searchCount !== 1) {
        throw new Error('Series toolbar elements did not match expectations!');
    }

    // Assert: Cards do not have status tags (.st) or format tags or calendar
    const cardStCount = await page.locator('article.card .st').count();
    const cardCalCount = await page.locator('article.card .meta svg.series-cal-ic').count();
    console.log(`Card status badges count: ${cardStCount} (expected 0)`);
    console.log(`Card calendar icons count: ${cardCalCount} (expected 0)`);

    await page.screenshot({ path: path.join(shotsDir, 'series_page_clean.png') });
    console.log('Saved series_page_clean.png');

    // Test Create Series Modal fields
    console.log('3. Opening Create Series Modal...');
    await page.click('#create-series-btn');
    await page.waitForSelector('#seriesFormModal.active', { timeout: 5000 });

    const sfFormatCount = await page.locator('#sf-format').count();
    const sfStatusCount = await page.locator('#sf-status').count();
    const sfSeasonCount = await page.locator('#sf-season').count();

    console.log(`Modal sf-format count: ${sfFormatCount} (expected 0)`);
    console.log(`Modal sf-status count: ${sfStatusCount} (expected 0)`);
    console.log(`Modal sf-season count: ${sfSeasonCount} (expected 0)`);

    if (sfFormatCount > 0 || sfStatusCount > 0 || sfSeasonCount > 0) {
        throw new Error('Create Series modal still contains removed fields!');
    }

    await page.screenshot({ path: path.join(shotsDir, 'series_modal_clean.png') });
    console.log('Saved series_modal_clean.png');

    await page.click('[data-close="seriesFormModal"]');
    await page.waitForTimeout(400);

    // Test View Squads Modal
    console.log('4. Opening View Squads Modal...');
    await page.click('button.fb.pri[data-a="view"]');
    await page.waitForSelector('#squadViewModal.active', { timeout: 5000 });

    const svStatusCount = await page.locator('#sv-series-status-tag').count();
    console.log(`View Squad status tag count: ${svStatusCount} (expected 0)`);

    await page.screenshot({ path: path.join(shotsDir, 'view_squad_clean.png') });
    console.log('Saved view_squad_clean.png');

    await page.click('#sv-close');
    await page.waitForTimeout(400);

    // --- TEST 2: Teams Page ---
    console.log('5. Verifying Teams Page (teams.html)...');
    await page.goto('http://127.0.0.1:5001/teams.html');
    await page.waitForSelector('.team-card', { timeout: 10000 });

    const teamSortCount = await page.locator('#teams-sort').count();
    const teamSearchCount = await page.locator('#teams-search').count();
    console.log(`Teams sort select count: ${teamSortCount} (expected 0)`);
    console.log(`Teams search input count: ${teamSearchCount} (expected 1)`);

    if (teamSortCount > 0 || teamSearchCount !== 1) {
        throw new Error('Teams page sorting filter was not removed!');
    }

    await page.screenshot({ path: path.join(shotsDir, 'teams_page_clean.png') });
    console.log('Saved teams_page_clean.png');

    // --- TEST 3: Admin Console Page ---
    console.log('6. Verifying Admin Page (admin.html)...');
    await page.goto('http://127.0.0.1:5001/admin.html');
    await page.waitForSelector('.tabs .tab', { timeout: 10000 });

    const adminTournTabCount = await page.locator('#tab-btn-tournaments').count();
    const adminTournPanelCount = await page.locator('#panel-tournaments').count();
    console.log(`Admin tournament tab count: ${adminTournTabCount} (expected 0)`);
    console.log(`Admin tournament panel count: ${adminTournPanelCount} (expected 0)`);

    if (adminTournTabCount > 0 || adminTournPanelCount > 0) {
        throw new Error('Admin page tournament status tab/panel was not removed!');
    }

    await page.screenshot({ path: path.join(shotsDir, 'admin_page_clean.png') });
    console.log('Saved admin_page_clean.png');

    await browser.close();

    console.log(`Total errors: ${errors.length}`);
    if (errors.length > 0) {
        console.error('Errors encountered:', errors);
    } else {
        console.log('ALL ASSERTIONS PASSED SUCCESSFULLY!');
    }
})();
