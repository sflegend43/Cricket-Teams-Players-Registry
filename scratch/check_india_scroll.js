const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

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

    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(200);

    // Switch to India
    const indTab = await page.$('#sv-team-tabs button[data-id="india"], #sv-team-tabs button:has-text("India")');
    if (indTab) {
        await indTab.click();
        await page.waitForTimeout(400);

        const details = await page.evaluate(() => {
            const side = document.querySelector('#squadViewModal aside.side');
            return {
                sideClientH: side.clientHeight,
                sideScrollH: side.scrollHeight,
                diff: side.scrollHeight - side.clientHeight,
                children: Array.from(side.children).map(c => ({
                    tag: c.tagName,
                    class: c.className,
                    id: c.id,
                    h: c.offsetHeight
                }))
            };
        });
        console.log(JSON.stringify(details, null, 2));
    }

    await browser.close();
})();
