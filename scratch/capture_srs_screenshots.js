const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');

const outDir = path.join(__dirname, '..', 'srs_analysis', 'screenshots');
fs.mkdirSync(outDir, { recursive: true });

async function run() {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await context.newPage();

    const baseUrl = 'http://127.0.0.1:5001';

    console.log('Capturing Guest pages...');
    // 1. Guest landing
    await page.goto(`${baseUrl}/landing.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'landing_guest.png') });

    // 2. Guest login & signup
    await page.goto(`${baseUrl}/login.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'login_guest.png') });

    await page.goto(`${baseUrl}/signup.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'signup_guest.png') });

    // 3. Guest teams & players & series
    await page.goto(`${baseUrl}/teams.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'teams_guest.png') });

    await page.goto(`${baseUrl}/players.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'players_guest.png') });

    // Player Card modal as guest
    const playerCard = await page.$('.card');
    if (playerCard) {
        await playerCard.click();
        await page.waitForTimeout(400);
        await page.screenshot({ path: path.join(outDir, 'player_modal_guest.png') });
        const closeBtn = await page.$('#playerCardModal .modal-close');
        if (closeBtn) await closeBtn.click();
        await page.waitForTimeout(300);
    }

    await page.goto(`${baseUrl}/series.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'series_guest.png') });

    // View squad modal
    const viewBtn = await page.$('button.act[data-a="view"]');
    if (viewBtn) {
        await viewBtn.click();
        await page.waitForSelector('#squadViewModal.active', { timeout: 3000 }).catch(() => {});
        await page.waitForTimeout(500);
        await page.screenshot({ path: path.join(outDir, 'view_squad_modal_guest.png') });
        const closeView = await page.$('#squadViewModal .modal-close');
        if (closeView) await closeView.click();
        await page.waitForTimeout(300);
    }

    // 4. Admin login & capture
    console.log('Capturing Admin pages...');
    await page.goto(`${baseUrl}/login.html`, { waitUntil: 'networkidle' });
    await page.fill('#email', 'admin@cricket.com');
    await page.fill('#password', 'admin123');
    await page.click('button[type="submit"]');
    await page.waitForTimeout(1000);

    await page.screenshot({ path: path.join(outDir, 'dashboard_admin.png') });

    await page.goto(`${baseUrl}/admin.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'admin_console_admin.png') });

    await page.click('#tab-btn-branding');
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, 'admin_branding_admin.png') });

    await page.goto(`${baseUrl}/profile.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'profile_admin.png') });

    // 5. Manager login & capture
    console.log('Capturing Manager pages...');
    await page.goto(`${baseUrl}/login.html`, { waitUntil: 'networkidle' });
    await page.fill('#email', 'manager@pakistan.com');
    await page.fill('#password', 'manager123');
    await page.click('button[type="submit"]');
    await page.waitForTimeout(1000);

    await page.screenshot({ path: path.join(outDir, 'dashboard_manager.png') });

    await page.goto(`${baseUrl}/series.html`, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(outDir, 'series_manager.png') });

    // Try opening select squad modal
    const pickBtn = await page.$('button.act[data-a="pick"]');
    if (pickBtn) {
        await pickBtn.click();
        await page.waitForSelector('#squadSelectModal.active', { timeout: 3000 }).catch(() => {});
        await page.waitForTimeout(500);
        await page.screenshot({ path: path.join(outDir, 'squad_select_modal_manager.png') });
    }

    console.log('Screenshots complete.');
    await browser.close();
}

run().catch(err => {
    console.error('Screenshot error:', err);
    process.exit(1);
});
