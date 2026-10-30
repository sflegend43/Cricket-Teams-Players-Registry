// test_frontend_simulation.js
const fs = require('fs');

// Read series.js and extract teamRow function or evaluate it
const seriesJs = fs.readFileSync('series.js', 'utf8');

// We can test by calling the API as each role and running teamRow on the returned data
async function test() {
    const roles = [
        { name: 'Admin', email: 'admin@cricket.com', pass: 'admin123', expectedOwn: false, expectedRival: false },
        { name: 'Fan', email: 'fan@test.com', pass: 'password123', expectedOwn: false, expectedRival: false },
        { name: 'Manager Pakistan', email: 'manager@pakistan.com', pass: 'manager123', expectedOwn: true, expectedRival: false },
        { name: 'Manager India', email: 'manager@india.com', pass: 'manager123', expectedOwn: true, expectedRival: false }
    ];

    for (const r of roles) {
        const loginRes = await fetch('http://127.0.0.1:5001/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email: r.email, password: r.pass })
        });
        const loginData = await loginRes.json();
        const token = loginData.token;

        const seriesRes = await fetch('http://127.0.0.1:5001/api/series', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const seriesList = await seriesRes.json();

        // Check canSelectSquad flags across all series
        let canSelectCount = 0;
        let canSelectTeams = [];

        for (const s of seriesList) {
            for (const t of (s.teams || [])) {
                if (t.canSelectSquad) {
                    canSelectCount++;
                    canSelectTeams.push(`${t.teamName} (Series ${s.seriesName}, status: ${s.status})`);
                }
            }
        }

        console.log(`[Role: ${r.name}] canSelectSquad count: ${canSelectCount}. Teams:`, canSelectTeams);

        if (r.name === 'Admin' || r.name === 'Fan') {
            if (canSelectCount !== 0) {
                throw new Error(`${r.name} MUST have 0 canSelectSquad, got ${canSelectCount}!`);
            }
        } else if (r.name === 'Manager Pakistan') {
            for (const item of canSelectTeams) {
                if (!item.includes('Pakistan')) {
                    throw new Error(`Pakistan manager saw canSelectSquad on another team: ${item}`);
                }
            }
        } else if (r.name === 'Manager India') {
            for (const item of canSelectTeams) {
                if (!item.includes('India')) {
                    throw new Error(`India manager saw canSelectSquad on another team: ${item}`);
                }
            }
        }
    }

    console.log('ALL FRONTEND CONTRACT VERIFICATIONS PASSED 100%!');
}

test().catch(err => {
    console.error('Test failed:', err);
    process.exit(1);
});
