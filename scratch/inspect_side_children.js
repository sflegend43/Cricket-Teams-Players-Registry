const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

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
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 5000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active');
    await page.waitForTimeout(500);

    const info = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            sideComputed: {
                height: side.offsetHeight,
                display: getComputedStyle(side).display,
                flexDirection: getComputedStyle(side).flexDirection,
                gap: getComputedStyle(side).gap,
                padding: getComputedStyle(side).padding,
                overflowY: getComputedStyle(side).overflowY
            },
            children: Array.from(side.children).map(c => ({
                tag: c.tagName,
                class: c.className,
                id: c.id,
                height: c.offsetHeight,
                marginTop: getComputedStyle(c).marginTop,
                marginBottom: getComputedStyle(c).marginBottom,
                padding: getComputedStyle(c).padding
            }))
        };
    });

    console.log(JSON.stringify(info, null, 2));
    await browser.close();
})();
