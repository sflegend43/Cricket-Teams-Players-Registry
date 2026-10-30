const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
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
    await mPickBtn.click();
    await page.waitForTimeout(800);

    const info = await page.evaluate(() => {
        const card = document.querySelector('.squad-player-card');
        const children = Array.from(card.children).map(c => ({
            tag: c.tagName,
            cls: c.className,
            box: c.getBoundingClientRect(),
            order: getComputedStyle(c).order,
            flex: getComputedStyle(c).flex
        }));
        return {
            cardBox: card.getBoundingClientRect(),
            cardDisplay: getComputedStyle(card).display,
            cardFlexWrap: getComputedStyle(card).flexWrap,
            cardFlexDir: getComputedStyle(card).flexDirection,
            children
        };
    });

    console.log(JSON.stringify(info, null, 2));
    await browser.close();
})();
