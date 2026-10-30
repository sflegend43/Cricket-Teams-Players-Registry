const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 } });
    const page = await ctx.newPage();

    // Login as manager
    const loginRes = await page.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'manager@pakistan.com', password: 'manager123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();

    await page.goto('http://127.0.0.1:5001/series.html');
    await page.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await page.reload();
    await page.waitForTimeout(1000);

    // Apply 90% zoom
    await page.evaluate(() => {
        document.body.style.zoom = '0.9';
    });

    // Check squadSelectModal (pick button)
    const pickBtn = await page.$('button.act[data-a="pick"]');
    if (pickBtn) {
        await pickBtn.click();
        await page.waitForSelector('#squadSelectModal.active', { timeout: 3000 });
        await page.waitForTimeout(600);

        const selectSideMetrics = await page.evaluate(() => {
            const side = document.querySelector('.squad-select-side');
            const dialog = document.querySelector('.squad-select-dialog');
            return {
                sideHeight: side ? side.getBoundingClientRect().height : null,
                sideScrollHeight: side ? side.scrollHeight : null,
                sideClientHeight: side ? side.clientHeight : null,
                hasScroll: side ? side.scrollHeight > side.clientHeight : null,
                dialogHeight: dialog ? dialog.getBoundingClientRect().height : null
            };
        });
        console.log('squadSelectModal left side at 90% zoom:', JSON.stringify(selectSideMetrics, null, 2));

        await page.screenshot({ path: 'scratch/shots/select_modal_current_90.png' });

        // Close select modal
        const closeBtn = await page.$('#squadSelectModal .squad-select-x');
        if (closeBtn) await closeBtn.click();
        await page.waitForTimeout(400);
    }

    // Check squadViewModal (view squad button)
    const viewBtn = await page.$('button.act[data-a="view"]');
    if (viewBtn) {
        await viewBtn.click();
        await page.waitForSelector('#squadViewModal.active', { timeout: 3000 });
        await page.waitForTimeout(600);

        const viewSideMetrics = await page.evaluate(() => {
            const side = document.querySelector('#squadViewModal aside.side');
            const dialog = document.querySelector('#squadViewModal .squad-view-dialog');
            return {
                sideHeight: side ? side.getBoundingClientRect().height : null,
                sideScrollHeight: side ? side.scrollHeight : null,
                sideClientHeight: side ? side.clientHeight : null,
                hasScroll: side ? side.scrollHeight > side.clientHeight : null,
                dialogHeight: dialog ? dialog.getBoundingClientRect().height : null
            };
        });
        console.log('squadViewModal left side at 90% zoom:', JSON.stringify(viewSideMetrics, null, 2));

        await page.screenshot({ path: 'scratch/shots/view_modal_current_90.png' });
    }

    await browser.close();
})();
