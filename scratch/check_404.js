const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });

  const ctx = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await ctx.newPage();

  page.on('response', res => {
    if (res.status() >= 400) {
      console.log(`[HTTP ${res.status()}] ${res.url()}`);
    }
  });

  // Login
  const res = await page.request.post('http://127.0.0.1:5001/api/login', {
    data: { email: 'admin@cricket.com', password: 'admin123' },
    headers: { 'Content-Type': 'application/json' }
  });
  const data = await res.json();

  await page.goto('http://127.0.0.1:5001/landing.html');
  await page.evaluate(({ token, user }) => {
    localStorage.setItem('cricketToken', token);
    localStorage.setItem('cricketUser', JSON.stringify(user));
  }, { token: data.token, user: data.user });

  await page.goto('http://127.0.0.1:5001/admin.html');
  await page.waitForTimeout(1000);

  await browser.close();
})();
