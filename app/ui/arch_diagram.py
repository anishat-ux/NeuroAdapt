"""Cell-level diagram of the model (section A of the Model Architecture page).
The drawing is generated from `app.core.architecture`; nothing in it is typed twice:
  * panels / nodes / chips come from `DIAGRAM_GROUPS` (which variable belongs to which biological group),
  * every arrow is a `Segment`: a set of VERIFIED links of the dependency graph (`graph()`); an arrow that is not a verified link
    cannot be drawn, because the only way to draw one is to pass it through `architecture.segments()`,
  * the local arrows inside a panel are `local_links()`; the highlighted route of a selected link follows its own `link_routes()`.
All labels are typeset by the existing mathtext/KaTeX system (Streamlit renders the `$...$` inside the HTML nodes); no raw
identifier or LaTeX is shown. Two layouts (wide and tall) are emitted; CSS container queries pick one by the available width.
Positions are in viewBox units; nodes are HTML boxes placed with percentages, so the arrows (SVG) and the labels always align."""
from __future__ import annotations
import html
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple
from app.core import architecture as AR
from app.core import mathtext as MT
from app.core.variables import BY_NAME
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

Rect = Tuple[float, float, float, float]            # x, y, w, h (viewBox units)


@dataclass(frozen=True)
class Layout:
    key: str
    W: float
    H: float
    panels: Dict[str, Rect]
    nodes: Dict[str, Rect]                        # centre x, centre y, w, h  (states, hub, input)
    chip_area: Dict[str, Tuple[float, float, float]]   # panel -> (x, y, width) where derived chips flow
    chip: Tuple[float, float]                     # chip w, h
    title_h: float


def _node(cx, cy, w, h) -> Rect:
    return (cx, cy, w, h)


WIDE = Layout(
    "wide", 1000, 720,
    panels={"input": (40, 322, 170, 76), "transmitters": (40, 24, 240, 262), "astro": (330, 24, 330, 176),
            "neurons": (330, 250, 330, 232), "purinergic": (730, 40, 240, 260), "microglia": (730, 390, 240, 214),
            "plasticity": (40, 524, 620, 176)},
    nodes={"input": _node(115, 350, 150, 54), "D": _node(112, 140, 108, 62), "G": _node(208, 214, 108, 62),
           "Ca": _node(425, 120, 118, 62), "U": _node(566, 120, 104, 62), "neurons": _node(495, 366, 176, 70),
           "Nu": _node(796, 128, 96, 62), "Ad": _node(918, 128, 96, 62), "Mr": _node(788, 474, 96, 62),
           "Cy": _node(916, 474, 96, 62), "W1": _node(112, 606, 112, 62), "W2": _node(246, 606, 112, 62),
           "S": _node(404, 606, 108, 62), "R": _node(556, 606, 108, 62)},
    chip_area={"input": (60, 382, 140), "transmitters": (66, 246, 190), "neurons": (352, 412, 290), "purinergic": (748, 186, 210),
               "microglia": (760, 540, 190), "plasticity": (64, 660, 580)},
    chip=(42, 30), title_h=44)

TALL = Layout(
    "tall", 400, 1040,
    panels={"input": (10, 258, 380, 62), "transmitters": (10, 10, 187, 232), "astro": (203, 10, 187, 232),
            "neurons": (10, 340, 380, 222), "purinergic": (10, 586, 187, 250), "microglia": (203, 586, 187, 250),
            "plasticity": (10, 860, 380, 170)},
    nodes={"input": _node(150, 289, 180, 46), "D": _node(86, 108, 82, 58), "G": _node(122, 172, 82, 58),
           "Ca": _node(246, 108, 82, 58), "U": _node(334, 172, 82, 58), "neurons": _node(200, 446, 196, 66),
           "Nu": _node(56, 684, 76, 58), "Ad": _node(148, 684, 76, 58), "Mr": _node(252, 684, 76, 58),
           "Cy": _node(344, 684, 76, 58), "W1": _node(56, 936, 80, 56), "W2": _node(146, 936, 80, 56),
           "S": _node(246, 936, 80, 56), "R": _node(344, 936, 80, 56)},
    chip_area={"input": (300, 276, 80), "transmitters": (22, 211, 170), "neurons": (22, 504, 360), "purinergic": (22, 738, 170),
               "microglia": (215, 738, 170), "plasticity": (22, 980, 360)},
    chip=(40, 28), title_h=42)
