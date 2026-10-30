const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');
const assert = require('assert');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

    const errors = [];
    page.on('console', msg => {
        if (msg.type() === 'error') errors.push(msg.text());
    });
    page.on('pageerror', err => errors.push(err.message));

    // Login as Pakistan Manager
    const loginRes = await page.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'manager@pakistan.com', password: 'manager123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();
    assert.ok(authData.token, 'Login failed');

    await page.goto('http://127.0.0.1:5001/landing.html');
    await page.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForTimeout(1000);

    // ==========================================
    // PART 1: TEST VIEW SQUAD WINDOW (#squadViewModal)
    // ==========================================
    console.log('Testing #squadViewModal...');
    const viewBtn = await page.waitForSelector('button.fb.pri[data-a="view"]', { timeout: 8000 });
    await viewBtn.click();
    await page.waitForSelector('#squadViewModal.active', { timeout: 4000 });
    await page.waitForTimeout(600);

    // Switch to Pakistan
    const pakTab = await page.$('#sv-team-tabs button[data-id="pakistan"], #sv-team-tabs button:has-text("Pakistan")');
    if (pakTab) {
        await pakTab.click();
        await page.waitForTimeout(400);
    }

    // Verify elements for team with squad
    const pakMetrics = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        const count = document.getElementById('sv-stat-total').textContent.trim();
        const badge = document.getElementById('sv-stat-badge').textContent.trim();
        const cards = Array.from(document.querySelectorAll('#sv-roles .sv-role-card')).map(c => ({
            name: c.querySelector('.sv-role-name').textContent.trim(),
            count: c.querySelector('.sv-role-num').textContent.trim(),
            pct: c.querySelector('.sv-role-pct').textContent.trim()
        }));

        return {
            count,
            badge,
            cards,
            sideClientH: side.clientHeight,
            sideScrollH: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });

    console.log('Pakistan Squad View Metrics:', pakMetrics);
    assert.ok(parseInt(pakMetrics.count) >= 0, 'Squad count should be a valid number');
    assert.strictEqual(pakMetrics.cards.length, 4, 'Should have 4 role cards');
    assert.strictEqual(pakMetrics.hasScroll, false, 'FAIL: Left pane has scrollbar at 100% zoom');

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const viewDialog = await page.$('.squad-view-dialog');
    await viewDialog.screenshot({ path: path.join(shotsDir, 'view_squad_new_mix_100.png') });

    // Test 90% zoom on view squad modal
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(300);

    const view90Metrics = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        return {
            sideClientH: side.clientHeight,
            sideScrollH: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });
    console.log('View Squad 90% Zoom Metrics:', view90Metrics);
    assert.strictEqual(view90Metrics.hasScroll, false, 'FAIL: Left pane has scrollbar at 90% zoom');
    await viewDialog.screenshot({ path: path.join(shotsDir, 'view_squad_new_mix_90.png') });

    // Switch to empty team (India) at 90% zoom
    const indTab = await page.$('#sv-team-tabs button[data-id="india"], #sv-team-tabs button:has-text("India")');
    if (indTab) {
        await indTab.click();
        await page.waitForTimeout(400);

        const indMetrics = await page.evaluate(() => {
            const count = document.getElementById('sv-stat-total').textContent.trim();
            const badge = document.getElementById('sv-stat-badge').textContent.trim();
            const side = document.querySelector('#squadViewModal aside.side');
            return { count, badge, hasScroll: side.scrollHeight > side.clientHeight };
        });
        console.log('India (Empty) Squad View Metrics:', indMetrics);
        assert.strictEqual(indMetrics.count, '0');
        assert.strictEqual(indMetrics.badge, 'Not Selected');
        assert.strictEqual(indMetrics.hasScroll, false);
        await viewDialog.screenshot({ path: path.join(shotsDir, 'view_squad_empty_team_90.png') });
    }

    // Close view squad modal
    await page.click('#squadViewModal .x');
    await page.waitForTimeout(400);

    // ==========================================
    // PART 2: CONFIRM SELECT SQUAD WINDOW (#squadSelectModal) IS UNCHANGED
    // ==========================================
    console.log('Confirming #squadSelectModal is UNCHANGED...');
    await page.evaluate(() => { document.body.style.zoom = '1.0'; });
    await page.waitForTimeout(200);

    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 6000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active', { timeout: 4000 });
    await page.waitForTimeout(500);

    const selectModalCheck = await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        const stripInSum = sum ? sum.querySelector('#ss-role-mix-strip') : null;
        const pills = stripInSum ? Array.from(stripInSum.querySelectorAll('.squad-mix-pill')).map(p => p.textContent.trim().replace(/\s+/g, ' ')) : [];
        const hasSvContainer = !!document.querySelector('.squad-select-side .sv-mix-container');

        return {
            hasStripInSum: !!stripInSum,
            hasSvContainer,
            pillCount: pills.length,
            pills
        };
    });

    console.log('Select Squad Modal Unchanged Check:', selectModalCheck);
    assert.strictEqual(selectModalCheck.hasStripInSum, true, 'Select squad modal must retain its original strip inside summary box');
    assert.strictEqual(selectModalCheck.hasSvContainer, false, 'Select squad modal must not have sv-mix-container');
    assert.strictEqual(selectModalCheck.pillCount, 4, 'Select squad modal must retain 4 pills');

    const selectDialog = await page.$('.squad-select-dialog');
    await selectDialog.screenshot({ path: path.join(shotsDir, 'squad_select_confirmed_unchanged.png') });

    console.log('Console Errors count:', errors.length);
    assert.strictEqual(errors.length, 0, 'Console errors occurred');

    await browser.close();
    console.log('ALL VERIFICATION ASSERTIONS PASSED 100%!');
})();
