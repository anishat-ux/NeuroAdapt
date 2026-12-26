"""Real-browser check of the Light/Dark toggle (documentation/QA only; Playwright is NOT an app dependency).
    python3 -m venv /tmp/shotenv && /tmp/shotenv/bin/pip install playwright
    .venv/bin/streamlit run app/streamlit_app.py --server.port 8599 &
    /tmp/shotenv/bin/python app/tools/check_theme_browser.py http://localhost:8599 /tmp/theme_shots
Steps: start in Dark; switch to Light; visit every page (theme must persist); run a simulation on Explore (theme must
persist); screenshot every page in Light; switch back to Dark; screenshot every page in Dark. Exits non-zero on failure.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
PAGES = {"home": "Home", "tutorial": "Tutorial & Guide", "explore": "Explore the Model", "modules": "Model Modules",
         "experiment": "Experiments", "visualize": "Results & Visualizations", "about": "About the Model"}
DARK_BG, LIGHT_BG = "rgb(11, 17, 23)", "rgb(244, 246, 250)"
fails = []
def bg(pg):
    return pg.evaluate("getComputedStyle(document.querySelector('.stApp')).backgroundColor")
def toggle(pg, i):  # button 0 is the sidebar collapse control; 1 = Dark, 2 = Light
    pg.locator('section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button').nth(i).click()
    pg.wait_for_timeout(3500)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 2400})
    pg.set_default_timeout(40000)
    pg.goto(base + "/"); pg.wait_for_timeout(7000)
    if bg(pg) != DARK_BG: fails.append("initial mode is not Dark")
    toggle(pg, 2)
    if bg(pg) != LIGHT_BG: fails.append("toggle to Light did not change the page")
    for key, name in PAGES.items():
        pg.get_by_role("link", name=name).first.click(); pg.wait_for_timeout(8000)
        if bg(pg) != LIGHT_BG: fails.append(f"{key}: Light did not persist across navigation")
        if pg.locator('[data-testid="stException"]').count(): fails.append(f"{key}: exception in Light")
        if key == "explore":
            pg.get_by_role("button", name="Run simulation").click(); pg.wait_for_timeout(9000)
            if bg(pg) != LIGHT_BG: fails.append("Light did not persist after Run simulation")
        pg.screenshot(path=str(out / f"light_{key}.png"), full_page=False)
    toggle(pg, 1)
    if bg(pg) != DARK_BG: fails.append("toggle back to Dark failed")
    for key, name in PAGES.items():
        pg.get_by_role("link", name=name).first.click(); pg.wait_for_timeout(8000)
        if bg(pg) != DARK_BG: fails.append(f"{key}: Dark did not persist across navigation")
        if pg.locator('[data-testid="stException"]').count(): fails.append(f"{key}: exception in Dark")
        pg.screenshot(path=str(out / f"dark_{key}.png"), full_page=False)
    b.close()
print("FAILURES:" if fails else "OK: toggle works, theme persists across pages and simulation runs", *fails, sep="\n")
sys.exit(1 if fails else 0)