LAYOUTS = (WIDE, TALL)


# ------------------------------------------------------------------------------------------------ geometry
def _box(n: Rect) -> Rect:
    cx, cy, w, h = n
    return (cx - w / 2, cy - h / 2, w, h)


def _clip(rect: Rect, c: Tuple[float, float], d: Tuple[float, float], pad: float = 0.0) -> Tuple[float, float]:
    """Point where the ray from `c` (inside or near `rect`) along `d` leaves the rectangle (slab method)."""
    x, y, w, h = rect
    ts = []
    for lo, hi, p, v in ((x - pad, x + w + pad, c[0], d[0]), (y - pad, y + h + pad, c[1], d[1])):
        if abs(v) > 1e-9:
            ts += [(lo - p) / v, (hi - p) / v]
    t = min((t for t in ts if t > 0), default=0.0)
    return (c[0] + d[0] * t, c[1] + d[1] * t)


def _anchor_rect(L: Layout, key: str) -> Rect:
    if key == AR.HUB:
        return _box(L.nodes[AR.HUB])
    if key == "input":
        return _box(L.nodes["input"])
    return L.panels[key]


def _center(r: Rect) -> Tuple[float, float]:
    return (r[0] + r[2] / 2, r[1] + r[3] / 2)


def _curve(L: Layout, a: str, b: str, off: float) -> Tuple[str, Tuple[float, float], float]:
    """SVG quadratic path from anchor a to anchor b, shifted sideways by `off`; also its midpoint and end angle (degrees)."""
    ra, rb = _anchor_rect(L, a), _anchor_rect(L, b)
    ca, cb = _center(ra), _center(rb)
    dx, dy = cb[0] - ca[0], cb[1] - ca[1]
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    # one fixed side per unordered pair, so that a->b and b->a separate instead of overlapping
    sx, sy = (-uy, ux) if a < b else (uy, -ux)
    p0c, p1c = (ca[0] + sx * off, ca[1] + sy * off), (cb[0] + sx * off, cb[1] + sy * off)
    p0 = _clip(ra, p0c, (ux, uy), pad=2)
    p1 = _clip(rb, p1c, (-ux, -uy), pad=2)
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    bow = 2.2 if n > 200 else 0.9          # short arrows between neighbouring panels bend less
    ctrl = (mid[0] + sx * off * bow, mid[1] + sy * off * bow)
    m = (0.25 * p0[0] + 0.5 * ctrl[0] + 0.25 * p1[0], 0.25 * p0[1] + 0.5 * ctrl[1] + 0.25 * p1[1])
    return f"M{p0[0]:.1f} {p0[1]:.1f} Q{ctrl[0]:.1f} {ctrl[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}", m, 0.0


def _offsets(segs: Sequence[AR.Segment]) -> Dict[str, float]:
    """Sideways offset of every segment: segments between the same two anchors (both directions, both statuses) are spread."""
    by_pair: Dict[Tuple[str, str], List[AR.Segment]] = {}
    for s in segs:
        by_pair.setdefault(tuple(sorted((s.origin, s.target))), []).append(s)
    out = {}
    for ss in by_pair.values():
        n = len(ss)
        for i, s in enumerate(sorted(ss, key=lambda s: (s.origin, not s.active))):
            out[s.key] = (i - (n - 1) / 2) * 14 if n > 1 else 0.0
    return out


