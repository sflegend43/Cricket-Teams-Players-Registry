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

    const sideMetrics = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        const dialog = document.querySelector('#squadViewModal .squad-view-dialog');
        const roles = document.querySelector('#sv-roles');
        const sideActions = document.querySelector('.side-actions');
        const title = document.querySelector('#sv-title');
        const meta = document.querySelector('#sv-series-meta');

        return {
            dialogH: dialog.offsetHeight,
            sideH: side.offsetHeight,
            sideScrollH: side.scrollHeight,
            sideClientH: side.clientHeight,
            titleH: title ? title.offsetHeight : null,
            metaH: meta ? meta.offsetHeight : null,
            rolesH: roles ? roles.offsetHeight : null,
            sideActionsH: sideActions ? sideActions.offsetHeight : null,
            sidePadding: getComputedStyle(side).padding,
            sideGap: getComputedStyle(side).gap,
            rolesHTML: roles ? roles.innerHTML : null,
            children: Array.from(side.children).map(c => ({
                tag: c.tagName,
                class: c.className,
                id: c.id,
                h: c.offsetHeight,
                rect: c.getBoundingClientRect()
            }))
        };
    });

    console.log(JSON.stringify(sideMetrics, null, 2));

    await page.screenshot({ path: 'scratch/shots/current_view_squad_modal_100.png' });

    // 90% zoom
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(300);
    await page.screenshot({ path: 'scratch/shots/current_view_squad_modal_90.png' });

    await browser.close();
})();
