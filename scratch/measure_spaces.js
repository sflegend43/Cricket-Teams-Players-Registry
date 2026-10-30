const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1280, height: 850 } });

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

    const pickBtn = await page.$('button.act[data-a="pick"]');
    await pickBtn.click();
    await page.waitForTimeout(800);

    const measurements = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const hd = document.querySelector('.squad-select-hd');
        const sum = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');

        const sideRect = side.getBoundingClientRect();
        const hdRect = hd.getBoundingClientRect();
        const sumRect = sum.getBoundingClientRect();
        const ftRect = ft.getBoundingClientRect();

        return {
            sideHeight: sideRect.height,
            hdHeight: hdRect.height,
            sumHeight: sumRect.height,
            ftHeight: ftRect.height,
            gapBetweenSumAndFt: ftRect.top - sumRect.bottom,
            bottomSpace: sideRect.bottom - ftRect.bottom
        };
    });

    console.log(JSON.stringify(measurements, null, 2));
    await browser.close();
})();
