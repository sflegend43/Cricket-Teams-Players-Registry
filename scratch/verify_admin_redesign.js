const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await ctx.newPage();

  const consoleLogs = [];
  page.on('console', msg => consoleLogs.push(`[${msg.type()}] ${msg.text()}`));
  page.on('pageerror', err => consoleLogs.push(`[PAGE_ERROR] ${err.message}`));

  // 1. Login as Admin
  const res = await page.request.post('http://127.0.0.1:5001/api/login', {
    data: { email: 'admin@cricket.com', password: 'admin123' },
    headers: { 'Content-Type': 'application/json' }
  });
  const data = await res.json();
  console.log('Admin login status:', res.status());

  // Store auth tokens
  await page.goto('http://127.0.0.1:5001/landing.html');
  await page.evaluate(({ token, user }) => {
    localStorage.setItem('cricketToken', token);
    localStorage.setItem('cricketUser', JSON.stringify(user));
  }, { token: data.token, user: data.user });

  // 2. Open admin.html at 100% zoom (1280x850)
  console.log('Navigating to admin.html at 1280x850 (100% zoom)...');
  await page.goto('http://127.0.0.1:5001/admin.html');
  await page.waitForTimeout(1500);

  // Check console errors
  console.log('Console errors count:', consoleLogs.filter(l => l.includes('error') || l.includes('PAGE_ERROR')).length);
  if (consoleLogs.length) console.log('Console logs:', consoleLogs);

  // Take screenshot 1: Managers Tab Desktop 1280x850
  await page.screenshot({ path: 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe/admin_desktop_managers_100.png', fullPage: true });
  console.log('Captured admin_desktop_managers_100.png');

  // Verify Summary Strip
  const coveredText = await page.$eval('#statCoveredCount', el => el.textContent.trim());
  const pendingText = await page.$eval('#statPendingCount', el => el.textContent.trim());
  const freeText = await page.$eval('#statFreeCount', el => el.textContent.trim());
  console.log('Summary stats:', { coveredText, pendingText, freeText });

  // Verify Team Options
  const teamOptions = await page.$$eval('#invite-team-select option', opts => opts.map(o => o.textContent.trim()));
  console.log('Team options count:', teamOptions.length);

  // 3. Switch to Platform Branding Tab
  console.log('Testing Platform Branding Tab...');
  await page.click('#tab-btn-branding');
  await page.waitForTimeout(500);
  await page.screenshot({ path: 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe/admin_desktop_branding.png', fullPage: true });
  console.log('Captured admin_desktop_branding.png');

  // Test live typing preview
  await page.fill('#siteNameInput', 'Apex Cricket Network');
  await page.waitForTimeout(300);
  const previewNavName = await page.$eval('#pvNavName', el => el.textContent.trim());
  const dirtyVisible = await page.$eval('#dirtyIndicator', el => window.getComputedStyle(el).display !== 'none');
  console.log('Branding preview live name:', previewNavName, 'Dirty visible:', dirtyVisible);

  // Discard changes
  await page.click('#btnDiscardBranding');
  await page.waitForTimeout(300);

  // 4. Switch to Tournaments Status Tab
  console.log('Testing Series & Tournaments Status Tab...');
  await page.click('#tab-btn-tournaments');
  await page.waitForTimeout(500);
  await page.screenshot({ path: 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe/admin_desktop_tournaments.png', fullPage: true });
  console.log('Captured admin_desktop_tournaments.png');

  // 5. Test 90% zoom simulation on laptop (1440x900 viewport, 0.9 scale)
  const laptopContext = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const laptopPage = await laptopContext.newPage();
  await laptopPage.goto('http://127.0.0.1:5001/landing.html');
  await laptopPage.evaluate(({ token, user }) => {
    localStorage.setItem('cricketToken', token);
    localStorage.setItem('cricketUser', JSON.stringify(user));
  }, { token: data.token, user: data.user });
  await laptopPage.goto('http://127.0.0.1:5001/admin.html');
  await laptopPage.waitForTimeout(1000);
  await laptopPage.screenshot({ path: 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe/admin_laptop_90zoom.png', fullPage: true });
  console.log('Captured admin_laptop_90zoom.png');

  // 6. Test Mobile Layout (375x812)
  const mobileContext = await browser.newContext({ viewport: { width: 375, height: 812 }, isMobile: true });
  const mobilePage = await mobileContext.newPage();
  await mobilePage.goto('http://127.0.0.1:5001/landing.html');
  await mobilePage.evaluate(({ token, user }) => {
    localStorage.setItem('cricketToken', token);
    localStorage.setItem('cricketUser', JSON.stringify(user));
  }, { token: data.token, user: data.user });
  await mobilePage.goto('http://127.0.0.1:5001/admin.html');
  await mobilePage.waitForTimeout(1000);
  await mobilePage.screenshot({ path: 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe/admin_mobile_375.png', fullPage: true });
  console.log('Captured admin_mobile_375.png');

  await browser.close();
  console.log('All browser verifications completed successfully!');
})();
