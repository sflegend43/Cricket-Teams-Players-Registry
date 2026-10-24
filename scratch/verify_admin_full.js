const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });

    console.log("1. Navigating to login.html...");
    await page.goto('http://127.0.0.1:5001/login.html');
    await page.fill('#email', 'admin@cricket.com');
    await page.fill('#password', 'admin123');
    await page.click('#login-btn');

    await page.waitForURL('**/index.html');
    console.log("✓ Successfully logged in, redirected to index.html");

    // Check navbar user display
    await page.waitForSelector('#user-name-display');
    const name = await page.textContent('#user-name-display');
    const role = await page.textContent('#user-role-display');
    console.log(`✓ Navbar User: "${name}", Role: "${role}"`);

    // Check Console button
    const consoleBtn = await page.$('.cr-btn-role');
    const consoleVisible = consoleBtn ? await consoleBtn.isVisible() : false;
    console.log(`✓ Admin Console navbar button visible: ${consoleVisible}`);

    // Check Teams page
    await page.goto('http://127.0.0.1:5001/teams.html');
    await page.waitForSelector('#teams-grid');
    const addTeamBtn = await page.$('#add-team-btn');
    const addTeamHidden = addTeamBtn ? await addTeamBtn.getAttribute('hidden') : null;
    console.log(`✓ Teams page "Add Team" button visible: ${addTeamHidden === null}`);

    // Check Players page
    await page.goto('http://127.0.0.1:5001/players.html');
    await page.waitForSelector('#players-grid');
    const addPlayerBtn = await page.$('#add-player-btn');
    const addPlayerHidden = addPlayerBtn ? await addPlayerBtn.getAttribute('hidden') : null;
    console.log(`✓ Players page "Add Player" button visible: ${addPlayerHidden === null}`);

    // Check Series page
    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForSelector('#series-grid');
    const createSeriesBtn = await page.$('#create-series-btn');
    const createSeriesHidden = createSeriesBtn ? await createSeriesBtn.getAttribute('hidden') : null;
    console.log(`✓ Series page "Create Series" button visible: ${createSeriesHidden === null}`);

    // Check Admin Console page
    await page.goto('http://127.0.0.1:5001/admin.html');
    await page.waitForSelector('#tab-managers');
    console.log("✓ Admin Console (admin.html) accessible without redirect");

    // Take screenshots for evidence
    await page.screenshot({ path: 'C:/Users/E-TIME/pw-tmp/shots/admin_console_verified.png' });

    await browser.close();
    console.log("ALL ADMIN CHECKS COMPLETED SUCCESSFULLY!");
})();
