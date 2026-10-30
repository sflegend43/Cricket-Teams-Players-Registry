const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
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
    await page.waitForTimeout(1000);
    const viewBtn = await page.waitForSelector('button.fb.pri[data-a="view"]');
    await viewBtn.click();
    await page.waitForSelector('#squadViewModal.active');
    await page.waitForTimeout(600);
    const topEl = await page.evaluate(() => {
        const t = document.querySelector('.sv-sum-top');
        return {
            h: t.offsetHeight,
            children: Array.from(t.children).map(c => ({
                tag: c.tagName,
                class: c.className,
                id: c.id,
                h: c.offsetHeight,
                computedH: getComputedStyle(c).height,
                lineHeight: getComputedStyle(c).lineHeight
            }))
        };
    });
    console.log(JSON.stringify(topEl, null, 2));
    await browser.close();
})();
