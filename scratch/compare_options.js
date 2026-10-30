const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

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

    // Option A: Squad mix inside summary box with a nice section header
    await page.evaluate(() => {
        const strip = document.getElementById('ss-role-mix-strip');
        strip.outerHTML = `
            <div class="squad-mix-wrap" id="ss-role-mix-wrap">
                <div class="lbl">Squad mix</div>
                <div class="roles squad-select-roles" id="ss-role-mix-strip">
                    <div class="ro warn" style="--c:#b4ff2c"><i aria-hidden="true"></i><span>Keepers</span><b class="tnum">0</b></div>
                    <div class="ro" style="--c:#6fd3ff"><i aria-hidden="true"></i><span>Batters</span><b class="tnum">0</b></div>
                    <div class="ro" style="--c:#ffb84d"><i aria-hidden="true"></i><span>All-rounders</span><b class="tnum">0</b></div>
                    <div class="ro" style="--c:#ff8fa3"><i aria-hidden="true"></i><span>Bowlers</span><b class="tnum">0</b></div>
                </div>
            </div>
        `;
    });

    await page.addStyleTag({
        content: `
            .squad-mix-wrap {
                margin-top: 6px;
                display: flex;
                flex-direction: column;
                gap: 8px;
            }
            .squad-mix-wrap .lbl {
                font-size: 11px;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: .08em;
                color: #98a89d;
            }
            .squad-select-roles {
                display: grid !important;
                grid-template-columns: 1fr 1fr !important;
                gap: 7px !important;
                width: 100% !important;
            }
            .squad-select-roles .ro {
                display: flex !important;
                align-items: center !important;
                gap: 8px !important;
                padding: 9px 12px !important;
                border-radius: 11px !important;
                background: #0f1712 !important;
                border: 1px solid #1e2b22 !important;
                font-size: 13px !important;
                color: #f3f7f1 !important;
            }
            .squad-select-roles .ro i {
                width: 9px !important;
                height: 9px !important;
                border-radius: 3px !important;
                background: var(--c) !important;
                flex: none !important;
            }
            .squad-select-roles .ro b {
                margin-left: auto !important;
                font-weight: 700 !important;
                font-size: 13.5px !important;
                color: #fff !important;
            }
            .squad-select-roles .ro.warn {
                border-color: rgba(255, 184, 77, 0.5) !important;
                color: #ffb84d !important;
                background: rgba(255, 184, 77, 0.08) !important;
            }
            .squad-select-roles .ro.warn b {
                color: #ffb84d !important;
            }
        `
    });

    const sideEl = await page.$('.squad-select-side');
    await sideEl.screenshot({ path: 'scratch/shots/opt_a_inside_left_100.png' });

    // 90% zoom
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(200);
    await sideEl.screenshot({ path: 'scratch/shots/opt_a_inside_left_90.png' });

    // Option B: As its own section outside the summary box (matching series squad modal structure!)
    await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        const wrap = document.getElementById('ss-role-mix-wrap');
        if (wrap) wrap.remove();

        const mixCard = document.createElement('div');
        mixCard.id = 'ss-mix-card';
        mixCard.className = 'squad-mix-card';
        mixCard.innerHTML = `
            <div class="lbl">Squad mix</div>
            <div class="roles squad-select-roles" id="ss-role-mix-strip">
                <div class="ro warn" style="--c:#b4ff2c"><i aria-hidden="true"></i><span>Keepers</span><b class="tnum">0</b></div>
                <div class="ro" style="--c:#6fd3ff"><i aria-hidden="true"></i><span>Batters</span><b class="tnum">0</b></div>
                <div class="ro" style="--c:#ffb84d"><i aria-hidden="true"></i><span>All-rounders</span><b class="tnum">0</b></div>
                <div class="ro" style="--c:#ff8fa3"><i aria-hidden="true"></i><span>Bowlers</span><b class="tnum">0</b></div>
            </div>
        `;
        sum.parentNode.insertBefore(mixCard, sum.nextSibling);
    });

    await page.addStyleTag({
        content: `
            .squad-mix-card {
                display: flex;
                flex-direction: column;
                gap: 8px;
                padding: 14px 16px;
                background: linear-gradient(180deg, rgba(15, 23, 18, 0.7), rgba(11, 17, 13, 0.8));
                border: 1px solid #1e2b22;
                border-radius: 16px;
            }
            .squad-mix-card .lbl {
                font-size: 11px;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: .08em;
                color: #98a89d;
            }
        `
    });

    await page.waitForTimeout(200);
    await sideEl.screenshot({ path: 'scratch/shots/opt_b_card_left_90.png' });

    // 100% zoom
    await page.evaluate(() => { document.body.style.zoom = '1.0'; });
    await page.waitForTimeout(200);
    await sideEl.screenshot({ path: 'scratch/shots/opt_b_card_left_100.png' });

    await browser.close();
})();
