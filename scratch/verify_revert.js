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

    // Click pick squad button
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 6000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active', { timeout: 4000 });
    await page.waitForTimeout(500);

    // Verify reverted structure: .squad-mix-strip inside .squad-summary-box
    const info = await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        const stripInSum = sum ? sum.querySelector('#ss-role-mix-strip') : null;
        const separateWrap = document.querySelector('.squad-mix-wrap');
        const pills = stripInSum ? Array.from(stripInSum.querySelectorAll('.squad-mix-pill')).map(p => p.textContent.trim().replace(/\s+/g, ' ')) : [];

        return {
            hasStripInSum: !!stripInSum,
            hasSeparateWrap: !!separateWrap,
            pills
        };
    });

    console.log('Reverted structure verification:', info);
    assert.strictEqual(info.hasStripInSum, true, 'ss-role-mix-strip should be inside .squad-summary-box');
    assert.strictEqual(info.hasSeparateWrap, false, '.squad-mix-wrap should not exist');
    assert.strictEqual(info.pills.length, 4, 'Should have 4 squad-mix-pills');

    // Click Top 15
    await page.click('#ss-btn-top15');
    await page.waitForTimeout(300);
    const selCount = await page.evaluate(() => document.getElementById('ss-selected-count').textContent.trim());
    assert.strictEqual(selCount, '15');

    // Screenshot
    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const dialogEl = await page.$('.squad-select-dialog');
    await dialogEl.screenshot({ path: path.join(shotsDir, 'squad_select_reverted.png') });
    console.log('Saved squad_select_reverted.png');

    assert.strictEqual(errors.length, 0, 'Console errors occurred');
    await browser.close();
    console.log('REVERT TEST PASSED!');
})();
