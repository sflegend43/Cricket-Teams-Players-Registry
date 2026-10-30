const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');
const http = require('http');

const outDir = path.join(__dirname, '..', 'srs_analysis', 'screenshots2');
fs.mkdirSync(outDir, { recursive: true });

const baseUrl = 'http://127.0.0.1:5001';

async function postJson(endpoint, data, token = null) {
    return new Promise((resolve, reject) => {
        const u = new URL(baseUrl + endpoint);
        const payload = JSON.stringify(data);
        const headers = {
            'Content-Type': 'application/json',
            'Content-Length': Buffer.byteLength(payload)
        };
        if (token) headers['Authorization'] = 'Bearer ' + token;

        const req = http.request(u, { method: 'POST', headers }, res => {
            let body = '';
            res.on('data', chunk => body += chunk);
            res.on('end', () => {
                try { resolve({ status: res.statusCode, data: JSON.parse(body) }); }
                catch (e) { resolve({ status: res.statusCode, data: body }); }
            });
        });
        req.on('error', reject);
        req.write(payload);
        req.end();
    });
}

async function run() {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });

    console.log('1. Logging in as Admin...');
    const adminLogin = await postJson('/api/login', { email: 'admin@cricket.com', password: 'admin123' });
    const adminToken = adminLogin.data.token;
    const adminUser = adminLogin.data.user;

    console.log('2. Logging in as Manager (Pakistan)...');
    const mgrLogin = await postJson('/api/login', { email: 'manager@pakistan.com', password: 'manager123' });
    const mgrToken = mgrLogin.data.token;
    const mgrUser = mgrLogin.data.user;

    console.log('3. Logging in as Fan...');
    const fanLogin = await postJson('/api/login', { email: 'fan_s8_1793018630.947116@test.com', password: 'password123' });
    const fanToken = fanLogin.data.token;
    const fanUser = fanLogin.data.user;

    // Helper to setup page with user
    async function createContext(userObj, token, viewport = { width: 1440, height: 900 }) {
        const ctx = await browser.newContext({ viewport });
        const p = await ctx.newPage();
        if (userObj && token) {
            await p.goto(baseUrl + '/login.html');
            await p.evaluate(({ u, t }) => {
                u.token = t;
                localStorage.setItem('cricketUser', JSON.stringify(u));
                localStorage.setItem('cricketToken', t);
            }, { u: userObj, t: token });
        }
        return { ctx, p };
    }

    // ── 1. login_error_guest.png ──
    console.log('Capturing login_error_guest.png...');
    const { ctx: c1, p: p1 } = await createContext(null, null);
    await p1.goto(`${baseUrl}/login.html`);
    await p1.fill('#email', 'admin@cricket.com');
    await p1.fill('#password', 'wrongpassword');
    await p1.click('#login-btn');
    await p1.waitForSelector('#form-error.show', { timeout: 3000 }).catch(() => {});
    await p1.screenshot({ path: path.join(outDir, 'login_error_guest.png') });
    await c1.close();

    // ── 2. signup_validation_guest.png ──
    console.log('Capturing signup_validation_guest.png...');
    const { ctx: c2, p: p2 } = await createContext(null, null);
    await p2.goto(`${baseUrl}/signup.html`);
    await p2.fill('#fullname', 'Test User');
    await p2.fill('#email', 'testuser@example.com');
    await p2.fill('#password', 'password123');
    await p2.fill('#confirm', 'mismatched');
    await p2.click('#signup-btn');
    await p2.waitForTimeout(500);
    await p2.screenshot({ path: path.join(outDir, 'signup_validation_guest.png') });
    await c2.close();

    // ── 3. register_manager_invalid.png ──
    console.log('Capturing register_manager_invalid.png...');
    const { ctx: c3, p: p3 } = await createContext(null, null);
    await p3.goto(`${baseUrl}/register-manager.html?token=invalid_sample_token_xyz`);
    await p3.waitForTimeout(1000);
    await p3.screenshot({ path: path.join(outDir, 'register_manager_invalid.png') });
    await c3.close();

    // ── 4. register_manager_valid.png ──
    console.log('Capturing register_manager_valid.png...');
    // Create an invitation for an unassigned team (e.g. Sri Lanka or test)
    let validToken = null;
    try {
        const invRes = await postJson('/api/admin/managers/invite', {
            teamName: 'Sri Lanka Cricket Team',
            email: `srilanka_mgr_${Date.now()}@test.com`
        }, adminToken);
        if (invRes.data && invRes.data.token) {
            validToken = invRes.data.token;
        }
    } catch (e) {}

    const { ctx: c4, p: p4 } = await createContext(null, null);
    if (validToken) {
        await p4.goto(`${baseUrl}/register-manager.html?token=${validToken}`);
        await p4.waitForTimeout(1000);
    } else {
        await p4.goto(`${baseUrl}/register-manager.html`);
    }
    await p4.screenshot({ path: path.join(outDir, 'register_manager_valid.png') });
    await c4.close();

    // ── 5. Fan pages: index_fan, series_fan, profile_fan, roster_fan ──
    console.log('Capturing Fan screens...');
    const { ctx: cFan, p: pFan } = await createContext(fanUser, fanToken);
    
    await pFan.goto(`${baseUrl}/index.html`);
    await pFan.waitForTimeout(600);
    await pFan.screenshot({ path: path.join(outDir, 'index_fan.png') });

    await pFan.goto(`${baseUrl}/series.html`);
    await pFan.waitForTimeout(600);
    await pFan.screenshot({ path: path.join(outDir, 'series_fan.png') });

    await pFan.goto(`${baseUrl}/profile.html`);
    await pFan.waitForTimeout(600);
    await pFan.screenshot({ path: path.join(outDir, 'profile_fan.png') });

    await pFan.goto(`${baseUrl}/roster.html?team=Pakistan%20Cricket%20Team`);
    await pFan.waitForTimeout(600);
    await pFan.screenshot({ path: path.join(outDir, 'roster_fan.png') });

    // Squad view modal as fan on final squad
    await pFan.goto(`${baseUrl}/series.html`);
    await pFan.waitForTimeout(500);
    const viewBtn = await pFan.$('button.act[data-a="view"]');
    if (viewBtn) {
        await viewBtn.click();
        await pFan.waitForSelector('#squadViewModal.active', { timeout: 3000 }).catch(() => {});
        await pFan.waitForTimeout(500);
        await pFan.screenshot({ path: path.join(outDir, 'squad_view_modal_final.png') });
    }
    await cFan.close();

    // ── 6. Manager pages: roster_manager ──
    console.log('Capturing Manager screens...');
    const { ctx: cMgr, p: pMgr } = await createContext(mgrUser, mgrToken);
    await pMgr.goto(`${baseUrl}/roster.html?team=Pakistan%20Cricket%20Team`);
    await pMgr.waitForTimeout(600);
    await pMgr.screenshot({ path: path.join(outDir, 'roster_manager.png') });
    await cMgr.close();

    // ── 7. Admin Modals ──
    console.log('Capturing Admin modals...');
    const { ctx: cAdm, p: pAdm } = await createContext(adminUser, adminToken);

    // Team Add Modal
    await pAdm.goto(`${baseUrl}/teams.html`);
    await pAdm.waitForTimeout(500);
    await pAdm.click('#add-team-btn');
    await pAdm.waitForSelector('#addTeamModal.show', { timeout: 3000 }).catch(() => {});
    await pAdm.waitForTimeout(400);
    await pAdm.screenshot({ path: path.join(outDir, 'team_add_modal_admin.png') });

    // Team Edit Modal
    await pAdm.goto(`${baseUrl}/teams.html`);
    await pAdm.waitForTimeout(500);
    const editTeamBtn = await pAdm.$('button.ib.ed');
    if (editTeamBtn) {
        await editTeamBtn.click();
        await pAdm.waitForSelector('#editTeamModal.show', { timeout: 3000 }).catch(() => {});
        await pAdm.waitForTimeout(400);
        await pAdm.screenshot({ path: path.join(outDir, 'team_edit_modal_admin.png') });
    }

    // Team Delete Modal
    await pAdm.goto(`${baseUrl}/teams.html`);
    await pAdm.waitForTimeout(500);
    const delTeamBtn = await pAdm.$('button.ib.rm');
    if (delTeamBtn) {
        await delTeamBtn.click();
        await pAdm.waitForSelector('#deleteTeamModal.show', { timeout: 3000 }).catch(() => {});
        await pAdm.waitForTimeout(400);
        await pAdm.screenshot({ path: path.join(outDir, 'delete_team_modal_admin.png') });
    }

    // Player Add Modal
    await pAdm.goto(`${baseUrl}/players.html`);
    await pAdm.waitForTimeout(500);
    await pAdm.click('#add-player-btn');
    await pAdm.waitForSelector('#addModal.active', { timeout: 3000 }).catch(() => {});
    await pAdm.waitForTimeout(400);
    await pAdm.screenshot({ path: path.join(outDir, 'player_add_modal_admin.png') });

    // Player Edit Modal
    await pAdm.goto(`${baseUrl}/players.html`);
    await pAdm.waitForTimeout(500);
    const editPlBtn = await pAdm.$('button[data-action="edit"]');
    if (editPlBtn) {
        await editPlBtn.click();
        await pAdm.waitForSelector('#editModal.active', { timeout: 3000 }).catch(() => {});
        await pAdm.waitForTimeout(400);
        await pAdm.screenshot({ path: path.join(outDir, 'player_edit_modal_admin.png') });
    }

    // Player Delete Modal
    await pAdm.goto(`${baseUrl}/players.html`);
    await pAdm.waitForTimeout(500);
    const delPlBtn = await pAdm.$('button[data-action="delete"]');
    if (delPlBtn) {
        await delPlBtn.click();
        await pAdm.waitForSelector('#deleteModal.active', { timeout: 3000 }).catch(() => {});
        await pAdm.waitForTimeout(400);
        await pAdm.screenshot({ path: path.join(outDir, 'delete_player_modal_admin.png') });
    }

    // Create Series Modal
    await pAdm.goto(`${baseUrl}/series.html`);
    await pAdm.waitForTimeout(500);
    await pAdm.click('#create-series-btn');
    await pAdm.waitForSelector('#seriesFormModal.active', { timeout: 3000 }).catch(() => {});
    await pAdm.waitForTimeout(400);
    await pAdm.screenshot({ path: path.join(outDir, 'create_series_modal_admin.png') });

    // Delete Series Modal
    await pAdm.goto(`${baseUrl}/series.html`);
    await pAdm.waitForTimeout(500);
    const delSerBtn = await pAdm.$('button.ib.rm');
    if (delSerBtn) {
        await delSerBtn.click();
        await pAdm.waitForSelector('#deleteSeriesModal.active', { timeout: 3000 }).catch(() => {});
        await pAdm.waitForTimeout(400);
        await pAdm.screenshot({ path: path.join(outDir, 'delete_series_modal_admin.png') });
    }

    await cAdm.close();

    // ── 8. Mobile Nav Drawer ──
    console.log('Capturing mobile_nav_drawer.png...');
    const { ctx: cMob, p: pMob } = await createContext(fanUser, fanToken, { width: 390, height: 844 });
    await pMob.goto(`${baseUrl}/index.html`);
    await pMob.waitForTimeout(500);
    const summaryBtn = await pMob.$('summary.cr-menu-btn');
    if (summaryBtn) {
        await summaryBtn.click();
        await pMob.waitForTimeout(400);
    }
    await pMob.screenshot({ path: path.join(outDir, 'mobile_nav_drawer.png') });
    await cMob.close();

    await browser.close();
    console.log('Round 2 screenshots finished successfully.');
}

run().catch(err => {
    console.error('Error running round 2 screenshots:', err);
});
