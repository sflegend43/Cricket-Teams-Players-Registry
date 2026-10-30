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

    const context = await browser.newContext({
        viewport: { width: 1280, height: 850 }
    });
    const page = await context.newPage();

    const consoleErrors = [];
    page.on('console', msg => {
        if (msg.type() === 'error' && !msg.text().includes('favicon.ico')) {
            console.error('Browser console error:', msg.text());
            consoleErrors.push(msg.text());
        }
    });
    page.on('pageerror', err => {
        console.error('Page error:', err);
        consoleErrors.push(err.toString());
    });

    console.log('1. Logging in via API...');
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

    console.log('2. Navigating to series.html...');
    await page.goto('http://127.0.0.1:5001/series.html');
    const viewBtn = await page.waitForSelector('button[data-a="view"]', { timeout: 10000 });
    console.log('3. View full squads button loaded.');

    await viewBtn.click();
    console.log('4. Clicked View full squads button.');

    // Wait for squadViewModal to become active
    await page.waitForSelector('#squadViewModal.active', { state: 'visible', timeout: 5000 });
    console.log('5. #squadViewModal is active.');

    // Wait for content to render (team buttons appear)
    await page.waitForSelector('#sv-team-tabs button.team', { state: 'visible', timeout: 5000 });
    console.log('6. Team tabs rendered.');

    // Check title and sidebar
    const titleText = await page.textContent('#sv-title');
    console.log('Title text:', titleText.replace(/\s+/g, ' ').trim());

    const rolesCount = await page.locator('#sv-roles .ro').count();
    console.log(`Squad mix roles count: ${rolesCount}`);

    const cardsCount = await page.locator('#sv-scroll .c').count();
    console.log(`Player cards count: ${cardsCount}`);

    const teamTabsCount = await page.locator('#sv-team-tabs button.team').count();
    console.log(`Team tabs count: ${teamTabsCount}`);

    // Wait slightly for any kit images / svgs to settle
    await page.waitForTimeout(500);

    // Take desktop screenshot
    await page.screenshot({ path: path.join(shotsDir, 'squad_view_redesign_desktop.png') });
    console.log('7. Desktop screenshot saved.');

    // Test clicking a different team tab if there are multiple teams
    if (teamTabsCount > 1) {
        const secondTab = page.locator('#sv-team-tabs button.team').nth(1);
        const secondTabName = await secondTab.locator('b').textContent();
        console.log(`Switching to second team: ${secondTabName}`);
        await secondTab.click();
        await page.waitForTimeout(500);

        const newCardsCount = await page.locator('#sv-scroll .c').count();
        console.log(`Second team cards count: ${newCardsCount}`);
        await page.screenshot({ path: path.join(shotsDir, 'squad_view_redesign_team2.png') });
    }

    // Test tablet viewport
    await page.setViewportSize({ width: 800, height: 900 });
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(shotsDir, 'squad_view_redesign_tablet.png') });
    console.log('8. Tablet screenshot saved.');

    // Test mobile viewport
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(shotsDir, 'squad_view_redesign_mobile.png') });
    console.log('9. Mobile screenshot saved.');

    // Restore desktop viewport & Test close button
    await page.setViewportSize({ width: 1280, height: 850 });
    await page.waitForTimeout(300);
    const closeBtn = page.locator('#sv-close');
    await closeBtn.click();
    await page.waitForFunction(() => !document.getElementById('squadViewModal').classList.contains('active'), { timeout: 3000 });
    console.log('10. Squad view modal closed successfully.');

    await browser.close();

    console.log(`Total console errors: ${consoleErrors.length}`);
    if (consoleErrors.length > 0) {
        console.log('Console errors:', consoleErrors);
    }
})();
