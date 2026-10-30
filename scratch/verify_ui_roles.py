import asyncio
import os
from playwright.async_api import async_playwright

BASE_URL = "http://127.0.0.1:5001"
ARTIFACT_DIR = r"C:\Users\E-TIME\.gemini\antigravity\brain\c195f38b-3237-4e46-96a7-f3838fed66fe"

async def check_role_ui(browser, role_name, email, password):
    context = await browser.new_context()
    page = await context.new_page()
    await page.goto(f"{BASE_URL}/login.html")
    await page.fill('#email', email)
    await page.fill('#password', password)
    await page.click('#login-btn')
    await page.wait_for_url(f"{BASE_URL}/index.html", timeout=5000)

    # Navigate to series page
    await page.goto(f"{BASE_URL}/series.html")
    await page.wait_for_selector('.card', timeout=5000)

    # Find all select squad buttons
    pick_buttons = await page.query_selector_all('button[data-a="pick"]')
    pick_count = len(pick_buttons)
    button_texts = []
    for btn in pick_buttons:
        txt = (await btn.inner_text()).strip()
        team = await btn.get_attribute('data-t')
        button_texts.append(f"{txt} (Team: {team})")

    # Screenshot
    shot_path = os.path.join(ARTIFACT_DIR, f"series_ui_{role_name.lower().replace(' ', '_')}.png")
    await page.screenshot(path=shot_path, full_page=True)
    print(f"[{role_name}] Pick buttons count: {pick_count}. Details: {button_texts}")

    await context.close()
    return pick_count, button_texts

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        # 1. Admin
        adm_count, adm_btns = await check_role_ui(browser, "Admin", "admin@cricket.com", "admin123")
        assert adm_count == 0, f"Admin must have 0 select squad buttons, found: {adm_btns}"

        # 2. Fan
        fan_count, fan_btns = await check_role_ui(browser, "Fan", "fan@test.com", "password123")
        assert fan_count == 0, f"Fan must have 0 select squad buttons, found: {fan_btns}"

        # 3. Manager Pakistan
        pk_count, pk_btns = await check_role_ui(browser, "Manager Pakistan", "manager@pakistan.com", "manager123")
        for btn in pk_btns:
            assert "Pakistan" in btn, f"Pakistan manager should only see buttons for Pakistan, found: {btn}"

        # 4. Manager India
        in_count, in_btns = await check_role_ui(browser, "Manager India", "manager@india.com", "manager123")
        for btn in in_btns:
            assert "India" in btn, f"India manager should only see buttons for India, found: {btn}"

        print("ALL ROLE UI CHECKS PASSED PERFECTLY!")
        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())
