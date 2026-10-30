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

  // 1. API Login as Admin
  const res = await page.request.post('http://127.0.0.1:5001/api/login', {
    data: { email: 'admin@cricket.com', password: 'admin123' },
    headers: { 'Content-Type': 'application/json' }
  });
  const data = await res.json();
  console.log('Admin login status:', res.status(), data.user?.role);

  // Set auth in localStorage
  await page.goto('http://127.0.0.1:5001/landing.html');
  await page.evaluate(({ token, user }) => {
    localStorage.setItem('cricketToken', token);
    localStorage.setItem('cricketUser', JSON.stringify(user));
  }, { token: data.token, user: data.user });

  // 2. Go to admin.html
  console.log('Navigating to admin.html...');
  await page.goto('http://127.0.0.1:5001/admin.html');
  await page.waitForTimeout(1500);

  console.log('--- CONSOLE LOGS ---');
  consoleLogs.forEach(l => console.log(l));

  const selectOptions = await page.$$eval('#invite-team-select option', opts => opts.map(o => o.value + ' | ' + o.textContent.trim()));
  console.log('--- SELECT OPTIONS ---', selectOptions);

  await browser.close();
})();
