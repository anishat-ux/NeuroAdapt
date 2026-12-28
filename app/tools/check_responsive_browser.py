"""Real-browser responsive check of the mathematical rendering (QA only; Playwright is NOT an app dependency).
    python3 -m venv /tmp/shotenv && /tmp/shotenv/bin/pip install playwright
    .venv/bin/streamlit run app/streamlit_app.py --server.port 8599 &
    /tmp/shotenv/bin/python app/tools/check_responsive_browser.py http://localhost:8599 /tmp/responsive_shots
Opens every page that carries equations, tables or pills at 1440, 768 and 390 px in Dark and Light and FAILS when
  * the page scrolls sideways,
  * a formula or table extends past the viewport without a horizontally scrollable ancestor,
  * a display equation is not inside a scrollable `.na-eq` box,
  * a pill label is cut off or a pill sits outside the viewport,
  * a closing ")" "]" "," "." has been stranded at the start of a line right after a formula,
  * KaTeX reports a parse error,
  * visible text (outside typeset math, code and charts) still contains LaTeX syntax or a `$`,
  * a number is shown in plain-text scientific notation (`4.9e-06`) where it would read as a subtraction,
  * text drawn inside a Plotly chart contains LaTeX, a `$`, an engine identifier or a literal `<sub>` tag,
  * the circuit component's legend or note contains LaTeX or an engine identifier.
Every page of the app is covered (Home, Tutorial sections A-H, Explore before and after an altered run, all eight Model Modules
with their live comparison, Architecture sections A-E, Experiments, Results groups and views, About).
Optional: argv[3] = page keys (comma list), argv[4] = modes, argv[5] = widths.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base, out = sys.argv[1].rstrip("/"), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
WIDTHS = (1440, 768, 390)
MEASURE = """() => {
  const vw = window.innerWidth, res = {pageOverflow: Math.max(0, document.documentElement.scrollWidth - vw), eqUnscrollable: 0, eqCount: 0,
    formulaPastViewport: [], tablePastViewport: [], pillTruncated: [], pillOutside: 0, pills: 0, orphans: [], katexErrors: document.querySelectorAll('.katex-error').length, tables: 0};
  const scrollable = (e) => { for (let n = e.parentElement; n && n !== document.body; n = n.parentElement) { const o = getComputedStyle(n).overflowX; if ((o === 'auto' || o === 'scroll') && n.scrollWidth >= n.clientWidth) return n; } return null; };
  document.querySelectorAll('.na-eq').forEach(e => { res.eqCount++; const o = getComputedStyle(e).overflowX; if (o !== 'auto' && o !== 'scroll') res.eqUnscrollable++; });
  document.querySelectorAll('[data-testid="stMain"] .katex, section[data-testid="stSidebar"] .katex').forEach(e => {
    const r = e.getBoundingClientRect(); if (r.width === 0) return;
    const sc = scrollable(e); const lim = sc ? sc.getBoundingClientRect().right : vw;
    if (r.right > vw + 1 && !sc) res.formulaPastViewport.push(Math.round(r.right) + ':' + ((e.querySelector('annotation') || {textContent: ''}).textContent.slice(0, 40)));
    else if (!sc && e.closest('p, td, th, li, label') && r.right > e.closest('p, td, th, li, label').getBoundingClientRect().right + 2) res.formulaPastViewport.push('container:' + Math.round(r.right) + ':' + ((e.querySelector('annotation') || {textContent: ''}).textContent.slice(0, 40)));
  });
  document.querySelectorAll('[data-testid="stMain"] table, section[data-testid="stSidebar"] table').forEach(t => {
    res.tables++; const r = t.getBoundingClientRect(); const sc = scrollable(t);
    if (t.scrollWidth > (sc ? sc.clientWidth : vw) + 1 && !sc) res.tablePastViewport.push(Math.round(r.right));
    if (r.right > vw + 1 && !sc) res.tablePastViewport.push(Math.round(r.right));
  });
  document.querySelectorAll('button[data-variant="pills"]').forEach(b => {
    res.pills++; const r = b.getBoundingClientRect(); const p = b.querySelector('p');
    if (r.right <= 0 || r.left >= vw) return;   // in a collapsed (off-canvas) sidebar: not on screen
    if (r.right > vw + 1 || r.left < -1) res.pillOutside++;
    if (p && (p.scrollWidth > b.clientWidth + 2 || b.scrollWidth > b.clientWidth + 2)) res.pillTruncated.push(p.textContent.slice(0, 40));
  });
  document.querySelectorAll('[data-testid="stMain"] p, [data-testid="stMain"] label, [data-testid="stMain"] td, [data-testid="stMain"] th, section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label').forEach(el => {
    const er = el.getBoundingClientRect(); if (er.right <= 0 || er.left >= vw || er.width === 0) return;   // off-canvas
    el.childNodes.forEach(node => {
      if (node.nodeType !== 3) return;
      const m = node.textContent.match(/^[\\u2060\\s]*([)\\],.;])/); if (!m) return;
      const prev = node.previousSibling; if (!prev || prev.nodeType !== 1 || !prev.querySelector || !prev.querySelector('.katex') && !prev.classList.contains('katex')) return;
      const idx = node.textContent.indexOf(m[1]); const rg = document.createRange(); rg.setStart(node, idx); rg.setEnd(node, idx + 1);
      const cr = rg.getBoundingClientRect(), pr = prev.getBoundingClientRect();
      if (cr.top > pr.bottom - 2 || cr.left < pr.left - 1) res.orphans.push(el.textContent.slice(0, 50));
    });
  });
  const RAW = /\\\\(frac|dfrac|mathrm|tau|varphi|varepsilon|alpha|beta|gamma|rho|psi|iota|sum|int|cdot|hat|bar|tilde|operatorname|displaystyle|begin|end|ln|times|qquad|text|le|ge)\\b|\\$|\\^\\{|_\\{/g;
  const SCI = /(?<![\\w.])\\d+(\\.\\d+)?e[-+]\\d+\\b/g;
  res.raw = []; res.sci = []; res.plot = []; res.circuit = []; res.plots = document.querySelectorAll('.js-plotly-plot').length;
  [document.querySelector('[data-testid="stMain"]'), document.querySelector('section[data-testid="stSidebar"]')].filter(Boolean).forEach(r => {
    const c = r.cloneNode(true);
    c.querySelectorAll('.katex, .katex-mathml, style, script, pre, code, svg, iframe, .js-plotly-plot, [data-testid="stJson"]').forEach(e => e.remove());
    const t = c.innerText; let m;
    while ((m = RAW.exec(t))) res.raw.push(t.slice(Math.max(0, m.index - 25), m.index + 25).replace(/\\n/g, ' '));
    while ((m = SCI.exec(t))) res.sci.push(t.slice(Math.max(0, m.index - 25), m.index + 25).replace(/\\n/g, ' '));
  });
  document.querySelectorAll('.js-plotly-plot svg text').forEach(e => {
    const t = e.textContent; if (/[$\\\\]|<\\/?(sub|sup|i)>|\\b[A-Za-z]+_[A-Za-z0-9]+\\b/.test(t) || SCI.test(t)) res.plot.push(t.slice(0, 60)); SCI.lastIndex = 0; });
  document.querySelectorAll('iframe').forEach(f => { try { const d = f.contentDocument; if (!d || !d.body) return; const t = d.body.innerText;
    if (/[$\\\\]|\\b[A-Za-z]+_[A-Za-z0-9]+\\b/.test(t)) res.circuit.push(t.slice(0, 80)); } catch (e) {} });
  return res; }"""
PAGES = [("home", "/", "Home"), ("modules", "/modules", "Model Modules"), ("explore", "/explore", "Explore"), ("visualize", "/visualize", "Results"),
         ("experiment", "/experiment", "Experiments"), ("tutorial", "/tutorial", "Tutorial"), ("about", "/model_notes", "About"), ("architecture", "/architecture", "Model Architecture")]
ONLY = [k for k in (sys.argv[3].split(",") if len(sys.argv) > 3 else []) if k and k != "all"]   # optional: only these page keys
MODES = sys.argv[4].split(",") if len(sys.argv) > 4 else ["dark", "light"]
if len(sys.argv) > 5:
    WIDTHS = tuple(int(w) for w in sys.argv[5].split(","))
fails, rows = [], []
totals = {"states": 0, "katex": 0, "errors": 0, "raw": 0, "plots": 0}


def open_all_expanders(pg):
    """Open every closed expander of the main area in one pass (each click reruns the page, so they are clicked in-page)."""
    n = pg.evaluate("""() => { const s = [...document.querySelectorAll('[data-testid="stMain"] [data-testid="stExpander"] details:not([open]) > summary')];
                               s.forEach(e => e.click()); return s.length; }""")
    pg.wait_for_timeout(2500 + 40 * n)


def radio(pg, label):
    pg.locator('[data-testid="stMain"] [data-testid="stRadio"] label').filter(has_text=label).first.click(force=True)


def settle(pg, ms=7500):
    pg.wait_for_timeout(ms)


def check(pg, tag):
    r = pg.evaluate(MEASURE)
    bad = []
    if r["pageOverflow"]:
        bad.append(f"page scrolls sideways by {r['pageOverflow']}px")
    if r["eqUnscrollable"]:
        bad.append(f"{r['eqUnscrollable']} display equation(s) not in a scrollable box")
    if r["formulaPastViewport"]:
        bad.append(f"formula(s) past viewport/container: {r['formulaPastViewport'][:2]}")
    if r["tablePastViewport"]:
        bad.append(f"table(s) past viewport without scroll: {r['tablePastViewport'][:2]}")
    if r["pillTruncated"] or r["pillOutside"]:
        bad.append(f"pills truncated={r['pillTruncated'][:2]} outside={r['pillOutside']}")
    if r["orphans"]:
        bad.append(f"stranded punctuation after formula: {r['orphans'][:2]}")
    if r["katexErrors"]:
        bad.append(f"{r['katexErrors']} KaTeX parse errors")
    for k, what in (("raw", "raw LaTeX visible"), ("sci", "plain-text scientific notation"), ("plot", "chart text not rich text"),
                    ("circuit", "circuit text not typeset")):
        if r[k]:
            bad.append(f"{what}: {r[k][:2]}")
    totals["katex"] += pg.locator(".katex").count()
    totals["errors"] += r["katexErrors"]
    totals["raw"] += len(r["raw"]) + len(r["sci"]) + len(r["plot"]) + len(r["circuit"])
    totals["plots"] += r["plots"]
    totals["states"] += 1
    fails.extend(f"{tag}: {m}" for m in bad)
    print(f"{tag:34s} eq={r['eqCount']:2d} tables={r['tables']:2d} pills={r['pills']:2d}  " + ("OK" if not bad else "FAIL: " + "; ".join(bad)), flush=True)


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    for mode in MODES:
        for w in WIDTHS:
            pg = b.new_page(viewport={"width": w, "height": 2400 if w >= 768 else 1800})
            pg.set_default_timeout(30000)
            for key, path, _ in PAGES:
                if ONLY and key not in ONLY:
                    continue
                pg.goto(f"{base}{path}?theme={mode}")
                settle(pg)
                tag = f"{mode}/{w}/{key}"
                if key == "home":
                    open_all_expanders(pg)
                    check(pg, tag)
                elif key == "about":
                    check(pg, tag)
                elif key == "experiment":
                    pg.wait_for_timeout(5000)
                    open_all_expanders(pg)
                    check(pg, tag)
                elif key == "modules":
                    for seg in ("Dopamine-related input", "Repeated input", "Astrocytic glutamate uptake", "Astrocytic calcium response",
                                "Purinergic signaling", "Microglial state", "Synaptic plasticity", "Stress & repair reserve"):
                        pg.locator('[data-testid="stMain"] [data-testid="stButtonGroup"] button', has_text=seg).first.click()
                        pg.wait_for_timeout(7000)                                # the live comparison runs the engine twice
                        open_all_expanders(pg)
                        check(pg, f"{tag}/{seg[:18]}")
                elif key == "explore":
                    narrow = w < 1000  # the sidebar is an overlay below ~1000 px: open it to reach its controls
                    if narrow:
                        pg.locator('[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button').first.click()
                        pg.wait_for_timeout(1200)
                    pg.get_by_text("Hypothetical altered condition", exact=True).first.click()
                    pg.wait_for_timeout(3500)
                    check(pg, tag + "/sidebar")
                    if narrow:
                        pg.locator('[data-testid="stSidebarCollapseButton"] button').first.click()
                        pg.wait_for_timeout(1000)
                    for label in ("Fixed model parameters vs adjustable inputs", "What does each setting mean?"):
                        pg.get_by_text(label).first.click()
                        pg.wait_for_timeout(1500)
                    check(pg, tag)
                    if narrow:
                        pg.locator('[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button').first.click()
                        pg.wait_for_timeout(1200)
                    pg.get_by_role("button", name="G1").first.click()
                    pg.wait_for_timeout(2500)
                    pg.get_by_role("button", name="Run simulation").first.click()
                    pg.wait_for_timeout(12000)
                    if narrow:
                        pg.locator('[data-testid="stSidebarCollapseButton"] button').first.click()
                        pg.wait_for_timeout(1000)
                    check(pg, tag + "/altered-run")
                elif key == "tutorial":
                    for sec in ("A · What is NeuroAdapt?", "B · The neural circuit", "C · How to use the simulator", "D · Parameter dictionary",
                                "E · Understanding the graphs", "F · Experiment Mode", "G · Scientific limitations", "H · Model modules"):
                        pg.get_by_text(sec).first.click()
                        pg.wait_for_timeout(2500)
                        open_all_expanders(pg)
                        check(pg, f"{tag}/{sec[0]}")
                elif key == "visualize":
                    for grp in ("A · Neuronal activity", "B · Astrocytic activity", "C · Purinergic signaling",
                                "D · Microglial and inflammatory activity", "E · Stress and recovery"):
                        pg.get_by_text(grp, exact=True).first.click()
                        pg.wait_for_timeout(4500)
                        check(pg, f"{tag}/{grp[0]}")
                    pg.locator('[data-testid="stMain"] button[data-variant="pills"]').filter(has_text="G1").first.click()
                    pg.wait_for_timeout(9000)
                    check(pg, tag + "/preset-G1")
                    radio(pg, "Difference")
                    pg.wait_for_timeout(8000)
                    check(pg, tag + "/difference")
                    radio(pg, "Recovery period")
                    pg.wait_for_timeout(6000)
                    check(pg, tag + "/recovery-window")
                elif key == "architecture":
                    check(pg, tag)
                    for extra in ("&focus=purinergic", "&conn=transmitters%3Eneurons%3Eon&link=D%3ENu", "&cpair=input%3E7", "&cpair=5%3E6", "&dvar=Nu", "&dvar=N1"):   # selection states
                        pg.goto(f"{base}{path}?theme={mode}{extra}")
                        settle(pg)
                        check(pg, tag + extra.split("=")[0])
                    pg.goto(f"{base}{path}?theme={mode}")                      # Section B: open two mechanisms and check them
                    settle(pg)
                    for title in ("A \u00b7 Model overview", "B \u00b7 Differential equations", "C \u00b7 Algebraic relations",
                                  "D \u00b7 Parameters", "E \u00b7 Initial conditions", "F \u00b7 Constants and input functions",
                                  "G \u00b7 Numerical methods", "H \u00b7 Assumptions and limitations"):     # Section E, all open
                        ex = pg.locator('[data-testid="stExpander"]').filter(has=pg.get_by_text(title, exact=True)).last
                        ex.scroll_into_view_if_needed()
                        ex.locator("summary").click()
                        pg.wait_for_timeout(1500)
                    check(pg, f"{tag}/sectionE")
                    pg.goto(f"{base}{path}?theme={mode}")
                    settle(pg)
                    for n, title in ((5, "Purinergic signaling"), (9, "Disabled and abstract model switches")):
                        ex = pg.locator('[data-testid="stExpander"]').filter(has_text=f"{n} \u00b7 {title}").first
                        ex.scroll_into_view_if_needed()
                        ex.locator("summary").click()
                        pg.wait_for_timeout(2500)
                        check(pg, f"{tag}/mechanism{n}")
                        ex.locator("summary").click()
                else:
                    check(pg, tag)
                pg.screenshot(path=str(out / f"{mode}_{w}_{key}.png"))
            pg.close()
    b.close()
print(f"\nTOTALS: {totals['states']} rendering states checked; {totals['katex']} typeset expressions; {totals['errors']} KaTeX errors; "
      f"{totals['raw']} raw-LaTeX / plain-notation findings; {totals['plots']} chart instances inspected")
print("\nFAILURES:" if fails else "\nOK: responsive rendering holds at 1440, 768 and 390 px in Dark and Light", *fails, sep="\n")
sys.exit(1 if fails else 0)
