const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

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

    // Variation A styling
    await page.addStyleTag({
        content: `
            .squad-select-side {
                display: flex !important;
                flex-direction: column !important;
                gap: 16px !important;
                overflow: hidden !important;
                height: 100% !important;
            }
            .squad-select-hd {
                gap: 16px !important;
                padding-right: 44px !important;
            }
            .squad-select-crest {
                width: 64px !important;
                height: 64px !important;
                border-width: 2px !important;
            }
            .squad-select-crest img {
                width: 44px !important;
                height: 44px !important;
            }
            .squad-select-chip {
                padding: 5px 14px !important;
                font-size: 12px !important;
                margin-bottom: 6px !important;
            }
            .squad-select-hd-info h2 {
                font-size: 26px !important;
                margin: 2px 0 4px !important;
            }
            .squad-select-hd-info p {
                font-size: 14px !important;
                line-height: 1.4 !important;
            }
            .squad-summary-box {
                padding: 20px 22px !important;
                gap: 16px !important;
                border-radius: 18px !important;
            }
            .squad-summary-box .sum-top-row {
                display: flex !important;
                flex-direction: column !important;
                align-items: stretch !important;
                gap: 14px !important;
            }
            .squad-count-pill {
                display: flex !important;
                align-items: baseline !important;
                gap: 10px !important;
            }
            .squad-count-pill .highlight-count {
                font-size: 46px !important;
                line-height: 1 !important;
            }
            .squad-count-pill .total-text {
                font-size: 16px !important;
                font-weight: 600 !important;
            }
            .squad-count-pill .min-note {
                font-size: 13px !important;
                padding: 3px 10px !important;
                border-radius: 6px !important;
                background: rgba(255, 255, 255, 0.06) !important;
                margin-left: 8px !important;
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
                font-size: 12px !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                text-align: center !important;
            }
            .squad-meter {
                height: 9px !important;
                border-radius: 6px !important;
            }
            .squad-meter-labels {
                font-size: 13px !important;
                margin-top: 6px !important;
            }
            .squad-mix-strip {
                display: grid !important;
                grid-template-columns: repeat(4, 1fr) !important;
                gap: 6px !important;
            }
            .squad-mix-pill {
                height: 38px !important;
                padding: 0 2px !important;
                border-radius: 10px !important;
                font-size: 11.5px !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                gap: 4px !important;
            }
            .squad-mix-pill b {
                font-size: 12.5px !important;
            }
            .squad-select-footer {
                gap: 12px !important;
                margin-top: auto !important;
                padding-top: 6px !important;
            }
            .squad-select-footer .footer-feedback {
                font-size: 14px !important;
                min-height: 20px !important;
            }
            .squad-select-footer .footer-buttons {
                gap: 10px !important;
            }
            .squad-select-footer .btn-action {
                height: 46px !important;
                font-size: 14px !important;
                border-radius: 12px !important;
            }
            .squad-select-footer .btn-action.primary.go {
                height: 48px !important;
                font-size: 14.5px !important;
            }
        `
    });

    const statsA = await page.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const hd = document.querySelector('.squad-select-hd');
        const sum = document.querySelector('.squad-summary-box');
        const ft = document.querySelector('.squad-select-footer');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            top: Math.round(p.getBoundingClientRect().top),
            width: Math.round(p.getBoundingClientRect().width * 10) / 10
        }));

        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hdHeight: hd.clientHeight,
            sumHeight: sum.clientHeight,
            ftHeight: ft.clientHeight,
            contentTotal: hd.clientHeight + sum.clientHeight + ft.clientHeight,
            remainingSpace: side.clientHeight - (hd.clientHeight + sum.clientHeight + ft.clientHeight + 32),
            allPillsSameLine: pills.every(p => p.top === pills[0].top),
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });

    console.log('Stats Variation A:', JSON.stringify(statsA, null, 2));

    await browser.close();
})();
