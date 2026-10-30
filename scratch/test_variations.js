const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');

    const page = await browser.newPage({ viewport: { width: 1280, height: 850 } });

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
    const pickBtn = await page.waitForSelector('button.act[data-a="pick"]', { timeout: 8000 });
    await pickBtn.click();
    await page.waitForSelector('#squadSelectModal.active', { timeout: 5000 });
    await page.waitForTimeout(600);

    // Variation A: Scale up existing cards and use generous vertical distribution
    await page.addStyleTag({
        content: `
            .squad-select-side {
                display: flex !important;
                flex-direction: column !important;
                gap: 20px !important;
                overflow: hidden !important;
                height: 100% !important;
            }
            .squad-select-hd {
                gap: 16px !important;
                padding-right: 44px !important;
            }
            .squad-select-crest {
                width: 66px !important;
                height: 66px !important;
                border-width: 2.5px !important;
            }
            .squad-select-crest img {
                width: 46px !important;
                height: 46px !important;
            }
            .squad-select-chip {
                padding: 6px 14px !important;
                font-size: 12px !important;
                margin-bottom: 8px !important;
            }
            .squad-select-hd-info h2 {
                font-size: 27px !important;
                margin: 2px 0 6px !important;
            }
            .squad-select-hd-info p {
                font-size: 14.5px !important;
                line-height: 1.4 !important;
            }
            .squad-summary-box {
                padding: 22px 24px !important;
                gap: 18px !important;
                border-radius: 20px !important;
            }
            .squad-summary-box .sum-top-row {
                display: flex !important;
                flex-direction: column !important;
                align-items: stretch !important;
                gap: 16px !important;
            }
            .squad-count-pill {
                display: flex !important;
                align-items: baseline !important;
                gap: 10px !important;
            }
            .squad-count-pill .highlight-count {
                font-size: 50px !important;
                line-height: 1 !important;
            }
            .squad-count-pill .total-text {
                font-size: 16px !important;
                font-weight: 600 !important;
            }
            .squad-count-pill .min-note {
                font-size: 13.5px !important;
                padding: 3px 10px !important;
                border-radius: 6px !important;
                background: rgba(255, 255, 255, 0.06) !important;
                margin-left: 10px !important;
            }
            .squad-quick-actions {
                display: flex !important;
                gap: 8px !important;
                width: 100% !important;
            }
            .btn-pill-action {
                flex: 1 !important;
                height: 38px !important;
                padding: 0 10px !important;
                border-radius: 10px !important;
                font-size: 12.5px !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                text-align: center !important;
            }
            .squad-meter {
                height: 10px !important;
                border-radius: 6px !important;
            }
            .squad-meter-labels {
                font-size: 13.5px !important;
                margin-top: 8px !important;
            }
            .squad-mix-strip {
                display: grid !important;
                grid-template-columns: repeat(4, 1fr) !important;
                gap: 6px !important;
            }
            .squad-mix-pill {
                height: 38px !important;
                padding: 0 4px !important;
                border-radius: 10px !important;
                font-size: 12px !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                gap: 5px !important;
            }
            .squad-mix-pill b {
                font-size: 13px !important;
            }
            .squad-select-footer {
                gap: 14px !important;
                margin-top: auto !important;
                padding-top: 10px !important;
            }
            .squad-select-footer .footer-feedback {
                font-size: 14px !important;
                min-height: 22px !important;
            }
            .squad-select-footer .footer-buttons {
                gap: 12px !important;
            }
            .squad-select-footer .btn-action {
                height: 48px !important;
                font-size: 14.5px !important;
                border-radius: 13px !important;
            }
            .squad-select-footer .btn-action.primary.go {
                height: 50px !important;
                font-size: 15px !important;
            }
        `
    });

    await page.screenshot({ path: path.join(shotsDir, 'variation_a_enlarged.png') });
    console.log('Saved variation_a_enlarged.png');

    // Now test Variation B with criteria card
    await page.evaluate(() => {
        const sum = document.querySelector('.squad-summary-box');
        const guide = document.createElement('div');
        guide.id = 'ss-guide-card';
        guide.className = 'squad-guide-card';
        guide.innerHTML = `
            <div class="squad-guide-hd">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                <span>TOURNAMENT SQUAD REQUIREMENTS</span>
            </div>
            <div class="squad-guide-grid">
                <div class="guide-item">
                    <span class="lbl">Squad Size</span>
                    <span class="val">11 – 25 Players</span>
                </div>
                <div class="guide-item">
                    <span class="lbl">Wicketkeeper</span>
                    <span class="val">Min 1 Required</span>
                </div>
                <div class="guide-item">
                    <span class="lbl">Recommended</span>
                    <span class="val">Top 15 Balanced</span>
                </div>
                <div class="guide-item">
                    <span class="lbl">Submission</span>
                    <span class="val">Locks Series Squad</span>
                </div>
            </div>
        `;
        sum.after(guide);
    });

    await page.addStyleTag({
        content: `
            .squad-guide-card {
                padding: 16px 20px;
                border-radius: 18px;
                border: 1px solid #1e2b22;
                background: rgba(8, 13, 10, 0.6);
                display: flex;
                flex-direction: column;
                gap: 12px;
            }
            .squad-guide-hd {
                display: flex;
                align-items: center;
                gap: 8px;
                font-size: 11.5px;
                font-weight: 700;
                letter-spacing: 0.08em;
                color: #98a89d;
                text-transform: uppercase;
            }
            .squad-guide-hd svg {
                width: 15px;
                height: 15px;
                color: #b4ff2c;
                flex: none;
            }
            .squad-guide-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 10px 14px;
            }
            .guide-item {
                display: flex;
                flex-direction: column;
                gap: 2px;
            }
            .guide-item .lbl {
                font-size: 11.5px;
                color: #728277;
                font-weight: 500;
            }
            .guide-item .val {
                font-size: 13px;
                font-weight: 600;
                color: #e2ebe4;
            }
        `
    });

    await page.screenshot({ path: path.join(shotsDir, 'variation_b_with_guide.png') });
    console.log('Saved variation_b_with_guide.png');

    const statsB = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        return {
            clientHeight: side.clientHeight,
            scrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });
    console.log('Stats B:', statsB);

    await browser.close();
})();
