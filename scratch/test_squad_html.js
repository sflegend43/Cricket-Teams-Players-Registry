const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const fileUrl = 'file:///' + path.resolve('Player select/Select Tournament Squad.html').replace(/\\/g, '/');

  // Desktop 1280x850
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await ctx.newPage();
  await page.goto(fileUrl);
  await page.waitForTimeout(500);

  // Take initial desktop screenshot
  const outDir = 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe';
  await page.screenshot({ path: `${outDir}/squad_select_desktop.png` });
  console.log('Saved squad_select_desktop.png');

  // Test Select Top 15
  await page.click('#btnTop15');
  await page.waitForTimeout(300);
  await page.screenshot({ path: `${outDir}/squad_select_top15.png` });
  console.log('Saved squad_select_top15.png');

  // Test Filter by Bowler
  const bowlerBtn = await page.$('.chip-role[data-role="Bowler"]');
  if (bowlerBtn) await bowlerBtn.click();
  await page.waitForTimeout(300);
  await page.screenshot({ path: `${outDir}/squad_select_bowler_filter.png` });
  console.log('Saved squad_select_bowler_filter.png');

  // Mobile 375x812
  const mCtx = await browser.newContext({ viewport: { width: 375, height: 812 }, isMobile: true });
  const mPage = await mCtx.newPage();
  await mPage.goto(fileUrl);
  await mPage.waitForTimeout(500);
  await mPage.click('#btnTop15');
  await mPage.screenshot({ path: `${outDir}/squad_select_mobile.png` });
  console.log('Saved squad_select_mobile.png');

  await browser.close();
  console.log('All tests & screenshots completed successfully!');
})();
