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

    // Apply the upgraded layout
    await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        const oldStrip = document.getElementById('ss-role-mix-strip');
        if (oldStrip) oldStrip.remove();

        const wrap = document.createElement('div');
        wrap.className = 'squad-mix-wrap';
        wrap.id = 'ss-squad-mix-card';
        wrap.innerHTML = `
            <div class="lbl">Squad mix</div>
            <div class="roles" id="ss-role-mix-strip" aria-label="Role mix">
                <div class="ro warn" style="--c:#b4ff2c">
                    <i aria-hidden="true"></i><span>Keepers</span><b class="tnum">0</b>
                </div>
                <div class="ro" style="--c:#6fd3ff">
                    <i aria-hidden="true"></i><span>Batters</span><b class="tnum">0</b>
                </div>
                <div class="ro" style="--c:#ffb84d">
                    <i aria-hidden="true"></i><span>All-rounders</span><b class="tnum">0</b>
                </div>
                <div class="ro" style="--c:#ff8fa3">
                    <i aria-hidden="true"></i><span>Bowlers</span><b class="tnum">0</b>
                </div>
            </div>
        `;
        sum.parentNode.insertBefore(wrap, sum.nextSibling);
    });

    await page.addStyleTag({
        content: `
            .squad-mix-wrap {
                display: flex;
                flex-direction: column;
                gap: 8px;
                padding: 14px 16px;
                border-radius: 16px;
                border: 1px solid #1e2b22;
                background: rgba(8, 13, 10, 0.85);
            }
            .squad-mix-wrap .lbl {
                font-size: 11.5px;
                letter-spacing: 0.12em;
                text-transform: uppercase;
                color: #98a89d;
                font-weight: 700;
            }
            .roles {
                display: grid !important;
                grid-template-columns: 1fr 1fr !important;
                gap: 6px !important;
                width: 100% !important;
            }
            .ro {
                display: flex !important;
                align-items: center !important;
                gap: 8px !important;
                padding: 8px 10px !important;
                border-radius: 11px !important;
                background: #0f1712 !important;
                border: 1px solid #1e2b22 !important;
                font-size: 13px !important;
                color: #f3f7f1 !important;
                min-width: 0 !important;
            }
            .ro i {
                width: 9px !important;
                height: 9px !important;
                border-radius: 3px !important;
                background: var(--c) !important;
                flex: none !important;
            }
            .ro span {
                white-space: nowrap !important;
                overflow: hidden !important;
                text-overflow: ellipsis !important;
            }
            .ro b {
                margin-left: auto !important;
                font-weight: 700 !important;
            }
            .ro.warn {
                border-color: rgba(255, 184, 77, 0.5) !important;
                color: #ffb84d !important;
                background: rgba(255, 184, 77, 0.08) !important;
            }
            .ro.warn b {
                color: #ffb84d !important;
            }
        `
    });

    // Check multiple zoom levels
    const zooms = ['1.0', '0.9', '0.8', '1.1', '1.25'];
    for (const z of zooms) {
        await page.evaluate((zoomVal) => {
            document.body.style.zoom = zoomVal;
        }, z);
        await page.waitForTimeout(200);

        const res = await page.evaluate(() => {
            const side = document.querySelector('.squad-select-side');
            return {
                clientHeight: side.clientHeight,
                scrollHeight: side.scrollHeight,
                hasScroll: side.scrollHeight > side.clientHeight
            };
        });
        console.log(`Zoom ${z}:`, res);
    }

    // Reset to 0.9 for screenshot
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(200);

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const modalEl = await page.$('.squad-select-dialog');
    await modalEl.screenshot({ path: path.join(shotsDir, 'squad_select_upgraded_mix_90.png') });
    console.log('Saved squad_select_upgraded_mix_90.png');

    // Also take 1.0 screenshot
    await page.evaluate(() => { document.body.style.zoom = '1.0'; });
    await page.waitForTimeout(200);
    await modalEl.screenshot({ path: path.join(shotsDir, 'squad_select_upgraded_mix_100.png') });
    console.log('Saved squad_select_upgraded_mix_100.png');

    await browser.close();
})();
