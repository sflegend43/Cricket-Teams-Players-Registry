const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');
const fs = require('fs');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    if (!fs.existsSync(shotsDir)) fs.mkdirSync(shotsDir, { recursive: true });

    const errors = [];
    console.log('=== TEST: BALANCED ENLARGED SQUAD MODAL (NO SCROLL, 1-LINE PILLS) ===');
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
    const page = await ctx.newPage();

    page.on('console', msg => {
        if (msg.type() === 'error' && !msg.text().includes('favicon.ico')) {
            errors.push(`[Console Error] ${msg.text()}`);
        }
    });
    page.on('pageerror', err => errors.push(`[Page Error] ${err.message}`));

    // 1. Login
    console.log('Logging in as manager@pakistan.com...');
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

    // 2. Open series page & pick squad
    await page.goto('http://127.0.0.1:5001/series.html');
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 8000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active', { timeout: 5000 });
    await page.waitForTimeout(600);

    // 3. Desktop Measurements & Assertions
    const stats = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const hd = document.querySelector('.squad-select-hd');
        const sum = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            text: p.textContent.trim().replace(/\s+/g, ' '),
            top: Math.round(p.getBoundingClientRect().top),
            width: Math.round(p.getBoundingClientRect().width * 10) / 10,
            overflow: p.scrollWidth > p.clientWidth
        }));

        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            allPillsSameLine: pills.every(p => p.top === pills[0].top),
            hdHeight: hd.clientHeight,
            sumHeight: sum.clientHeight,
            ftHeight: ft.clientHeight,
            pills
        };
    });

    console.log('--- Desktop Measurements ---');
    console.log('Client Height:', stats.sideClientHeight);
    console.log('Scroll Height:', stats.sideScrollHeight);
    console.log('Has Scroll:', stats.hasScroll);
    console.log('All 4 Pills on Same Line:', stats.allPillsSameLine);
    console.log('Pills:', JSON.stringify(stats.pills, null, 2));

    if (stats.hasScroll) throw new Error('Left side has vertical scroll on desktop!');
    if (!stats.allPillsSameLine) throw new Error('Pills are not all on 1 line on desktop!');

    await page.screenshot({ path: path.join(shotsDir, 'squad_modal_enlarged_desktop.png') });
    console.log('Saved squad_modal_enlarged_desktop.png');

    // 4. Test Select Top 15
    console.log('Testing "Select Top 15"...');
    await page.click('#ss-btn-top15');
    await page.waitForTimeout(400);

    const statsTop15 = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            text: p.textContent.trim().replace(/\s+/g, ' '),
            top: Math.round(p.getBoundingClientRect().top)
        }));
        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            allPillsSameLine: pills.every(p => p.top === pills[0].top),
            pills
        };
    });

    console.log('Top 15 Has Scroll:', statsTop15.hasScroll);
    console.log('Top 15 All Pills Same Line:', statsTop15.allPillsSameLine);

    if (statsTop15.hasScroll) throw new Error('Left side has scroll after selecting Top 15!');
    if (!statsTop15.allPillsSameLine) throw new Error('Pills not on 1 line after Top 15!');

    await page.screenshot({ path: path.join(shotsDir, 'squad_modal_enlarged_top15.png') });
    console.log('Saved squad_modal_enlarged_top15.png');

    // 5. Test Tablet
    console.log('=== TEST TABLET VIEWPORT (850x750) ===');
    const tabletCtx = await browser.newContext({ viewport: { width: 850, height: 750 } });
    const tabletPage = await tabletCtx.newPage();
    await tabletPage.goto('http://127.0.0.1:5001/landing.html');
    await tabletPage.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await tabletPage.goto('http://127.0.0.1:5001/series.html');
    const tPickBtn = await tabletPage.waitForSelector('button.act[data-a="pick"]', { timeout: 8000 });
    await tPickBtn.click();
    await tabletPage.waitForSelector('#squadSelectModal.active', { timeout: 5000 });
    await tabletPage.waitForTimeout(600);

    const tStats = await tabletPage.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            top: Math.round(p.getBoundingClientRect().top)
        }));
        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            allPillsSameLine: pills.every(p => p.top === pills[0].top)
        };
    });
    console.log('Tablet Stats:', tStats);
    if (tStats.hasScroll) throw new Error('Tablet has scroll!');
    if (!tStats.allPillsSameLine) throw new Error('Tablet pills wrapped!');

    await tabletPage.screenshot({ path: path.join(shotsDir, 'squad_modal_enlarged_tablet.png') });
    console.log('Saved squad_modal_enlarged_tablet.png');

    // 6. Test Mobile
    console.log('=== TEST MOBILE VIEWPORT (375x812) ===');
    const mobileCtx = await browser.newContext({ viewport: { width: 375, height: 812 } });
    const mobilePage = await mobileCtx.newPage();
    await mobilePage.goto('http://127.0.0.1:5001/landing.html');
    await mobilePage.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await mobilePage.goto('http://127.0.0.1:5001/series.html');
    const mPickBtn = await mobilePage.waitForSelector('button.act[data-a="pick"]', { timeout: 8000 });
    await mPickBtn.click();
    await mobilePage.waitForSelector('#squadSelectModal.active', { timeout: 5000 });
    await mobilePage.waitForTimeout(600);

    await mobilePage.screenshot({ path: path.join(shotsDir, 'squad_modal_enlarged_mobile.png') });
    console.log('Saved squad_modal_enlarged_mobile.png');

    console.log('=== SUMMARY ===');
    console.log('Console Errors:', errors.length);
    if (errors.length > 0) console.error(errors);
    else console.log('✓ 0 console errors detected!');

    await browser.close();
    console.log('Verification finished successfully.');
})();
