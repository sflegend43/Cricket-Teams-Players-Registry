const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');
const fs = require('fs');

async function testInAppSeriesSquads() {
    console.log("Starting in-app Series Squads verification on http://127.0.0.1:5001/series.html...");
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const artifactDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe');
    const errors = [];

    const ctx = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        permissions: ['clipboard-read', 'clipboard-write']
    });
    const page = await ctx.newPage();

    page.on('console', msg => {
        if (msg.type() === 'error' && !msg.text().includes('favicon.ico')) {
            errors.push(`[Console Error] ${msg.text()}`);
        }
    });
    page.on('pageerror', err => errors.push(`[Page Error] ${err.message}`));

    // 1. Authenticate as Admin
    console.log("Authenticating...");
    const loginRes = await page.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'admin@cricket.com', password: 'admin123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();
    console.log("Login status:", loginRes.status(), "User:", authData.user ? authData.user.fullname : 'Unknown');

    await page.goto('http://127.0.0.1:5001/landing.html');
    await page.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    // 2. Visit series.html
    console.log("Navigating to series.html...");
    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForSelector('button[data-a="view"]');
    await page.waitForTimeout(500);

    const viewButtons = page.locator('button[data-a="view"]');
    const viewBtnCount = await viewButtons.count();
    console.log(`Found ${viewBtnCount} 'View full squads' buttons.`);

    if (viewBtnCount === 0) {
        throw new Error("No 'View full squads' buttons found on page.");
    }

    // 3. Click 'View full squads' on the first series
    await viewButtons.first().click();
    await page.waitForTimeout(800);

    // 4. Verify modal is active
    const isModalActive = await page.locator('#squadViewModal.active').isVisible();
    console.log("Squad View Modal active:", isModalActive);
    if (!isModalActive) {
        errors.push("Squad View Modal failed to open.");
    }

    const titleText = await page.textContent('#squadViewTitle');
    console.log("Modal title text:", titleText);

    const teamTabCount = await page.locator('#sv-team-tabs .team').count();
    console.log("Team tabs rendered in modal:", teamTabCount);
    if (teamTabCount < 2) {
        errors.push(`Expected at least 2 team tabs, got ${teamTabCount}`);
    }

    // Take screenshot of opened modal on desktop
    await page.screenshot({ path: path.join(artifactDir, 'in_app_squad_view_desktop.png') });
    console.log("Saved in_app_squad_view_desktop.png");

    // 5. Test List view toggle
    const btnList = page.locator('#sv-btn-list');
    if (await btnList.isVisible()) {
        await btnList.click();
        await page.waitForTimeout(400);
        console.log("Toggled to List View");
        await page.screenshot({ path: path.join(artifactDir, 'in_app_squad_view_list.png') });
    }

    // 6. Test Role filter (e.g. Bowler or Batsman)
    const roleChip = page.locator('#sv-content-wrapper .rb[data-r="Bowler"], #sv-content-wrapper .rb[data-r="Batsman"]').first();
    if (await roleChip.isVisible()) {
        const roleName = await roleChip.getAttribute('data-r');
        await roleChip.click();
        await page.waitForTimeout(400);
        console.log(`Filtered by role: ${roleName}`);
        await page.screenshot({ path: path.join(artifactDir, 'in_app_squad_view_role_filter.png') });
    }

    // 7. Test Search input
    const searchInput = page.locator('#sv-player-search');
    if (await searchInput.isVisible()) {
        await searchInput.fill('a');
        await page.waitForTimeout(300);
        console.log("Filtered by query 'a'");
    }

    // 8. Test Export CSV
    const exportBtn = page.locator('#sv-btn-export-csv');
    await exportBtn.click();
    await page.waitForTimeout(400);

    // 9. Close dialog via Escape key
    await page.keyboard.press('Escape');
    await page.waitForTimeout(400);
    const isModalClosed = !(await page.locator('#squadViewModal.active').isVisible());
    console.log("Squad View Modal closed on Escape:", isModalClosed);
    if (!isModalClosed) {
        errors.push("Squad View Modal did not close on Escape.");
    }

    // 10. Mobile viewport test (375x812)
    const mobileCtx = await browser.newContext({
        viewport: { width: 375, height: 812 },
        permissions: ['clipboard-read', 'clipboard-write']
    });
    const mobilePage = await mobileCtx.newPage();
    await mobilePage.goto('http://127.0.0.1:5001/landing.html');
    await mobilePage.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await mobilePage.goto('http://127.0.0.1:5001/series.html');
    await mobilePage.waitForSelector('button[data-a="view"]');
    await mobilePage.locator('button[data-a="view"]').first().click();
    await mobilePage.waitForTimeout(800);
    await mobilePage.screenshot({ path: path.join(artifactDir, 'in_app_squad_view_mobile_375.png') });
    console.log("Saved in_app_squad_view_mobile_375.png");

    await mobileCtx.close();
    await ctx.close();
    await browser.close();

    console.log("\n=== IN-APP VERIFICATION RESULTS ===");
    if (errors.length === 0) {
        console.log("ALL IN-APP VERIFICATION CHECKS PASSED WITH 0 ERRORS!");
    } else {
        console.error("FAILURES DETECTED:", errors);
        process.exit(1);
    }
}

testInAppSeriesSquads().catch(err => {
    console.error("FATAL ERROR IN IN-APP TEST:", err);
    process.exit(1);
});
