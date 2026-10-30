const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

    // Login as Pakistan Manager
    const loginRes = await page.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'manager@pakistan.com', password: 'manager123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();

    await page.goto('http://127.0.0.1:5001/landing.html');
    await page.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForTimeout(1000);

    const viewBtn = await page.waitForSelector('button.fb.pri[data-a="view"]', { timeout: 8000 });
    await viewBtn.click();
    await page.waitForSelector('#squadViewModal.active', { timeout: 4000 });
    await page.waitForTimeout(600);

    // Test with empty squad (India)
    const indTab = await page.$('#sv-team-tabs button[data-id="india"], #sv-team-tabs button:has-text("India")');
    if (indTab) {
        await indTab.click();
        await page.waitForTimeout(400);
    }

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const dialogEl = await page.$('.squad-view-dialog');
    await dialogEl.screenshot({ path: path.join(shotsDir, 'new_view_squad_empty_team.png') });
    console.log('Saved new_view_squad_empty_team.png');

    await browser.close();
})();
