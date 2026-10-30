const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });

    // Login as Pakistan Manager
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
    await page.waitForTimeout(1000);

    const viewBtn = await page.waitForSelector('button.fb.pri[data-a="view"]', { timeout: 8000 });
    await viewBtn.click();
    await page.waitForSelector('#squadViewModal.active', { timeout: 4000 });
    await page.waitForTimeout(600);

    // Switch to Pakistan tab
    const pakTab = await page.$('#sv-team-tabs button[data-id="pakistan"], #sv-team-tabs button:has-text("Pakistan")');
    if (pakTab) {
        await pakTab.click();
        await page.waitForTimeout(400);
    }

    // Inject refined Squad Mix design
    await page.evaluate(() => {
        const rolesContainer = document.getElementById('sv-roles').parentElement;
        rolesContainer.className = 'sv-mix-container';
        rolesContainer.innerHTML = `
            <!-- Total Squad Overview Header -->
            <div class="sv-squad-summary-card">
                <div class="sv-sum-top">
                    <div class="sv-sum-info">
                        <span class="sv-sum-label">SQUAD STRENGTH</span>
                        <div class="sv-sum-num-row">
                            <b class="tnum sv-sum-count" id="sv-stat-total">15</b>
                            <span class="sv-sum-unit">Players selected</span>
                        </div>
                    </div>
                    <span class="sv-squad-status-badge" id="sv-stat-badge">Squad Ready</span>
                </div>
                <!-- Segmented distribution meter -->
                <div class="sv-seg-meter" id="sv-seg-meter" title="Squad Role Composition">
                    <span style="width: 7%; background: #b4ff2c;" title="Keepers: 1 (7%)"></span>
                    <span style="width: 33%; background: #6fd3ff;" title="Batters: 5 (33%)"></span>
                    <span style="width: 20%; background: #ffb84d;" title="All-rounders: 3 (20%)"></span>
                    <span style="width: 40%; background: #ff8fa3;" title="Bowlers: 6 (40%)"></span>
                </div>
            </div>

            <!-- Role Breakdown Section -->
            <div class="sv-breakdown-section">
                <div class="lbl">Role Composition</div>
                <div class="sv-role-list" id="sv-roles">
                    <!-- Keeper -->
                    <div class="sv-role-card" style="--c:#b4ff2c">
                        <div class="sv-role-card-hd">
                            <span class="sv-role-indicator">
                                <i style="background:#b4ff2c"></i>
                                <span class="sv-role-name">Wicket-keepers</span>
                            </span>
                            <span class="sv-role-right">
                                <small class="sv-role-pct tnum">7%</small>
                                <b class="tnum sv-role-num">1</b>
                            </span>
                        </div>
                        <div class="sv-role-bar-track">
                            <div class="sv-role-bar-fill" style="width: 7%; background: #b4ff2c"></div>
                        </div>
                    </div>

                    <!-- Batter -->
                    <div class="sv-role-card" style="--c:#6fd3ff">
                        <div class="sv-role-card-hd">
                            <span class="sv-role-indicator">
                                <i style="background:#6fd3ff"></i>
                                <span class="sv-role-name">Batters</span>
                            </span>
                            <span class="sv-role-right">
                                <small class="sv-role-pct tnum">33%</small>
                                <b class="tnum sv-role-num">5</b>
                            </span>
                        </div>
                        <div class="sv-role-bar-track">
                            <div class="sv-role-bar-fill" style="width: 33%; background: #6fd3ff"></div>
                        </div>
                    </div>

                    <!-- All-rounder -->
                    <div class="sv-role-card" style="--c:#ffb84d">
                        <div class="sv-role-card-hd">
                            <span class="sv-role-indicator">
                                <i style="background:#ffb84d"></i>
                                <span class="sv-role-name">All-rounders</span>
                            </span>
                            <span class="sv-role-right">
                                <small class="sv-role-pct tnum">20%</small>
                                <b class="tnum sv-role-num">3</b>
                            </span>
                        </div>
                        <div class="sv-role-bar-track">
                            <div class="sv-role-bar-fill" style="width: 20%; background: #ffb84d"></div>
                        </div>
                    </div>

                    <!-- Bowler -->
                    <div class="sv-role-card" style="--c:#ff8fa3">
                        <div class="sv-role-card-hd">
                            <span class="sv-role-indicator">
                                <i style="background:#ff8fa3"></i>
                                <span class="sv-role-name">Bowlers</span>
                            </span>
                            <span class="sv-role-right">
                                <small class="sv-role-pct tnum">40%</small>
                                <b class="tnum sv-role-num">6</b>
                            </span>
                        </div>
                        <div class="sv-role-bar-track">
                            <div class="sv-role-bar-fill" style="width: 40%; background: #ff8fa3"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });

    await page.addStyleTag({
        content: `
            .squad-view-dialog .side {
                gap: 14px !important;
                padding: 20px 22px !important;
            }

            .sv-mix-container {
                display: flex;
                flex-direction: column;
                gap: 12px;
                width: 100%;
            }

            .sv-squad-summary-card {
                padding: 11px 13px;
                border-radius: 13px;
                background: linear-gradient(180deg, rgba(15, 23, 18, 0.8), rgba(11, 17, 13, 0.85));
                border: 1px solid #1e2b22;
                display: flex;
                flex-direction: column;
                gap: 8px;
            }

            .sv-sum-top {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
            }

            .sv-sum-label {
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                color: #98a89d;
                display: block;
                margin-bottom: 2px;
            }

            .sv-sum-num-row {
                display: flex;
                align-items: baseline;
                gap: 5px;
            }

            .sv-sum-count {
                font-size: 22px;
                line-height: 1;
                font-weight: 800;
                color: #b4ff2c;
                letter-spacing: -0.02em;
            }

            .sv-sum-unit {
                font-size: 12px;
                font-weight: 600;
                color: #cfd9d2;
            }

            .sv-squad-status-badge {
                font-size: 11px;
                font-weight: 600;
                padding: 3px 8px;
                border-radius: 999px;
                background: rgba(180, 255, 44, 0.12);
                border: 1px solid rgba(180, 255, 44, 0.35);
                color: #b4ff2c;
            }

            .sv-seg-meter {
                height: 5px;
                border-radius: 3px;
                background: #0f1712;
                border: 1px solid #1e2b22;
                display: flex;
                overflow: hidden;
                width: 100%;
            }

            .sv-seg-meter span {
                height: 100%;
                transition: width 0.3s ease;
            }

            .sv-breakdown-section {
                display: flex;
                flex-direction: column;
                gap: 7px;
            }

            .sv-breakdown-section .lbl {
                font-size: 10.5px;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                color: #98a89d;
                font-weight: 700;
            }

            .sv-role-list {
                display: flex;
                flex-direction: column;
                gap: 6px;
                width: 100%;
            }

            .sv-role-card {
                display: flex;
                flex-direction: column;
                gap: 5px;
                padding: 8px 11px;
                border-radius: 11px;
                background: #0f1712;
                border: 1px solid #1e2b22;
                transition: border-color 0.15s, background 0.15s;
            }

            .sv-role-card:hover {
                border-color: #2a3b30;
                background: #131c16;
            }

            .sv-role-card.warn {
                border-color: rgba(255, 184, 77, 0.45);
                background: rgba(255, 184, 77, 0.06);
            }

            .sv-role-card-hd {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
            }

            .sv-role-indicator {
                display: flex;
                align-items: center;
                gap: 7px;
            }

            .sv-role-indicator i {
                width: 8px;
                height: 8px;
                border-radius: 2.5px;
                flex: none;
            }

            .sv-role-name {
                font-size: 12.5px;
                font-weight: 600;
                color: #f3f7f1;
            }

            .sv-role-right {
                display: flex;
                align-items: baseline;
                gap: 6px;
            }

            .sv-role-pct {
                font-size: 10.5px;
                color: #8c9e92;
                font-weight: 500;
            }

            .sv-role-num {
                font-size: 13.5px;
                font-weight: 700;
                color: #fff;
            }

            .sv-role-card.warn .sv-role-num {
                color: #ffb84d;
            }

            .sv-role-bar-track {
                height: 3px;
                border-radius: 2px;
                background: rgba(255, 255, 255, 0.05);
                overflow: hidden;
                width: 100%;
            }

            .sv-role-bar-fill {
                height: 100%;
                border-radius: 2px;
                transition: width 0.3s ease;
            }
        `
    });

    await page.waitForTimeout(300);

    // Test 100% zoom
    const m100 = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        return {
            sideClientH: side.clientHeight,
            sideScrollH: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight,
            emptySpace: side.clientHeight - (side.lastElementChild.offsetTop + side.lastElementChild.offsetHeight)
        };
    });
    console.log('100% Zoom Metrics:', m100);

    const shotsDir = path.resolve('C:/Users/E-TIME/.gemini/antigravity/brain/84bc2c3c-00ef-458b-8619-f403108c12cb');
    const dialogEl = await page.$('.squad-view-dialog');
    await dialogEl.screenshot({ path: path.join(shotsDir, 'refined_view_squad_100.png') });

    // Test 90% zoom
    await page.evaluate(() => { document.body.style.zoom = '0.9'; });
    await page.waitForTimeout(300);

    const m90 = await page.evaluate(() => {
        const side = document.querySelector('#squadViewModal aside.side');
        return {
            sideClientH: side.clientHeight,
            sideScrollH: side.scrollHeight,
            hasScroll: side.scrollHeight > side.clientHeight
        };
    });
    console.log('90% Zoom Metrics:', m90);

    await dialogEl.screenshot({ path: path.join(shotsDir, 'refined_view_squad_90.png') });

    await browser.close();
})();
