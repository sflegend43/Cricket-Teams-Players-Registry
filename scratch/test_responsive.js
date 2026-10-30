const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');

    // Test Tablet
    const tabletCtx = await browser.newContext({ viewport: { width: 850, height: 750 } });
    const tabletPage = await tabletCtx.newPage();

    const loginRes = await tabletPage.request.post('http://127.0.0.1:5001/api/login', {
        data: { email: 'manager@pakistan.com', password: 'manager123' },
        headers: { 'Content-Type': 'application/json' }
    });
    const authData = await loginRes.json();

    await tabletPage.goto('http://127.0.0.1:5001/landing.html');
    await tabletPage.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await tabletPage.goto('http://127.0.0.1:5001/series.html');
    const pickBtn = await tabletPage.waitForSelector('button.act[data-a="pick"]', { timeout: 8000 });
    await pickBtn.click();
    await tabletPage.waitForSelector('#squadSelectModal.active', { timeout: 5000 });
    await tabletPage.waitForTimeout(600);

    // Apply styles to tablet
    await tabletPage.addStyleTag({
        content: `
            .squad-select-side {
                display: flex !important;
                flex-direction: column !important;
                gap: 16px !important;
                overflow: hidden !important;
                height: 100% !important;
            }
            .squad-select-hd {
                gap: 14px !important;
                padding-right: 36px !important;
            }
            .squad-select-crest {
                width: 58px !important;
                height: 58px !important;
            }
            .squad-select-crest img {
                width: 40px !important;
                height: 40px !important;
            }
            .squad-select-hd-info h2 {
                font-size: 23px !important;
            }
            .squad-summary-box {
                padding: 18px 16px !important;
                gap: 14px !important;
            }
            .squad-summary-box .sum-top-row {
                display: flex !important;
                flex-direction: column !important;
                align-items: stretch !important;
                gap: 12px !important;
            }
            .squad-count-pill .highlight-count {
                font-size: 44px !important;
            }
            .squad-quick-actions {
                display: flex !important;
                gap: 6px !important;
                width: 100% !important;
            }
            .btn-pill-action {
                flex: 1 !important;
                height: 36px !important;
                padding: 0 6px !important;
                font-size: 11.5px !important;
            }
            .squad-mix-strip {
                display: grid !important;
                grid-template-columns: repeat(4, 1fr) !important;
                gap: 4px !important;
            }
            .squad-mix-pill {
                height: 36px !important;
                padding: 0 2px !important;
                font-size: 11px !important;
            }
            .squad-mix-pill b {
                font-size: 12px !important;
            }
            .squad-select-footer {
                gap: 10px !important;
                margin-top: auto !important;
            }
            .squad-select-footer .footer-buttons {
                gap: 10px !important;
            }
            .squad-select-footer .btn-action {
                height: 44px !important;
            }
            .squad-select-footer .btn-action.primary.go {
                height: 48px !important;
            }
        `
    });

    const tabletStats = await tabletPage.evaluate(() => {
        const side = document.querySelector('.squad-select-side');
        const strip = document.querySelector('#ss-role-mix-strip');
        const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
            top: Math.round(p.getBoundingClientRect().top)
        }));
        return {
            sideClientHeight: side.clientHeight,
            sideScrollHeight: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            allPillsSameLine: pills.every(p => p.top === pills[0].top)
        };
    });

    console.log('Tablet Stats:', tabletStats);
    await tabletPage.screenshot({ path: path.join(shotsDir, 'tablet_balanced.png') });

    // Test Mobile
    const mobileCtx = await browser.newContext({ viewport: { width: 375, height: 812 } });
    const mobilePage = await mobileCtx.newPage();
    await mobilePage.goto('http://127.0.0.1:5001/landing.html');
    await mobilePage.evaluate(({ token, user }) => {
        localStorage.setItem('cricketToken', token);
        localStorage.setItem('cricketUser', JSON.stringify(user));
    }, { token: authData.token, user: authData.user });

    await mobilePage.goto('http://127.0.0.1:5001/series.html');
    const mPickBtn = await mobilePage.waitForSelector('button.act[data-a="pick"]', { timeout: 8000 });
    await mPickBtn.click();
    await mobilePage.waitForSelector('#squadSelectModal.active', { timeout: 5000 });
    await mobilePage.waitForTimeout(600);

    await mobilePage.screenshot({ path: path.join(shotsDir, 'mobile_balanced.png') });
    console.log('Saved mobile_balanced.png');

    await browser.close();
})();