def code(name: str) -> str:
    """Machine-readable id of a node for data attributes: the state's index (or `in` for the input). Engine names never
    appear anywhere in the markup, not even in attributes."""
    return "in" if name == AR.INPUT_NODE else str(STATE_NAMES.index(name))


def decode(c: str) -> str:
    return AR.INPUT_NODE if c == "in" else STATE_NAMES[int(c)]


def _family_var(group: str) -> str:
    return "accent" if group in ("input",) else f"f-{AR.GROUP_BY_KEY[group].family}"


_HUB_MATH = "$N_1,\\ N_2,\\ \\bar{N}$"
_INPUT_MATH = "$\\varepsilon(t),\\ A$"


# ------------------------------------------------------------------------------------------------ cell illustrations
def _pt(cx, cy, r, ang):
    return cx + r * math.cos(ang), cy + r * math.sin(ang)


def _neuron(cx, cy, s, flip=1) -> str:
    """Stylised neuron: soma, five dendrites with side branches, one axon."""
    d = [f'<circle cx="{cx}" cy="{cy}" r="{13 * s:.1f}" class="cellbody"/>']
    for k, a in enumerate((-2.5, -1.95, -1.3, -0.7, 3.4)):
        x1, y1 = _pt(cx, cy, 13 * s, a)
        x2, y2 = _pt(cx, cy, 52 * s, a + 0.12 * flip)
        xm, ym = _pt(cx, cy, 30 * s, a - 0.2 * flip)
        d.append(f'<path d="M{x1:.1f} {y1:.1f} Q{xm:.1f} {ym:.1f} {x2:.1f} {y2:.1f}" class="proc"/>')
        bx, by = _pt(cx, cy, 36 * s, a - 0.05)
        ex, ey = _pt(bx, by, 17 * s, a + 0.7)
        d.append(f'<path d="M{bx:.1f} {by:.1f} L{ex:.1f} {ey:.1f}" class="proc thin"/>')
    ax, ay = _pt(cx, cy, 13 * s, 1.57)
    d.append(f'<path d="M{ax:.1f} {ay:.1f} Q{cx + 20 * s * flip:.1f} {cy + 38 * s:.1f} {cx:.1f} {cy + 66 * s:.1f}" class="proc"/>')
    d.append(f'<circle cx="{cx}" cy="{cy + 66 * s:.1f}" r="{3.5 * s:.1f}" class="cellbody"/>')
    return "".join(d)


def _astrocyte(cx, cy, s) -> str:
    d = [f'<circle cx="{cx}" cy="{cy}" r="{12 * s:.1f}" class="cellbody"/>']
    for k in range(9):
        a = k * 2 * math.pi / 9 + 0.3
        r = (46 + 14 * (k % 3)) * s
        x2, y2 = _pt(cx, cy, r, a)
        xm, ym = _pt(cx, cy, r * 0.55, a + 0.18)
        d.append(f'<path d="M{cx} {cy} Q{xm:.1f} {ym:.1f} {x2:.1f} {y2:.1f}" class="proc"/>')
        for da in (-0.5, 0.5):
            bx, by = _pt(cx, cy, r * 0.62, a + 0.1)
            ex, ey = _pt(bx, by, r * 0.34, a + da)
            d.append(f'<path d="M{bx:.1f} {by:.1f} L{ex:.1f} {ey:.1f}" class="proc thin"/>')
    return "".join(d)


def _microglia(cx, cy, s) -> str:
    d = [f'<ellipse cx="{cx}" cy="{cy}" rx="{9 * s:.1f}" ry="{12 * s:.1f}" class="cellbody"/>']
    for k in range(6):
        a = k * math.pi / 3 + 0.5
        x2, y2 = _pt(cx, cy, 40 * s, a)
        xm, ym = _pt(cx, cy, 22 * s, a + 0.35)
        d.append(f'<path d="M{cx} {cy} Q{xm:.1f} {ym:.1f} {x2:.1f} {y2:.1f}" class="proc"/>')
        for da in (-0.55, 0.55):
            ex, ey = _pt(x2, y2, 11 * s, a + da)
            d.append(f'<path d="M{x2:.1f} {y2:.1f} L{ex:.1f} {ey:.1f}" class="proc thin"/>')
    return "".join(d)


