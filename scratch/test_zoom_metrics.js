const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

    // Login as manager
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

    // Click pick button
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 5000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active', { timeout: 3000 });
    await page.waitForTimeout(500);

    // Measure at 100% zoom
    const m100 = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const box = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');
        const dialog = document.querySelector('.squad-select-dialog');
        const split = document.querySelector('.squad-select-split');
        return {
            zoom: '100%',
            dialogH: dialog.offsetHeight,
            splitH: split.offsetHeight,
            sideH: side.offsetHeight,
            sideScrollH: side.scrollHeight,
            sideClientH: side.clientHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            boxH: box.offsetHeight,
            ftH: ft.offsetHeight,
            emptySpace: side.clientHeight - (box.offsetTop + box.offsetHeight + ft.offsetHeight)
        };
    });
    console.log('100% Zoom:', JSON.stringify(m100, null, 2));

    await page.screenshot({ path: 'scratch/shots/select_modal_100.png' });

    // Set 90% zoom
    await page.evaluate(() => {
        document.body.style.zoom = '0.9';
    });
    await page.waitForTimeout(300);

    const m90 = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const box = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');
        const dialog = document.querySelector('.squad-select-dialog');
        const split = document.querySelector('.squad-select-split');
        return {
            zoom: '90%',
            dialogH: dialog.offsetHeight,
            splitH: split.offsetHeight,
            sideH: side.offsetHeight,
            sideScrollH: side.scrollHeight,
            sideClientH: side.clientHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            boxH: box.offsetHeight,
            ftH: ft.offsetHeight,
            emptySpace: side.clientHeight - (box.offsetTop + box.offsetHeight + ft.offsetHeight)
        };
    });
    console.log('90% Zoom:', JSON.stringify(m90, null, 2));

    await page.screenshot({ path: 'scratch/shots/select_modal_90.png' });

    // Also close and check squadViewModal
    await page.click('#squadSelectModal .squad-select-x');
    await page.waitForTimeout(400);

    const viewBtn = await page.waitForSelector('button.fb.pri[data-a="view"]', { timeout: 5000 });
    await viewBtn.click();
    await page.waitForSelector('#squadViewModal.active', { timeout: 3000 });
    await page.waitForTimeout(500);

    const v90 = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        const dialog = document.querySelector('#squadViewModal .squad-view-dialog');
        return {
            zoom: '90%',
            sideH: side.offsetHeight,
            sideScrollH: side.scrollHeight,
            sideClientH: side.clientHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            dialogH: dialog.offsetHeight
        };
    });
    console.log('squadViewModal 90% Zoom:', JSON.stringify(v90, null, 2));

    await page.screenshot({ path: 'scratch/shots/view_modal_90.png' });

    await browser.close();
})();
