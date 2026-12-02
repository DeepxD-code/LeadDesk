"""Re-capture the product screenshots used in the deck and the tester guide.

    python scripts/capture_screens.py                 # against http://127.0.0.1:8000
    python scripts/capture_screens.py http://host:8000

Needs the app running with demo data. Playwright's Chromium is used headless at
1440x900 with a 2x device scale, which is what the existing PNGs are.
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "screenshots")

SHOTS = {
    "02-overview": "overview",
    "03-task-board": "board",
    "07-needs-lead": "needs-lead",
}


def main():
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()

        page.goto(BASE, wait_until="networkidle")
        page.evaluate("""async () => {
            const r = await fetch('/api/auth/login', {
                method: 'POST', credentials: 'include',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username: 'lead', password: 'demo1234'})
            });
            if (!r.ok) throw new Error('login failed ' + r.status);
        }""")
        page.goto(f"{BASE}/#/board", wait_until="networkidle")
        page.wait_for_timeout(1500)

        for name, route in SHOTS.items():
            page.goto(f"{BASE}/#/{route}", wait_until="networkidle")
            page.reload(wait_until="networkidle")
            page.wait_for_timeout(1500)
            path = os.path.join(OUT, f"{name}.png")
            page.screenshot(path=path)
            print(f"{name}: {os.path.getsize(path) // 1024} KB")

        # The assistant, with a real answer on screen (this one needs the local model).
        page.goto(f"{BASE}/#/assistant", wait_until="networkidle")
        page.reload(wait_until="networkidle")
        box = page.locator("#qin")
        box.wait_for(timeout=30000)
        box.fill("What do I do when error 402 appears?")
        page.click("#qgo")
        page.wait_for_selector("text=Written by the local AI", timeout=180000)
        page.wait_for_timeout(600)
        path = os.path.join(OUT, "04-assistant.png")
        page.screenshot(path=path)
        print(f"04-assistant: {os.path.getsize(path) // 1024} KB")

        ctx.close()
        browser.close()
    print("done at", time.strftime("%H:%M:%S"))


if __name__ == "__main__":
    main()
