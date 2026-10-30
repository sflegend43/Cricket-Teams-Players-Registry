const { chromium } = require('C:/Users/E-TIME/pw-tmp/node_modules/playwright-core');

(async () => {
    const browser = await chromium.launch({
        executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
        headless: true
    });
    const page = await browser.newPage();
    await page.setContent(`
        <!DOCTYPE html>
        <html>
        <head>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            body { background: #050806; color: #f3f7f1; font-family: 'Inter', sans-serif; padding: 20px; }
            .box-desktop { width: 340px; background: rgba(8, 13, 10, 0.8); border: 1px solid #1e2b22; padding: 12px 14px; border-radius: 18px; margin-bottom: 20px; }
            .box-narrow { width: 300px; background: rgba(8, 13, 10, 0.8); border: 1px solid #1e2b22; padding: 12px 12px; border-radius: 18px; }
            .squad-mix-strip {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 5px;
                width: 100%;
            }
            .squad-mix-pill {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 3px;
                padding: 4px 1px;
                border-radius: 999px;
                background: #0f1712;
                border: 1px solid #1e2b22;
                font-size: 11px;
                font-weight: 500;
                color: #d6dfd9;
                white-space: nowrap;
                letter-spacing: -0.01em;
            }
            .squad-mix-pill b { font-weight: 700; color: #b4ff2c; font-size: 11.5px; }
            .squad-mix-pill.warn { border-color: rgba(255, 184, 77, 0.5); color: #ffb84d; background: rgba(255, 184, 77, 0.08); }
            .squad-mix-pill.warn b { color: #ffb84d; }
        </style>
        </head>
        <body>
            <h3>Desktop Width (340px box)</h3>
            <div class="box-desktop">
                <div class="squad-mix-strip">
                    <span class="squad-mix-pill warn"><b>0</b> Keepers</span>
                    <span class="squad-mix-pill"><b>5</b> Batters</span>
                    <span class="squad-mix-pill"><b>3</b> All-rounders</span>
                    <span class="squad-mix-pill"><b>6</b> Bowlers</span>
                </div>
            </div>
            <h3>Narrow / Tablet Width (300px box)</h3>
            <div class="box-narrow">
                <div class="squad-mix-strip">
                    <span class="squad-mix-pill warn"><b>0</b> Keepers</span>
                    <span class="squad-mix-pill"><b>5</b> Batters</span>
                    <span class="squad-mix-pill"><b>3</b> All-rounders</span>
                    <span class="squad-mix-pill"><b>6</b> Bowlers</span>
                </div>
            </div>
        </body>
        </html>
    `);

    const result = await page.evaluate(() => {
        return Array.from(document.querySelectorAll('.box-desktop, .box-narrow')).map(box => {
            const strip = box.querySelector('.squad-mix-strip');
            const pills = Array.from(strip.querySelectorAll('.squad-mix-pill')).map(p => ({
                text: p.textContent.trim(),
                top: Math.round(p.getBoundingClientRect().top),
                width: Math.round(p.getBoundingClientRect().width * 10) / 10,
                scrollWidth: p.scrollWidth,
                clientWidth: p.clientWidth,
                overflow: p.scrollWidth > p.clientWidth
            }));
            const allSameTop = pills.every(p => p.top === pills[0].top);
            return {
                className: box.className,
                stripWidth: strip.clientWidth,
                allSameTop,
                pills
            };
        });
    });

    console.log(JSON.stringify(result, null, 2));
    await browser.close();
})();
