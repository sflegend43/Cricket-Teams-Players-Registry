const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
  const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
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
  await page.waitForTimeout(500);

  const headBox = await page.$eval('.head', el => {
    const r = el.getBoundingClientRect();
    const style = window.getComputedStyle(el);
    return { left: r.left, top: r.top, width: r.width, textAlign: style.textAlign, margin: style.margin, padding: style.padding };
  });
  const h1Box = await page.$eval('.head h1', el => {
    const r = el.getBoundingClientRect();
    const style = window.getComputedStyle(el);
    return { left: r.left, top: r.top, width: r.width, textAlign: style.textAlign, margin: style.margin, padding: style.padding };
  });
  const barBox = await page.$eval('.cr-bar', el => {
    const r = el.getBoundingClientRect();
    return { left: r.left, width: r.width };
  });
  const pageBox = await page.$eval('.page-container', el => {
    const r = el.getBoundingClientRect();
    const style = window.getComputedStyle(el);
    return { left: r.left, width: r.width, padding: style.padding, margin: style.margin };
  });
  console.log('MEASUREMENTS:', JSON.stringify({ headBox, h1Box, barBox, pageBox }, null, 2));

  // Also let's check other pages like series.html for comparison
  await page.goto('http://127.0.0.1:5001/series.html');
  await page.waitForTimeout(500);
  const seriesHeadBox = await page.$eval('.head, .series-hero-head, .page-head', el => {
    const r = el.getBoundingClientRect();
    return { left: r.left, width: r.width };
  }).catch(() => null);
  const seriesPageBox = await page.$eval('.page, .page-container, main', el => {
    const r = el.getBoundingClientRect();
    return { left: r.left, width: r.width };
  }).catch(() => null);
  console.log('SERIES PAGE:', JSON.stringify({ seriesHeadBox, seriesPageBox }, null, 2));

  await browser.close();
})();
