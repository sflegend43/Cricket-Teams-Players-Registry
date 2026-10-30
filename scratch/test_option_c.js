const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

    const loginRes = await page.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'manager@pakistan.com', password: 'manager123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();

    await page.goto('http://127.0.0.1:5001/landing.html');
    await page.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await page.goto('http://127.0.0.1:5001/series.html');
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 5000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active');
    await page.waitForTimeout(400);

    // Option C: direct child of side with .lbl and .roles (identical to series squad view!)
    await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        const oldStrip = document.getElementById('ss-role-mix-strip');
        if (oldStrip) oldStrip.remove();

        const wrap = document.createElement('div');
        wrap.id = 'ss-mix-wrap';
        wrap.style.marginTop = '6px';
        wrap.innerHTML = `
            <div class="lbl" style="font-size:11.5px;letter-spacing:0.12em;text-transform:uppercase;color:#98a89d;font-weight:700;margin-bottom:8px;">Squad mix</div>
            <div class="roles" id="ss-role-mix-strip" style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
                <div class="ro warn" style="--c:#b4ff2c;display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:11px;background:#0f1712;border:1px solid #1e2b22;font-size:13px;color:#ffb84d;border-color:rgba(255,184,77,0.5);">
                    <i style="width:9px;height:9px;border-radius:3px;background:#b4ff2c;flex:none;"></i>
                    <span>Keepers</span>
                    <b class="tnum" style="margin-left:auto;font-weight:700;">0</b>
                </div>
                <div class="ro" style="--c:#6fd3ff;display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:11px;background:#0f1712;border:1px solid #1e2b22;font-size:13px;color:#f3f7f1;">
                    <i style="width:9px;height:9px;border-radius:3px;background:#6fd3ff;flex:none;"></i>
                    <span>Batters</span>
                    <b class="tnum" style="margin-left:auto;font-weight:700;">0</b>
                </div>
                <div class="ro" style="--c:#ffb84d;display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:11px;background:#0f1712;border:1px solid #1e2b22;font-size:13px;color:#f3f7f1;">
                    <i style="width:9px;height:9px;border-radius:3px;background:#ffb84d;flex:none;"></i>
                    <span>All-rounders</span>
                    <b class="tnum" style="margin-left:auto;font-weight:700;">0</b>
                </div>
                <div class="ro" style="--c:#ff8fa3;display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:11px;background:#0f1712;border:1px solid #1e2b22;font-size:13px;color:#f3f7f1;">
                    <i style="width:9px;height:9px;border-radius:3px;background:#ff8fa3;flex:none;"></i>
                    <span>Bowlers</span>
                    <b class="tnum" style="margin-left:auto;font-weight:700;">0</b>
                </div>
            </div>
        `;
        sum.parentNode.insertBefore(wrap, sum.nextSibling);
    });

    const sideEl = await page.$('.squad-select-side');
    await sideEl.screenshot({ path: 'scratch/shots/opt_c_direct_100.png' });

    // 90% zoom
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(200);
    await sideEl.screenshot({ path: 'scratch/shots/opt_c_direct_90.png' });

    // Also check scroll
    const scrollInfo = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            hasScroll: side.scrollHeight > side.clientHeight,
            scrollHeight: side.scrollHeight,
            clientHeight: side.clientHeight
        };
    });
    console.log('Option C (Direct child) at 90% zoom:', scrollInfo);

    await browser.close();
})();
