const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');

    const ctx = await browser.newContext({ viewport: { width: 375, height: 812 } });
    const page = await ctx.newPage();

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
    const mPickBtn = await page.$('button.act[data-a="pick"]');
    if (mPickBtn) {
        await mPickBtn.click();
        await page.waitForTimeout(800);

        // Scroll the dialog or overlay to view the roster list
        await page.evaluate(() => {
            const overlay = document.querySelector('.modal-overlay.active');
            if (overlay) overlay.scrollTop = 500;
        });
        await page.waitForTimeout(300);
        await page.screenshot({ path: path.join(shotsDir, 'squad_modal_mobile_scrolled.png') });
        console.log('Saved squad_modal_mobile_scrolled.png');
    }
    await browser.close();
})();
