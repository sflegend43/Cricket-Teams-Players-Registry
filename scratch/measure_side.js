const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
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

    const metrics = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const split = document.querySelector('.squad-select-split');
        const dialog = document.querySelector('.squad-select-dialog');
        const hd = document.querySelector('.squad-select-hd');
        const sum = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');
        const mix = document.querySelector('.squad-mix-strip');

        return {
            side: {
                clientHeight: side.clientHeight,
                scrollHeight: side.scrollHeight,
                hasScroll: side.scrollHeight > side.clientHeight,
                styleOverflow: getComputedStyle(side).overflowY
            },
            split: {
                height: split.getBoundingClientRect().height
            },
            dialog: {
                height: dialog.getBoundingClientRect().height
            },
            hd: hd.getBoundingClientRect().height,
            sum: sum.getBoundingClientRect().height,
            ft: ft.getBoundingClientRect().height,
            mix: {
                width: mix.getBoundingClientRect().width,
                pills: Array.from(mix.children).map(c => ({
                    text: c.textContent.trim().replace(/\s+/g, ' '),
                    width: c.getBoundingClientRect().width,
                    top: c.getBoundingClientRect().top
                }))
            }
        };
    });

    console.log(JSON.stringify(metrics, null, 2));
    await browser.close();
})();
