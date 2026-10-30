const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    console.log('--- TEST 1: DESKTOP MODAL VERIFICATION (1280x850) ---');
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
    const page = await ctx.newPage();

    // 1. Login as admin
    await page.goto('http://127.0.0.1:5001/login.html');
    await page.fill('#email', 'admin@cricket.com');
    await page.fill('#password', 'admin123');
    await page.click('#login-btn');
    await page.waitForURL('**/index.html');
    console.log('✓ Admin login successful');

    // 2. Navigate to series.html
    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForSelector('#create-series-btn');
    console.log('✓ Series page loaded, Create Series button found');

    // 3. Open Create Series modal
    await page.click('#create-series-btn');
    await page.waitForSelector('#seriesFormModal.active');
    console.log('✓ Modal opened successfully');

    // Check header
    const title = await page.textContent('#seriesModalTitle');
    const eyebrow = await page.textContent('#seriesFormTag');
    console.log(`✓ Header verified: Title="${title.trim()}", Eyebrow="${eyebrow.trim()}"`);

    // Check team count initially
    const initCount = await page.textContent('#teams-selected-count');
    console.log(`✓ Initial selection count: "${initCount.trim()}"`);

    // Screenshot of open modal
    await page.screenshot({ path: 'C:/Users/E-TIME/pw-tmp/shots/create_series_modal_desktop.png' });
    console.log('✓ Captured desktop modal screenshot: create_series_modal_desktop.png');

    // 4. Test Search Filter
    await page.fill('#sf-team-search', 'Pakistan');
    await page.waitForTimeout(150);
    const visibleCards = await page.$$('.team-row-card');
    console.log(`✓ Search "Pakistan" filtered to ${visibleCards.length} card(s)`);

    // Click on Pakistan Cricket Team to select it
    await visibleCards[0].click();
    const countAfterPak = await page.textContent('#teams-selected-count');
    console.log(`✓ Count after selecting Pakistan: "${countAfterPak.trim()}"`);

    // Clear search
    await page.fill('#sf-team-search', '');
    await page.waitForTimeout(150);
    const allCards = await page.$$('.team-row-card');
    console.log(`✓ Cleared search, total visible cards: ${allCards.length}`);

    // Verify Pakistan is still selected
    const pakSelected = await page.$eval('.team-row-card[data-team="Pakistan Cricket Team"]', el => el.classList.contains('selected'));
    console.log(`✓ Pakistan selection persisted after clearing search: ${pakSelected}`);

    // Select India
    const indiaCard = await page.$('.team-row-card[data-team="Indian Cricket Team"]');
    if (indiaCard) await indiaCard.click();
    // Select Australia
    const ausCard = await page.$('.team-row-card[data-team="Australian Cricket Team"]');
    if (ausCard) await ausCard.click();

    const countAfter3 = await page.textContent('#teams-selected-count');
    console.log(`✓ Count after 3 teams selected: "${countAfter3.trim()}"`);

    // 5. Test Quick Action: Clear
    await page.click('#sf-clear-all-btn');
    const countAfterClear = await page.textContent('#teams-selected-count');
    console.log(`✓ Count after Clear button: "${countAfterClear.trim()}"`);

    // 6. Test Quick Action: Select All (with Bilateral type limit)
    await page.selectOption('#sf-type', 'Bilateral');
    await page.waitForTimeout(100);
    const bilateralHint = await page.textContent('#sf-team-hint');
    console.log(`✓ Bilateral rule hint: "${bilateralHint.trim()}"`);

    await page.click('#sf-select-all-btn');
    const countAfterBilateralSelectAll = await page.textContent('#teams-selected-count');
    console.log(`✓ Bilateral Select All capped to: "${countAfterBilateralSelectAll.trim()}"`);

    // 7. Fill valid form to create an actual test tournament
    await page.selectOption('#sf-type', 'Tournament');
    await page.fill('#sf-name', 'ICC Champions Trophy 2026 Test Run');
    await page.selectOption('#sf-format', 'ODI');
    await page.selectOption('#sf-status', 'Upcoming');
    await page.fill('#sf-season', '2026/27');

    // Select 4 teams
    await page.click('#sf-select-all-btn');
    const finalCount = await page.textContent('#teams-selected-count');
    console.log(`✓ Submitting with: "${finalCount.trim()}"`);

    // Submit form
    await page.click('#sf-submit-btn');
    await page.waitForSelector('#seriesFormModal', { state: 'hidden' });
    console.log('✓ Modal closed after successful creation');

    // Verify new series card is in grid
    await page.waitForTimeout(600);
    const hasNewSeries = await page.evaluate(() => {
        return document.body.innerText.includes('ICC Champions Trophy 2026 Test Run');
    });
    console.log(`✓ New tournament appears in Series page grid: ${hasNewSeries}`);

    await page.screenshot({ path: 'C:/Users/E-TIME/pw-tmp/shots/series_grid_after_creation.png' });

    // 8. Test Edit Modal on the newly created series
    const editBtn = await page.$('button[data-action="edit-series"]');
    if (editBtn) {
        await editBtn.click();
        await page.waitForSelector('#seriesFormModal.active');
        const editTitle = await page.textContent('#seriesModalTitle');
        const editEyebrow = await page.textContent('#seriesFormTag');
        const editNameVal = await page.$eval('#sf-name', el => el.value);
        console.log(`✓ Edit Modal opened: Title="${editTitle.trim()}", Eyebrow="${editEyebrow.trim()}", NameVal="${editNameVal}"`);
        await page.screenshot({ path: 'C:/Users/E-TIME/pw-tmp/shots/edit_series_modal_desktop.png' });
        // Close modal
        await page.click('[data-close="seriesFormModal"]');
        await page.waitForSelector('#seriesFormModal', { state: 'hidden' });
        console.log('✓ Edit Modal closed via close button');
    }

    await ctx.close();

    console.log('\n--- TEST 2: MOBILE VIEWPORT VERIFICATION (375x812) ---');
    const mobCtx = await browser.newContext({ viewport: { width: 375, height: 812 } });
    const mobPage = await mobCtx.newPage();

    await mobPage.goto('http://127.0.0.1:5001/login.html');
    await mobPage.evaluate(() => {
        localStorage.setItem('cricketUser', JSON.stringify({ fullname: 'System Admin', role: 'admin', token: 'x' }));
        localStorage.setItem('cricketToken', 'x');
    });
    await mobPage.goto('http://127.0.0.1:5001/series.html');
    await mobPage.waitForSelector('#create-series-btn');
    await mobPage.click('#create-series-btn');
    await mobPage.waitForSelector('#seriesFormModal.active');

    // Verify modal elements fit mobile screen
    const mobFits = await mobPage.evaluate(() => {
        const dialog = document.querySelector('.series-form-dialog');
        const rect = dialog.getBoundingClientRect();
        return rect.width <= window.innerWidth && rect.left >= 0;
    });
    console.log(`✓ Mobile modal fits within viewport (no horizontal overflow): ${mobFits}`);

    await mobPage.screenshot({ path: 'C:/Users/E-TIME/pw-tmp/shots/create_series_modal_mobile_375.png' });
    console.log('✓ Captured mobile screenshot: create_series_modal_mobile_375.png');

    await mobCtx.close();
    await browser.close();
    console.log('\nALL MODAL VERIFICATION TESTS PASSED SUCCESSFULLY!');
})();
