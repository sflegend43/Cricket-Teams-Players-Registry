const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');
const assert = require('assert');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

    // Track console errors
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

    // Find and click the pick squad button
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 6000 });
    assert.ok(pickBtn, 'Pick button not found');
    await pickBtn.click();

    await page.waitForSelector('#squadSelectModal.active', { timeout: 4000 });
    await page.waitForTimeout(500);

    // 1. Verify Upgraded Squad Mix elements exist
    const mixVerification = await page.evaluate(() => {
        const wrap = document.querySelector('.squad-mix-wrap');
        const lbl = wrap ? wrap.querySelector('.lbl') : null;
        const grid = document.querySelector('#ss-role-mix-strip');
        const cards = grid ? Array.from(grid.querySelectorAll('.ro')) : [];

        return {
            hasWrap: !!wrap,
            labelText: lbl ? lbl.textContent.trim() : null,
            gridId: grid ? grid.id : null,
            cardCount: cards.length,
            cards: cards.map(c => ({
                text: c.textContent.trim().replace(/\s+/g, ' '),
                hasDot: !!c.querySelector('i'),
                dotColor: c.querySelector('i') ? getComputedStyle(c.querySelector('i')).backgroundColor : null,
                count: c.querySelector('b') ? c.querySelector('b').textContent.trim() : null,
                isWarn: c.classList.contains('warn')
            }))
        };
    });

    console.log('Upgraded Squad Mix Verification:', JSON.stringify(mixVerification, null, 2));
    assert.strictEqual(mixVerification.hasWrap, true, 'Wrap missing');
    assert.strictEqual(mixVerification.labelText.toLowerCase(), 'squad mix', 'Label mismatch');
    assert.strictEqual(mixVerification.cardCount, 4, 'Should have 4 role cards');

    // 2. Test 90% zoom metrics: MUST have NO scroll on left side!
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(300);

    const m90 = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            sideClientH: side.clientHeight,
            sideScrollH: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });
    console.log('90% Zoom Metrics:', m90);
    assert.strictEqual(m90.hasScroll, false, 'FAIL: Left side has a scrollbar at 90% zoom!');

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const dialogEl = await page.$('.squad-select-dialog');
    await dialogEl.screenshot({ path: path.join(shotsDir, 'squad_select_90zoom_verified.png') });
    console.log('Saved squad_select_90zoom_verified.png');

    // 3. Test 100% zoom metrics
    await page.evaluate(() => { document.body.style.zoom = '1.0'; });
    await page.waitForTimeout(300);

    const m100 = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            sideClientH: side.clientHeight,
            sideScrollH: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });
    console.log('100% Zoom Metrics:', m100);
    assert.strictEqual(m100.hasScroll, false, 'FAIL: Left side has a scrollbar at 100% zoom!');
    await dialogEl.screenshot({ path: path.join(shotsDir, 'squad_select_100zoom_verified.png') });
    console.log('Saved squad_select_100zoom_verified.png');

    // 4. Test interactivity: Click "Select Top 15"
    const top15Btn = await page.waitForSelector('#ss-btn-top15');
    await top15Btn.click();
    await page.waitForTimeout(400);

    const afterTop15 = await page.evaluate(() => {
        const selected = document.getElementById('ss-selected-count').textContent.trim();
        const grid = document.querySelector('#ss-role-mix-strip');
        const cards = Array.from(grid.querySelectorAll('.ro')).map(c => c.textContent.trim().replace(/\s+/g, ' '));
        const side = document.querySelector('.squad-select-side');
        return {
            selected,
            cards,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });
    console.log('After Select Top 15:', afterTop15);
    assert.strictEqual(afterTop15.selected, '15', 'Should select 15 players');
    assert.strictEqual(afterTop15.hasScroll, false, 'Should have no scroll after selecting 15');

    // Re-verify at 90% zoom with 15 selected
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(200);
    const m90After15 = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return { hasScroll: side.scrollHeight > side.clientHeight };
    });
    assert.strictEqual(m90After15.hasScroll, false, 'FAIL: Left side scrolled with 15 players at 90% zoom!');
    await dialogEl.screenshot({ path: path.join(shotsDir, 'squad_select_top15_90zoom_verified.png') });
    console.log('Saved squad_select_top15_90zoom_verified.png');

    // 5. Test Clear
    const clearBtn = await page.waitForSelector('#ss-btn-clear');
    await clearBtn.click();
    await page.waitForTimeout(300);

    const afterClear = await page.evaluate(() => {
        return document.getElementById('ss-selected-count').textContent.trim();
    });
    assert.strictEqual(afterClear, '0', 'Clear failed');

    // 6. Test view squad modal as well
    const closeBtn = await page.waitForSelector('#squadSelectModal .squad-select-x');
    await closeBtn.click();
    await page.waitForTimeout(400);

    const viewBtn = await page.waitForSelector('button.fb.pri[data-a="view"]');
    await viewBtn.click();
    await page.waitForSelector('#squadViewModal.active', { timeout: 4000 });
    await page.waitForTimeout(400);

    const viewModalVerified = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        return {
            hasScroll: side.scrollHeight > side.clientHeight,
            roleCards: Array.from(document.querySelectorAll('#sv-roles .ro')).map(c => c.textContent.trim().replace(/\s+/g, ' '))
        };
    });
    console.log('View Squad Modal at 90% zoom:', viewModalVerified);
    assert.strictEqual(viewModalVerified.hasScroll, false, 'View squad modal has scrollbar');

    const viewDialogEl = await page.$('.squad-view-dialog');
    await viewDialogEl.screenshot({ path: path.join(shotsDir, 'squad_view_modal_90zoom_verified.png') });
    console.log('Saved squad_view_modal_90zoom_verified.png');

    console.log('Console Errors count:', errors.length);
    if (errors.length > 0) {
        console.log('Errors:', errors);
    }
    assert.strictEqual(errors.length, 0, 'Unexpected console errors');

    await browser.close();
    console.log('ALL VERIFICATION ASSERTIONS PASSED PERFECTLY!');
})();
