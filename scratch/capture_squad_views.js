const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');

const outDir = path.join(__dirname, '..', 'srs_analysis', 'screenshots2');
const baseUrl = 'http://127.0.0.1:5001';

async function run() {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const p = await ctx.newPage();

    // Login as fan
    await p.goto(baseUrl + '/login.html');
    await p.fill('#email', 'fan_s8_1793018630.947116@test.com');
    await p.fill('#password', 'password123');
    await p.click('#login-btn');
    await p.waitForNavigation({ waitUntil: 'networkidle' }).catch(() => {});
    await p.waitForTimeout(1000);

    // Go to series.html
    await p.goto(baseUrl + '/series.html');
    await p.waitForSelector('button[data-a="view"]', { timeout: 10000 });
    const viewBtn = await p.$('button[data-a="view"]');
    console.log('Found viewBtn:', !!viewBtn);
    if (viewBtn) {
        await viewBtn.click();
        await p.waitForSelector('#squadViewModal.active', { timeout: 5000 });
        await p.waitForTimeout(1200);
        await p.screenshot({ path: path.join(outDir, 'squad_view_modal_final.png') });
        console.log('Saved squad_view_modal_final.png');

        const tabs = await p.$$('#sv-team-tabs button');
        console.log('Found tabs:', tabs.length);
        if (tabs.length > 1) {
            await tabs[1].click();
            await p.waitForTimeout(1000);
            await p.screenshot({ path: path.join(outDir, 'squad_view_modal_draft.png') });
            console.log('Saved squad_view_modal_draft.png');
        }
    }

    await browser.close();
    console.log('Squad view modal capture complete.');
}

run().catch(console.error);
