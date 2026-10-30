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
    await page.waitForTimeout(600);

    // Option A: Inside summary box
    // Let's inject CSS & HTML for Option A
    await page.evaluate(() => {
        const strip = document.getElementById('ss-role-mix-strip');
        strip.className = 'roles squad-select-roles';
        strip.innerHTML = `
            <div class="ro warn" style="--c:#b4ff2c"><i aria-hidden="true"></i><span>Keepers</span><b class="tnum">0</b></div>
            <div class="ro" style="--c:#6fd3ff"><i aria-hidden="true"></i><span>Batters</span><b class="tnum">0</b></div>
            <div class="ro" style="--c:#ffb84d"><i aria-hidden="true"></i><span>All-rounders</span><b class="tnum">0</b></div>
            <div class="ro" style="--c:#ff8fa3"><i aria-hidden="true"></i><span>Bowlers</span><b class="tnum">0</b></div>
        `;
    });

    await page.addStyleTag({
        content: `
            .squad-select-roles {
                display: grid !important;
                grid-template-columns: 1fr 1fr !important;
                gap: 8px !important;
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

    // Test at 90% zoom
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(300);

    const mOptA = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            hasScroll: side.scrollHeight > side.clientHeight,
            scrollHeight: side.scrollHeight,
            clientHeight: side.clientHeight
        };
    });
    console.log('Option A (Inside box) at 90% zoom:', mOptA);
    await page.screenshot({ path: 'scratch/shots/opt_a_inside_90.png' });

    // Option B: Separate section below summary box
    await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        let mixSection = document.getElementById('ss-mix-section');
        if (!mixSection) {
            mixSection = document.createElement('div');
            mixSection.id = 'ss-mix-section';
            mixSection.className = 'squad-mix-card';
            mixSection.innerHTML = `
                <div class="lbl" style="font-size:11.5px;letter-spacing:0.12em;text-transform:uppercase;color:#98a89d;font-weight:700;margin-bottom:8px;">Squad mix</div>
                <div class="roles squad-select-roles" id="ss-role-mix-strip">
                    <div class="ro warn" style="--c:#b4ff2c"><i aria-hidden="true"></i><span>Keepers</span><b class="tnum">0</b></div>
                    <div class="ro" style="--c:#6fd3ff"><i aria-hidden="true"></i><span>Batters</span><b class="tnum">0</b></div>
                    <div class="ro" style="--c:#ffb84d"><i aria-hidden="true"></i><span>All-rounders</span><b class="tnum">0</b></div>
                    <div class="ro" style="--c:#ff8fa3"><i aria-hidden="true"></i><span>Bowlers</span><b class="tnum">0</b></div>
                </div>
            `;
            sum.parentNode.insertBefore(mixSection, sum.nextSibling);
            // remove old strip from sum
            const oldStrip = sum.querySelector('.roles');
            if (oldStrip) oldStrip.remove();
        }
    });

    await page.addStyleTag({
        content: `
            .squad-mix-card {
                display: flex !important;
                flex-direction: column !important;
                gap: 8px !important;
            }
        `
    });
    await page.waitForTimeout(300);

    const mOptB = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            hasScroll: side.scrollHeight > side.clientHeight,
            scrollHeight: side.scrollHeight,
            clientHeight: side.clientHeight
        };
    });
    console.log('Option B (Separate section) at 90% zoom:', mOptB);
    await page.screenshot({ path: 'scratch/shots/opt_b_separate_90.png' });

    // Click Top 15 to test with populated numbers
    const top15Btn = await page.$('#ss-btn-top15');
    if (top15Btn) {
        await top15Btn.click();
        await page.waitForTimeout(400);
        await page.screenshot({ path: 'scratch/shots/opt_b_top15_90.png' });
    }

    await browser.close();
})();
