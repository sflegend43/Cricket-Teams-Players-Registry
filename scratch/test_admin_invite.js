const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true
  });
  const page = await browser.newPage();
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

  // Select team
  await page.selectOption('#invite-team-select', 'Bangladesh Cricket Team');
  await page.fill('#invite-email-input', 'bdmanager@test.com');
  await page.click('#invite-form button[type="submit"]');
  await page.waitForTimeout(1000);

  const resultBoxDisplay = await page.$eval('#invite-result-box', el => window.getComputedStyle(el).display);
  const inviteUrl = await page.$eval('#invite-url-output', el => el.value);
  console.log('Result box display:', resultBoxDisplay);
  console.log('Invite URL:', inviteUrl);

  const invitesTable = await page.$eval('#invitations-tbody', el => el.innerText);
  console.log('Invites table contains Bangladesh Cricket Team:', invitesTable.includes('Bangladesh Cricket Team'));

  // Also test tournaments tab
  await page.click('button:has-text("Tournaments")');
  await page.waitForTimeout(500);
  const seriesTable = await page.$eval('#series-tbody', el => el.innerText);
  console.log('Series table text preview:', seriesTable.substring(0, 100));

  await browser.close();
})();
