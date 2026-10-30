const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');
const fs = require('fs');

async function testSeriesSquads() {
    console.log("Starting Series Squads verification...");
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    
    const errors = [];
    const filePath = 'file:///' + path.resolve('series squad/Series Squads (1).html').replace(/\\/g, '/');
    const artifactDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe');

    // Test 1: Desktop 1440x900 (100% zoom)
    {
        const ctx = await browser.newContext({
            viewport: { width: 1440, height: 900 },
            permissions: ['clipboard-read', 'clipboard-write']
        });
        const page = await ctx.newPage();
        page.on('console', msg => {
            if (msg.type() === 'error') errors.push(`[Console Error] ${msg.text()}`);
        });
        page.on('pageerror', err => errors.push(`[Page Error] ${err.message}`));

        await page.goto(filePath);
        await page.waitForSelector('#dialog');

        // Check Pakistan is selected by default and has 12 players
        const pakSelected = await page.getAttribute('.team[data-id="pakistan"]', 'aria-selected');
        console.log("Pakistan team selected by default:", pakSelected === 'true');
        
        const countText = await page.textContent('.sum .big b');
        console.log("Squad count displayed:", countText);
        if (countText !== '12') errors.push(`Expected 12 players for Pakistan, got ${countText}`);

        // Verify player cards rendered
        const cardCount = await page.locator('.grid .c').count();
        console.log("Rendered card count:", cardCount);
        if (cardCount !== 12) errors.push(`Expected 12 player cards, got ${cardCount}`);

        await page.screenshot({ path: path.join(artifactDir, 'series_squad_desktop_1440.png'), fullPage: false });
        await ctx.close();
    }

    // Test 2: Laptop 1366x768 (100% and 90% zoom)
    {
        const ctx = await browser.newContext({
            viewport: { width: 1366, height: 768 },
            permissions: ['clipboard-read', 'clipboard-write']
        });
        const page = await ctx.newPage();
        await page.goto(filePath);
        await page.waitForSelector('#dialog');
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_laptop_1366.png'), fullPage: false });

        // Test 90% zoom simulation
        await page.evaluate(() => {
            document.body.style.zoom = '0.9';
        });
        await page.waitForTimeout(300);
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_laptop_90zoom.png'), fullPage: false });
        await ctx.close();
    }

    // Test 3: Interactions (Team switch, filter, sort, list view, copy CSV)
    {
        const ctx = await browser.newContext({
            viewport: { width: 1440, height: 900 },
            permissions: ['clipboard-read', 'clipboard-write']
        });
        const page = await ctx.newPage();
        await page.goto(filePath);
        await page.waitForSelector('#dialog');

        // 3a: Switch to India (Empty state test)
        await page.click('.team[data-id="india"]');
        await page.waitForTimeout(200);
        const indiaSelected = await page.getAttribute('.team[data-id="india"]', 'aria-selected');
        const emptyMsg = await page.textContent('.empty b');
        console.log("India selected:", indiaSelected === 'true', "Empty message:", emptyMsg);
        if (!emptyMsg.includes('No squad selected yet')) {
            errors.push(`Expected 'No squad selected yet', got '${emptyMsg}'`);
        }
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_india_empty.png'), fullPage: false });

        // 3b: Switch back to Pakistan
        await page.click('.team[data-id="pakistan"]');
        await page.waitForTimeout(200);

        // 3c: Filter by Role (Bowlers)
        await page.click('.rb[data-r="Bowler"]');
        await page.waitForTimeout(200);
        const bowlerCards = await page.locator('.grid .c').count();
        console.log("Bowler cards count:", bowlerCards);
        if (bowlerCards !== 4) errors.push(`Expected 4 bowlers, got ${bowlerCards}`);
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_bowlers_filter.png'), fullPage: false });

        // Reset to All
        await page.click('.rb[data-r="All"]');
        await page.waitForTimeout(200);

        // 3d: Search player (e.g. "Babar")
        await page.fill('#q', 'Babar');
        await page.waitForTimeout(200);
        const babarCount = await page.locator('.grid .c').count();
        const babarName = await page.textContent('.grid .c h3');
        console.log("Search 'Babar' count:", babarCount, "Name:", babarName);
        if (babarCount !== 1 || !babarName.includes('Babar Azam')) {
            errors.push(`Expected 1 card for Babar Azam, got ${babarCount}`);
        }

        // 3e: Search with no results
        await page.fill('#q', 'NonexistentPlayer');
        await page.waitForTimeout(200);
        const noMatchMsg = await page.textContent('.empty b');
        console.log("No match message:", noMatchMsg);
        if (!noMatchMsg.includes('No players match')) {
            errors.push(`Expected 'No players match', got '${noMatchMsg}'`);
        }

        // Clear search
        await page.fill('#q', '');
        await page.waitForTimeout(200);

        // 3f: List view toggle
        await page.click('button[data-v="list"]');
        await page.waitForTimeout(200);
        const rowCount = await page.locator('.list .r').count();
        console.log("List view row count:", rowCount);
        if (rowCount !== 12) errors.push(`Expected 12 rows in list view, got ${rowCount}`);
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_list_view.png'), fullPage: false });

        // 3g: Sort by A-Z in List view
        await page.selectOption('#sort', 'az');
        await page.waitForTimeout(200);
        const firstPlayerName = await page.locator('.list .r b.n').first().textContent();
        console.log("First player sorted A-Z:", firstPlayerName);
        if (!firstPlayerName.includes('Babar Azam')) {
            errors.push(`Expected Babar Azam first in A-Z sort, got ${firstPlayerName}`);
        }

        // 3h: Copy CSV button test
        await page.click('#csv');
        await page.waitForSelector('.toast.show');
        const toastText = await page.textContent('.toast');
        console.log("Toast message on Copy CSV:", toastText);
        if (!toastText.includes('Squad copied as CSV')) {
            errors.push(`Expected toast 'Squad copied as CSV', got '${toastText}'`);
        }

        // 3i: Close dialog via Escape key and reopen
        await page.keyboard.press('Escape');
        await page.waitForTimeout(200);
        const isDialogHidden = await page.getAttribute('#dialog', 'hidden');
        console.log("Dialog hidden after Escape:", isDialogHidden !== null);
        
        await page.click('#reopen');
        await page.waitForTimeout(200);
        const isDialogVisible = await page.isVisible('#dialog');
        console.log("Dialog visible after Reopen:", isDialogVisible);

        await ctx.close();
    }

    // Test 4: Mobile Viewport 375x812
    {
        const ctx = await browser.newContext({
            viewport: { width: 375, height: 812 },
            permissions: ['clipboard-read', 'clipboard-write']
        });
        const page = await ctx.newPage();
        await page.goto(filePath);
        await page.waitForSelector('#dialog');
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_mobile_375.png'), fullPage: true });

        // Test list view on mobile
        await page.click('button[data-v="list"]');
        await page.waitForTimeout(200);
        await page.screenshot({ path: path.join(artifactDir, 'series_squad_mobile_list_375.png'), fullPage: true });
        await ctx.close();
    }

    await browser.close();

    console.log("\n=== VERIFICATION RESULTS ===");
    if (errors.length === 0) {
        console.log("ALL VERIFICATION CHECKS PASSED WITH 0 ERRORS!");
    } else {
        console.error("FAILURES DETECTED:", errors);
        process.exit(1);
    }
}

testSeriesSquads().catch(err => {
    console.error("FATAL ERROR IN TEST SCRIPT:", err);
    process.exit(1);
});
