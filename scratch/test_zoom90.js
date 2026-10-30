const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });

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

    // Test with 90% zoom simulation
    await page.evaluate(() => {
        document.body.style.zoom = '0.9';
    });

    await page.addStyleTag({
        content: `
            .squad-select-side {
                display: flex !important;
                flex-direction: column !important;
                gap: 14px !important;
                overflow: hidden !important;
                height: 100% !important;
            }
            .squad-select-hd {
                gap: 14px !important;
                padding-right: 40px !important;
                align-items: center !important;
            }
            .squad-select-crest {
                width: 58px !important;
                height: 58px !important;
                border-width: 2px !important;
            }
            .squad-select-crest img {
                width: 40px !important;
                height: 40px !important;
            }
            .squad-select-chip {
                padding: 4px 12px !important;
                font-size: 11.5px !important;
                margin-bottom: 4px !important;
            }
            .squad-select-hd-info h2 {
                font-size: 23px !important;
                margin: 2px 0 3px !important;
            }
            .squad-select-hd-info p {
                font-size: 13.5px !important;
                line-height: 1.35 !important;
            }
            .squad-select-x {
                width: 36px !important;
                height: 36px !important;
            }
            .squad-summary-box {
                padding: 16px 18px !important;
                gap: 14px !important;
                border-radius: 16px !important;
            }
            .squad-summary-box .sum-top-row {
                display: flex !important;
                flex-direction: column !important;
                align-items: stretch !important;
                gap: 12px !important;
            }
            .squad-count-pill {
                display: flex !important;
                align-items: baseline !important;
                gap: 8px !important;
            }
            .squad-count-pill .highlight-count {
                font-size: 40px !important;
                line-height: 1 !important;
            }
            .squad-count-pill .total-text {
                font-size: 15px !important;
                font-weight: 600 !important;
            }
            .squad-count-pill .min-note {
                font-size: 12.5px !important;
                padding: 2px 8px !important;
                border-radius: 5px !important;
                background: rgba(255, 255, 255, 0.06) !important;
                margin-left: 6px !important;
            }
            .squad-quick-actions {
                display: flex !important;
                gap: 6px !important;
                width: 100% !important;
            }
            .btn-pill-action {
                flex: 1 !important;
                height: 34px !important;
                padding: 0 8px !important;
                border-radius: 9px !important;
                font-size: 12px !important;
                font-weight: 600 !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                text-align: center !important;
            }
            .squad-meter {
                height: 8px !important;
                border-radius: 5px !important;
            }
            .squad-meter-labels {
                font-size: 12.5px !important;
                margin-top: 5px !important;
            }
            .squad-mix-strip {
                display: grid !important;
                grid-template-columns: repeat(4, 1fr) !important;
                gap: 5px !important;
            }
            .squad-mix-pill {
                height: 34px !important;
                padding: 0 2px !important;
                border-radius: 999px !important;
                font-size: 11px !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                gap: 3px !important;
                white-space: nowrap !important;
                letter-spacing: -0.015em !important;
            }
            .squad-mix-pill b {
                font-size: 12.5px !important;
            }
            .squad-select-footer {
                gap: 10px !important;
                margin-top: auto !important;
                padding-top: 4px !important;
            }
            .squad-select-footer .footer-feedback {
                font-size: 13px !important;
                padding: 8px 12px !important;
                border-radius: 9px !important;
                min-height: 18px !important;
            }
            .squad-select-footer .footer-buttons {
                gap: 10px !important;
            }
            .squad-select-footer .btn-action {
                height: 42px !important;
                font-size: 13.5px !important;
                border-radius: 11px !important;
            }
            .squad-select-footer .btn-action.primary.go {
                height: 45px !important;
                font-size: 14px !important;
            }
        `
    });

    const stats = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            text: p.textContent.trim().replace(/\s+/g, ' '),
            top: Math.round(p.getBoundingClientRect().top),
            width: Math.round(p.getBoundingClientRect().width * 10) / 10,
            overflow: p.scrollWidth > p.clientWidth
        }));

        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            allPillsSameLine: pills.every(p => p.top === pills[0].top),
            pills
        };
    });

    console.log('Stats at 90% zoom:', JSON.stringify(stats, null, 2));

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const sideEl = await page.$('.squad-select-side');
    await sideEl.screenshot({ path: path.join(shotsDir, 'zoom90_left_pane.png') });
    console.log('Saved zoom90_left_pane.png');

    await browser.close();
})();
