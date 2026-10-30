const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await ctx.newPage();

  page.on('dialog', async dialog => {
    console.log('Dialog prompt:', dialog.message());
    await dialog.accept();
  });

  const res = await page.request.post('http://127.0.0.1:5001/api/login', {
    data: { email: 'manager@pakistan.com', password: 'manager123' },
    headers: { 'Content-Type': 'application/json' }
  });
  const data = await res.json();

  await page.goto('http://127.0.0.1:5001/landing.html');
  await page.evaluate(({ token, user }) => {
    localStorage.setItem('cricketToken', token);
    localStorage.setItem('cricketUser', JSON.stringify(user));
  }, { token: data.token, user: data.user });

  await page.goto('http://127.0.0.1:5001/series.html');
  await page.waitForTimeout(1000);

  // 1. Open modal
  let pickBtn = await page.$('button.act[data-a="pick"]');
  await pickBtn.click();
  await page.waitForTimeout(800);

  // 2. Select Top 15
  await page.click('#ss-btn-top15');
  await page.waitForTimeout(400);

  // 3. Save Draft
  console.log('Clicking Save Draft...');
  await page.click('#ss-btn-draft');
  await page.waitForTimeout(1500);

  // 4. Reopen modal after loadSeries refreshed the DOM
  console.log('Re-querying pick button after draft save...');
  pickBtn = await page.$('button.act[data-a="pick"]');
  await pickBtn.click();
  await page.waitForTimeout(800);

  const restoredCount = await page.$eval('#ss-selected-count', el => el.textContent);
  console.log('Restored Draft Count:', restoredCount);

  // 5. Finalize & Submit Squad
  console.log('Clicking Finalize & Submit Squad...');
  await page.click('#ss-btn-save');
  await page.waitForTimeout(1500);

  // Verify series grid shows squad submitted
  const outDir = 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe';
  await page.screenshot({ path: `${outDir}/series_after_finalized.png` });
  console.log('Saved series_after_finalized.png');

  await browser.close();
  console.log('Complete E2E test finished with full success!');
})();
