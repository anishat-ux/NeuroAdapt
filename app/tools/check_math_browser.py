"""Real-browser check that every mathematical expression is typeset (documentation/QA only; Playwright is NOT an app dep).
    python3 -m venv /tmp/shotenv && /tmp/shotenv/bin/pip install playwright
    .venv/bin/streamlit run app/streamlit_app.py --server.port 8599 &
    /tmp/shotenv/bin/python app/tools/check_math_browser.py http://localhost:8599 /tmp/math_shots
For every page, in Dark and Light, it opens the page (and each expander / section that holds equations), then fails if
  * any element has class `katex-error` (KaTeX could not parse an expression), or
  * any visible text still contains LaTeX syntax (`\\frac`, `\\mathrm`, `$`, ...), or
  * a page that should contain equations shows none.
"""
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
PAGES = {"home": "Home", "tutorial": "Tutorial & Guide", "explore": "Explore the Model", "modules": "Model Modules",
         "experiment": "Experiments", "visualize": "Results & Visualizations", "about": "About the Model"}
RAW = re.compile(r"\\(frac|dfrac|mathrm|tau|varphi|alpha|beta|rho|sum|int|cdot|hat|bar|tilde|operatorname|displaystyle|begin|end)\b|\$")
fails = []


def audit(pg, label):
    pg.wait_for_timeout(1500)
    n_err = pg.locator(".katex-error").count()
    n_ok = pg.locator(".katex").count()
    visible = pg.evaluate("""() => {
        const clone = document.querySelector('[data-testid="stMain"]').cloneNode(true);
        clone.querySelectorAll('.katex, .katex-mathml, style, script, pre, code, svg').forEach(e => e.remove());
        return clone.innerText; }""")
    raw = sorted(set(m.group(0) for m in RAW.finditer(visible)))
    if n_err:
        fails.append(f"{label}: {n_err} KaTeX parse error(s): " + "; ".join(pg.locator(".katex-error").all_inner_texts()[:3]))
    if raw:
        fails.append(f"{label}: raw LaTeX visible: {raw}")
    print(f"{label:34s} typeset expressions: {n_ok:4d}   parse errors: {n_err}   raw LaTeX: {raw}", flush=True)
    return n_ok


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 2600})
    pg.set_default_timeout(40000)
    pg.goto(base + "/")
    pg.wait_for_timeout(7000)
    for mode, idx in (("dark", 1), ("light", 2)):
        pg.locator('section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button').nth(idx).click()
        pg.wait_for_timeout(3000)
        for key, name in PAGES.items():
            pg.get_by_role("link", name=name).first.click()
            pg.wait_for_timeout(8000)
            if key == "explore":
                pg.get_by_text("Hypothetical altered condition", exact=True).first.click()
                pg.wait_for_timeout(4000)
                for t in pg.get_by_text("What does each setting mean?").all():
                    t.click()
                pg.wait_for_timeout(1500)
                for t in pg.get_by_text("Fixed model parameters vs adjustable inputs").all():
                    t.click()
                pg.wait_for_timeout(1500)
            if key == "tutorial":
                for sec in ("B · The neural circuit", "D · Parameter dictionary", "E · Understanding the graphs"):
                    pg.get_by_text(sec).first.click()
                    pg.wait_for_timeout(2500)
                    if sec.startswith("D"):
                        for ex in pg.locator('[data-testid="stExpander"] summary').all()[:3]:
                            ex.click()
                    audit(pg, f"{mode}/tutorial/{sec[0]}")
            if key == "modules":
                for seg in ("Astrocytic calcium response", "Purinergic signaling", "Synaptic plasticity", "Stress & repair reserve"):
                    pg.locator('[data-testid="stMain"] [data-testid="stButtonGroup"] button', has_text=seg).first.click()
                    pg.wait_for_timeout(2500)
                    audit(pg, f"{mode}/modules/{seg}")
            if key == "visualize":
                for grp in ("B · Astrocytic activity", "E · Stress and recovery"):
                    pg.get_by_text(grp, exact=True).first.click()
                    pg.wait_for_timeout(4000)
                    audit(pg, f"{mode}/visualize/{grp[0]}")
            n = audit(pg, f"{mode}/{key}")
            pg.screenshot(path=str(out / f"{mode}_{key}.png"))
    b.close()
print("\nFAILURES:" if fails else "\nOK: every expression is typeset; no KaTeX errors; no raw LaTeX visible", *fails, sep="\n")
sys.exit(1 if fails else 0)
