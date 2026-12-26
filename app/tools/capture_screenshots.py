"""Capture screenshots of visualization groups A-E from a running local app (documentation only).

Requires Playwright, which is NOT an app dependency; use a throwaway environment, e.g.
    python3 -m venv /tmp/shotenv && /tmp/shotenv/bin/pip install playwright
    .venv/bin/streamlit run app/streamlit_app.py --server.port 8599 &
    /tmp/shotenv/bin/python app/tools/capture_screenshots.py http://localhost:8599 app/docs/screenshots
Scenario shown: protocol A-secondary, hypothetical glial preset G1 (V_G x0.7) vs the Reference.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

base, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
GROUPS = {"A": "A · Neuronal activity", "B": "B · Astrocytic activity", "C": "C · Purinergic signaling",
          "D": "D · Microglial and inflammatory activity", "E": "E · Stress and recovery"}

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1500, "height": 2600}, device_scale_factor=1)
    pg.set_default_timeout(20000)
    pg.goto(f"{base}/visualize")
    pg.wait_for_selector("text=Visualization group", timeout=90000)
    pg.wait_for_timeout(3000)
    pg.get_by_label("Hypothetical glial preset").click()
    pg.wait_for_timeout(800)
    pg.get_by_role("option").filter(has_text="G1:").first.click()
    pg.wait_for_timeout(7000)
    for k, title in GROUPS.items():
        pg.get_by_text(title, exact=True).first.click()
        pg.wait_for_timeout(5000)
        pg.screenshot(path=str(out / f"group_{k}.png"), full_page=True)
        print("saved", k, flush=True)
    pg.get_by_text("A · Neuronal activity", exact=True).first.click()
    pg.wait_for_timeout(4000)
    pg.get_by_text("Difference (altered − Reference)", exact=True).click()
    pg.wait_for_timeout(4000)
    pg.screenshot(path=str(out / "group_A_difference.png"), full_page=True)
    print("saved difference", flush=True)
    b.close()
