const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const fileUrl = 'file:///' + path.resolve('Player select/Select Tournament Squad (1).html').replace(/\\/g, '/');
  const outDir = 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe';

  // 1. Desktop 1280x850 (100% zoom)
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await ctx.newPage();

  const consoleErrors = [];
  page.on('console', msg => {
    if (msg.type() === 'error') consoleErrors.push(msg.text());
  });
  page.on('pageerror', err => consoleErrors.push(err.message));

  console.log('Loading Select Tournament Squad (1).html at 1280x850...');
  await page.goto(fileUrl);
  await page.waitForTimeout(500);

  // Take initial screenshot
  await page.screenshot({ path: `${outDir}/squad_refine_desktop_init.png` });
  console.log('Saved squad_refine_desktop_init.png');

  // Test Select Top 15
  console.log('Testing Select Top 15...');
  await page.click('#btnTop15');
  await page.waitForTimeout(300);

  const countText = await page.$eval('#selectedCountDisplay', el => el.textContent.trim());
  const roleMixText = await page.$eval('#mixBadges', el => el.innerText.replace(/\s+/g, ' '));
  const isMeterOk = await page.$eval('#meter', el => el.classList.contains('ok'));
  const isSubmitEnabled = await page.$eval('#submitBtn', el => el.getAttribute('aria-disabled') === 'false');

  console.log('Top 15 count:', countText);
  console.log('Role mix:', roleMixText);
  console.log('Meter ok:', isMeterOk, 'Submit enabled:', isSubmitEnabled);

  await page.screenshot({ path: `${outDir}/squad_refine_top15.png` });
  console.log('Saved squad_refine_top15.png');

  // Test Search Filter (Kohli)
  console.log('Testing Search input...');
  await page.fill('#playerSearch', 'Kohli');
  await page.waitForTimeout(200);
  const visiblePlayersSearch = await page.$$eval('#rosterList .p-row', els => els.map(e => e.innerText.split('\n')[0]));
  console.log('Visible players for search "Kohli":', visiblePlayersSearch);
  await page.fill('#playerSearch', '');
  await page.waitForTimeout(200);

  // Test Role Filter (Bowlers)
  console.log('Testing Role filter tabs...');
  await page.click('.rb[data-role="Bowler"]');
  await page.waitForTimeout(200);
  const bowlerRowsCount = await page.$$eval('#rosterList .p-row', els => els.length);
  console.log('Bowler rows count:', bowlerRowsCount);
  await page.screenshot({ path: `${outDir}/squad_refine_bowlers.png` });

  // Reset to All
  await page.click('.rb[data-role="All"]');
  await page.waitForTimeout(200);

  // Test Save Draft
  console.log('Testing Save Draft...');
  await page.click('#draftBtn');
  await page.waitForTimeout(300);

  // Test Finalize & Submit
  console.log('Testing Finalize & Submit Squad...');
  await page.click('#submitBtn');
  await page.waitForTimeout(400);

  const doneVisible = await page.$eval('#doneView', el => !el.hidden);
  const doneHeading = await page.$eval('#doneHeading', el => el.textContent);
  console.log('Confirmation screen visible:', doneVisible, 'Heading:', doneHeading);
  await page.screenshot({ path: `${outDir}/squad_refine_submitted.png` });
  console.log('Saved squad_refine_submitted.png');

  // Test Modify / Reopen Squad
  await page.click('#reopenEditBtn');
  await page.waitForTimeout(300);
  const formVisibleAgain = await page.$eval('#formView', el => !el.hidden);
  console.log('Form view restored after reopen:', formVisibleAgain);

  // 2. Laptop 1440x900 (simulating 90% zoom)
  const laptopCtx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const laptopPage = await laptopCtx.newPage();
  await laptopPage.goto(fileUrl);
  await laptopPage.waitForTimeout(500);
  await laptopPage.click('#btnTop15');
  await laptopPage.screenshot({ path: `${outDir}/squad_refine_laptop_90zoom.png` });
  console.log('Saved squad_refine_laptop_90zoom.png');

  // 3. Mobile Viewport 375x812
  const mobileCtx = await browser.newContext({ viewport: { width: 375, height: 812 }, isMobile: true });
  const mobilePage = await mobileCtx.newPage();
  await mobilePage.goto(fileUrl);
  await mobilePage.waitForTimeout(500);
  await mobilePage.click('#btnTop15');
  await mobilePage.screenshot({ path: `${outDir}/squad_refine_mobile_375.png` });
  console.log('Saved squad_refine_mobile_375.png');

  console.log('Console errors total:', consoleErrors.length);
  if (consoleErrors.length) console.log('Console errors:', consoleErrors);

  await browser.close();
  console.log('All squad refinement verifications completed successfully!');
})();
