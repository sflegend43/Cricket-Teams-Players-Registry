const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await ctx.newPage();

  const res = await page.request.post('http://127.0.0.1:5001/api/login', {
    data: { email: 'manager@pakistan.com', password: 'manager123' },
    headers: { 'Content-Type': 'application/json' }
  });
  console.log('Status:', res.status());
  const data = await res.json();
  console.log('Response body:', data);

  if (data.token) {
    await page.goto('http://127.0.0.1:5001/landing.html');
    await page.evaluate(({ token, user }) => {
      localStorage.setItem('cricketToken', token);
      localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: data.token, user: data.user });

    await page.goto('http://127.0.0.1:5001/series.html');
    await page.waitForTimeout(1500);

    const pickBtn = await page.$('button.act[data-a="pick"]');
    if (pickBtn) {
      console.log('Found pick button, clicking...');
      await pickBtn.click();
      await page.waitForTimeout(1000);

      const outDir = 'C:/Users/E-TIME/.gemini/antigravity/brain/c195f38b-3237-4e46-96a7-f3838fed66fe';
      await page.screenshot({ path: `${outDir}/in_app_squad_select_modal.png` });
      console.log('Saved in_app_squad_select_modal.png');

      const top15 = await page.$('#ss-btn-top15');
      if (top15) {
        await top15.click();
        await page.waitForTimeout(500);
        await page.screenshot({ path: `${outDir}/in_app_squad_select_top15.png` });
        console.log('Saved in_app_squad_select_top15.png');
      }
    } else {
      console.log('No pick button found');
    }
  }

  await browser.close();
})();
