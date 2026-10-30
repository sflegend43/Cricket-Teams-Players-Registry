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

    // Apply the ultra-balanced, generous enlarged styling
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
                align-items: center !important;
            }
            .squad-select-crest {
                width: 68px !important;
                height: 68px !important;
                border-width: 2.5px !important;
            }
            .squad-select-crest img {
                width: 48px !important;
                height: 48px !important;
            }
            .squad-select-chip {
                padding: 5px 14px !important;
                font-size: 12px !important;
                margin-bottom: 6px !important;
            }
            .squad-select-hd-info h2 {
                font-size: 27px !important;
                margin: 2px 0 4px !important;
            }
            .squad-select-hd-info p {
                font-size: 14.5px !important;
                line-height: 1.4 !important;
            }
            .squad-summary-box {
                padding: 24px 24px !important;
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
                font-size: 54px !important;
                line-height: 1 !important;
            }
            .squad-count-pill .total-text {
                font-size: 17px !important;
                font-weight: 600 !important;
            }
            .squad-count-pill .min-note {
                font-size: 13.5px !important;
                padding: 4px 10px !important;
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
                height: 40px !important;
                padding: 0 10px !important;
                border-radius: 10px !important;
                font-size: 12.5px !important;
                font-weight: 600 !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                text-align: center !important;
            }
            .squad-meter {
                height: 11px !important;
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
                height: 40px !important;
                padding: 0 4px !important;
                border-radius: 11px !important;
                font-size: 12px !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                gap: 5px !important;
            }
            .squad-mix-pill b {
                font-size: 13.5px !important;
            }
            .squad-select-footer {
                gap: 14px !important;
                margin-top: auto !important;
                padding-top: 10px !important;
            }
            .squad-select-footer .footer-feedback {
                font-size: 13.5px !important;
                padding: 10px 14px !important;
                border-radius: 10px !important;
                background: rgba(15, 23, 18, 0.7) !important;
                border: 1px solid #1e2b22 !important;
                display: flex !important;
                align-items: center !important;
            }
            .squad-select-footer .footer-feedback.bad {
                background: rgba(255, 184, 77, 0.08) !important;
                border-color: rgba(255, 184, 77, 0.25) !important;
                color: #ffb84d !important;
            }
            .squad-select-footer .footer-feedback.good {
                background: rgba(180, 255, 44, 0.08) !important;
                border-color: rgba(180, 255, 44, 0.25) !important;
                color: #b4ff2c !important;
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
                height: 52px !important;
                font-size: 15px !important;
            }
        `
    });

    const stats = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const hd = document.querySelector('.squad-select-hd');
        const sum = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            text: p.textContent.trim().replace(/\s+/g, ' '),
            top: Math.round(p.getBoundingClientRect().top),
            width: Math.round(p.getBoundingClientRect().width * 10) / 10
        }));

        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            allPillsSameLine: pills.every(p => p.top === pills[0].top),
            hdHeight: hd.clientHeight,
            sumHeight: sum.clientHeight,
            ftHeight: ft.clientHeight,
            gapRemaining: side.clientHeight - (hd.clientHeight + sum.clientHeight + ft.clientHeight + 40),
            pills
        };
    });

    console.log('Stats:', JSON.stringify(stats, null, 2));

    const sideEl = await page.$('.squad-select-side');
    await sideEl.screenshot({ path: path.join(shotsDir, 'left_pane_final_balanced.png') });
    console.log('Saved left_pane_final_balanced.png');

    // Also take screenshot of entire modal
    const modalEl = await page.$('.squad-select-dialog');
    await modalEl.screenshot({ path: path.join(shotsDir, 'full_modal_final_balanced.png') });
    console.log('Saved full_modal_final_balanced.png');

    await browser.close();
})();