def _spine(cx, cy, s) -> str:
    return (f'<path d="M{cx} {cy + 26 * s:.1f} Q{cx - 5 * s:.1f} {cy + 10 * s:.1f} {cx} {cy}" class="proc"/>'
            f'<ellipse cx="{cx}" cy="{cy - 5 * s:.1f}" rx="{9 * s:.1f}" ry="{7 * s:.1f}" class="cellbody"/>')


def _dots(rect: Rect, seed: int, n: int, avoid: Sequence[Rect], kinds: int = 2) -> str:
    """Deterministic scattered dots (extracellular molecules) that stay clear of the labelled nodes."""
    x, y, w, h = rect
    out, state, tries = [], seed, 0
    while len(out) < n and tries < 400:
        tries += 1
        state = (state * 1103515245 + 12345) % 2147483648
        px = x + 12 + (state % 1000) / 1000 * (w - 24)
        state = (state * 1103515245 + 12345) % 2147483648
        py = y + 40 + (state % 1000) / 1000 * (h - 52)
        if any(a[0] - 8 <= px <= a[0] + a[2] + 8 and a[1] - 8 <= py <= a[1] + a[3] + 8 for a in avoid):
            continue
        k = len(out) % kinds
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{(3.2, 2.2, 4.2)[(len(out) // kinds) % 3]}" class="dot k{k}"/>')
    return "".join(out)


# ------------------------------------------------------------------------------------------------ drawing
def _illustration(L: Layout, g: str) -> str:
    x, y, w, h = L.panels[g]
    s = 1.0 if L.key == "wide" else 0.8
    avoid = [_box(n) for k, n in L.nodes.items() if k in AR.GROUP_BY_KEY[g].states or (g == "neurons" and k == AR.HUB)] \
        if g in AR.GROUP_BY_KEY else []
    if g == "neurons":
        cy = y + 136 if L.key == "wide" else y + 118
        return (f'<g class="ill">{_neuron(x + (62 if L.key == "wide" else 54), cy - 12, 0.95 * s)}'
                f'{_neuron(x + w - (62 if L.key == "wide" else 54), cy - 12, 0.95 * s, -1)}</g>')
    if g == "astro":
        cx = x + w / 2
        return f'<g class="ill">{_astrocyte(cx, y + h / 2 + 14, 1.0 * s)}</g>'
    if g == "microglia":
        return f'<g class="ill">{_microglia(x + w / 2, y + h * 0.66, 1.1 * s)}</g>'
    if g == "transmitters":
        return f'<g class="ill">{_dots(L.panels[g], 7, 16, avoid + [(L.chip_area[g][0] - 4, L.chip_area[g][1] - 4, L.chip_area[g][2] + 8, 40)])}</g>'
    if g == "purinergic":
        return f'<g class="ill">{_dots(L.panels[g], 11, 14, avoid + [(L.chip_area[g][0] - 4, L.chip_area[g][1] - 4, L.chip_area[g][2] + 8, 74)], 2)}</g>'
    if g == "plasticity":
        ws = [_box(L.nodes["W1"]), _box(L.nodes["W2"])]
        return '<g class="ill">' + "".join(_spine(r[0] + r[2] / 2, r[1] - 12, s) for r in ws) + "</g>"
    return ""


def _chip_rects(L: Layout, g: str, names: Sequence[str]) -> List[Tuple[str, Rect]]:
    if not names:
        return []
    x0, y0, width = L.chip_area[g]
    cw, ch = L.chip
    out, x, y = [], x0, y0
    for n in names:
        if x + cw > x0 + width + 0.1:
            x, y = x0, y + ch + 5
        out.append((n, (x, y, cw, ch)))
        x += cw + 5
    return out


def _pct(L: Layout, r: Rect) -> str:
    x, y, w, h = r
    return f"left:{x / L.W * 100:.3f}%;top:{y / L.H * 100:.3f}%;width:{w / L.W * 100:.3f}%;height:{h / L.H * 100:.3f}%"


def _md(inner: str) -> str:
    """Markdown fragment inside an HTML box: blank lines let Streamlit parse the math."""
    return f"\n\n{inner}\n\n"


def _tip(text: str) -> str:
    return html.escape(text, quote=True)


def _state_node(L: Layout, n: str, cls: str) -> str:
    return (f'<div class="nd {cls}" style="{_pct(L, _box(L.nodes[n]))};--c:var(--na-f-{BY_NAME[n].family})" '
            f'title="{_tip(AR.plain_label(n))}">{_md(MT.inline(n))}<div class="cap">{html.escape(AR.NODE_CAPTION[n])}</div>\n\n</div>')


def _hub_node(L: Layout, cls: str) -> str:
    return (f'<div class="nd hub {cls}" style="{_pct(L, _box(L.nodes[AR.HUB]))};--c:var(--na-f-{AR.GROUP_BY_KEY["neurons"].family})" '
            f'title="Neuronal activity: an intermediate quantity computed from the state, not a state variable">'
            f'{_md(_HUB_MATH)}<div class="cap">Neuronal activity <i>(mediator)</i></div>\n\n</div>')


def _input_node(L: Layout, cls: str) -> str:
    return (f'<div class="nd ext {cls}" style="{_pct(L, _box(L.nodes["input"]))}" title="External protocol input">'
            f'{_md(_INPUT_MATH)}<div class="cap">Protocol input</div>\n\n</div>')


def _chip(L: Layout, name: str, rect: Rect, group: str, cls: str = "") -> str:
    colour = f"var(--na-f-{AR.GROUP_BY_KEY[group].family})" if group in AR.GROUP_BY_KEY else "var(--na-accent)"
    return (f'<div class="dq {cls}" style="{_pct(L, rect)};--c:{colour}" title="{_tip(AR.plain_label(name) + " (derived quantity)")}">'
            f'{_md(MT.inline(name))}</div>')


def _badge(L: Layout, seg: AR.Segment, mid: Tuple[float, float], cls: str) -> str:
    sw = ", ".join(f"{MT.inline(s)} $= 0$" for s in seg.switches)
    w, h = (124, 40) if L.key == "wide" else (110, 40)
    rect = (mid[0] - w / 2, mid[1] - h / 2, w, h)
    return (f'<div class="bd {cls}" style="{_pct(L, rect)}" title="Present in the equations, disabled in the Reference">'
            f'<div class="bt">Disabled in the Reference</div>{_md(sw)}</div>')


def _local_path(L: Layout, link: dict, k: int, n: int) -> Tuple[str, str]:
    a, b = _box(L.nodes[link["source"]]), _box(L.nodes[link["destination"]])
    ca, cb = _center(a), _center(b)
    dx, dy = cb[0] - ca[0], cb[1] - ca[1]
    d = math.hypot(dx, dy) or 1
    ux, uy = dx / d, dy / d
    off = (k - (n - 1) / 2) * 12 if n > 1 else 0
    sx, sy = -uy * off, ux * off
    p0 = _clip(a, (ca[0] + sx, ca[1] + sy), (ux, uy), 2)
    p1 = _clip(b, (cb[0] + sx, cb[1] + sy), (-ux, -uy), 2)
    return f"M{p0[0]:.1f} {p0[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f}", f"{code(link['source'])}>{code(link['destination'])}"


def _node_center(L: Layout, name: str) -> Tuple[float, float]:
    key = AR.HUB if name == AR.HUB else name
    return (L.nodes[key][0], L.nodes[key][1])


def _route_path(L: Layout, link: dict, route: Tuple[str, ...]) -> str:
    """Highlighted route of one verified link through the actual nodes (source -> [mediator] -> destination)."""
    pts = [_node_center(L, link["source"])]
    if AR.HUB in route[1:-1]:
        pts.append(_node_center(L, AR.HUB))
    pts.append(_node_center(L, link["destination"]))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for p, q in zip(pts, pts[1:]):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        d += f" Q{mx + (q[1] - p[1]) * 0.12:.1f} {my - (q[0] - p[0]) * 0.12:.1f} {q[0]:.1f} {q[1]:.1f}"
    return d


def render_layout(L: Layout, focus: str = "all", selected: Optional[Tuple[str, str]] = None,
                  selected_segment: Optional[str] = None) -> str:
    """One layout as a markdown/HTML fragment. `focus` is a group key or 'all'; `selected` is a verified link (source,
    destination); `selected_segment` a Segment.key."""
    segs = AR.segments()
    offs = _offsets(segs)
    sel_link = AR.link(*selected) if selected else None
    sel_routes = AR.link_routes(sel_link) if sel_link else []
    sel_pairs = {(o, t) for r in sel_routes for o, t in zip(r, r[1:])}
    dim_all = bool(selected or selected_segment or focus != "all")
    svg: List[str] = []
    defs = []
    for fam in sorted({f"f-{g.family}" for g in AR.DIAGRAM_GROUPS} | {"accent"}):
        defs.append(f'<marker id="ah-{L.key}-{fam}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
                    f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" style="fill:var(--na-{fam})"/></marker>')
    svg.append("<defs>" + "".join(defs) + "</defs>")
    # panels and illustrations
    for g in AR.DIAGRAM_GROUPS:
        x, y, w, h = L.panels[g.key]
        dim = focus not in ("all", g.key)
        svg.append(f'<g class="pnl{" dim" if dim else ""}" style="--c:var(--na-f-{g.family})">'
                   f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="pbg"/>{_illustration(L, g.key)}</g>')
    # arrows between panels
    mids: Dict[str, Tuple[float, float]] = {}
    drawn: List[AR.Segment] = []
    for s in segs:
        if L.key == "tall":
            # stacked single column: drawing all 20 arrows would run through the panels, so only the arrows of the selected
            # group / connection / link are drawn (the full set is listed in the inspector and the disabled summary)
            wanted = ((selected in s.links) if selected else (selected_segment == s.key) if selected_segment
                      else (focus != "all" and focus in (s.origin, s.target)))
            if not wanted:
                continue
        drawn.append(s)
        d, m, _ = _curve(L, s.origin, s.target, offs[s.key])
        mids[s.key] = m
        fam = _family_var(s.origin if s.origin != AR.HUB else "neurons")
        touches = focus == "all" or focus in (s.origin, s.target)
        on_sel = (s.origin, s.target) in sel_pairs and (selected in s.links)
        is_seg = selected_segment == s.key
        cls = ["seg", "on" if s.active else "off"]
        if on_sel or is_seg:
            cls.append("hl")
        elif dim_all and not (touches and focus != "all" and not (selected or selected_segment)):
            cls.append("dim")
        links = ";".join(f"{code(a)}>{code(b)}" for a, b in s.links)
        svg.append(f'<path d="{d}" class="{" ".join(cls)}" data-key="{s.key}" data-links="{links}" '
                   f'style="--c:var(--na-{fam});marker-end:url(#ah-{L.key}-{fam})"/>')
    # local arrows inside panels
    loc = AR.local_links()
    groups: Dict[Tuple[str, str], List[dict]] = {}
    for lk in loc:
        groups.setdefault(tuple(sorted((lk["source"], lk["destination"]))), []).append(lk)
    for lst in groups.values():
        for k, lk in enumerate(lst):
            d, key = _local_path(L, lk, k, len(lst))
            g = AR.GROUP_OF[lk["source"]]
            fam = _family_var(g)
            cls = ["seg", "loc", "on" if lk["active"] else "off"]
            if selected == (lk["source"], lk["destination"]):
                cls.append("hl")
            elif dim_all and not (focus == g and not selected):
                cls.append("dim")
            svg.append(f'<path d="{d}" class="{" ".join(cls)}" data-key="local:{key}" data-links="{key}" '
                       f'style="--c:var(--na-{fam});marker-end:url(#ah-{L.key}-{fam})"/>')
    # highlighted node-level route of the selected link
    if sel_link:
        for r in (sel_routes if not AR.link_is_local(sel_link) else []):
            svg.append(f'<path d="{_route_path(L, sel_link, r)}" class="route" data-links="{code(selected[0])}>{code(selected[1])}"/>')
    root_cls = "na-arch " + L.key
    parts = [f'<div class="{root_cls}" data-focus="{focus}" data-selected="{"1" if (selected or selected_segment) else "0"}" '
             f'style="aspect-ratio:{L.W:g}/{L.H:g}">'
             f'<svg viewBox="0 0 {L.W:g} {L.H:g}" preserveAspectRatio="xMidYMid meet" role="img" '
             f'aria-label="Cell-level diagram of the model: groups of cells and signals with the verified dependencies between them">'
             + "".join(svg) + "</svg>"]
    # titles
    for g in AR.DIAGRAM_GROUPS:
        x, y, w, h = L.panels[g.key]
        dim = " dim" if focus not in ("all", g.key) else ""
        parts.append(f'<div class="pt{dim}" style="{_pct(L, (x + 12, y + 8, w - 24, L.title_h))};--c:var(--na-f-{g.family})">'
                     f'{html.escape(g.title)}</div>')
    # nodes
    sel_nodes = set()
    if sel_link:
        sel_nodes = {sel_link["source"], sel_link["destination"]} | ({AR.HUB} if sel_link["via_hub"] else set())
    for n in STATE_NAMES:
        g = AR.GROUP_OF[n]
        cls = "sel" if n in sel_nodes else ("dim" if focus not in ("all", g) or (sel_link and n not in sel_nodes) else "")
        parts.append(_state_node(L, n, cls))
    parts.append(_hub_node(L, "sel" if AR.HUB in sel_nodes else ("dim" if focus not in ("all", "neurons") or sel_link else "")))
    parts.append(_input_node(L, "sel" if AR.INPUT_NODE in sel_nodes else ("dim" if focus != "all" or sel_link else "")))
    # derived chips
    for g in AR.DIAGRAM_GROUPS:
        for n, r in _chip_rects(L, g.key, [d for d in g.derived if d != "r" or g.key == "neurons"]):
            dim = "dim" if focus not in ("all", g.key) or sel_link else ""
            parts.append(_chip(L, n, r, g.key, dim))
    parts.append(_chip(L, "u", (L.chip_area["input"][0], L.chip_area["input"][1], L.chip[0], L.chip[1]), "input",
                       "dim" if sel_link or focus != "all" else ""))
    # disabled-connection badges
    for s in drawn:
        if not s.active:
            dim = "dim" if (selected or selected_segment) and not (selected in s.links or selected_segment == s.key) else ""
            parts.append(_badge(L, s, mids[s.key], dim))
    parts.append("</div>")
    return "".join(parts)


def render(focus: str = "all", selected: Optional[Tuple[str, str]] = None, selected_segment: Optional[str] = None) -> str:
    """Both layouts inside one container-query wrapper (CSS shows the wide one, or the tall one on narrow containers)."""
    hint = ('<div class="na-arch-hint">Narrow screen: choose a group or a connection above and its arrows are drawn here. '
            'The full list of connections, including the disabled ones, is below the diagram.</div>')
    return ('<div class="na-arch-wrap">' + hint + "".join(render_layout(L, focus, selected, selected_segment) for L in LAYOUTS) + "</div>")
