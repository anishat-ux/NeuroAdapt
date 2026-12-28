"""User-defined display names (aliases) for selected model identifiers. Presentation only.

The engine, the equations, the registry, exported CSV columns, JSON keys and reproducibility records keep the canonical
identifiers (`V_G`, `K_G`, `G`, `k_G`, `tau_p`, `T_int`). Only labels shown in the interface use the alias: sliders,
parameter labels, tooltips, chart titles and legends, the circuit, experiment controls and the Architecture inspector.
Equations and Model Architecture formulas stay in their original mathematical notation; wherever an equation is shown,
`mathtext.alias_note` adds a reference from the display name back to the equation symbol.

The aliases are display names chosen by the project author. They are NOT new scientific terminology and carry no
biological interpretation of their own; the meaning of each quantity is the one already defined by the engine.

Pure data: no imports from the rest of the app, so `mathtext` can import it without a cycle.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple


@dataclass(frozen=True)
class Alias:
    canonical: str   # engine identifier, unchanged everywhere in the model, data and exports
    alias: str       # display name as plain text (widgets that cannot typeset math, data dictionaries)
    tex: str         # display name as KaTeX (upright, like the app's other multi-letter names; subscripts where written)
    unicode: str     # display name for the circuit canvas (no KaTeX there)
    kind: str        # what the identifier is in the engine (adjustability is NOT changed by an alias)
    note: str = ""   # disambiguation shown with the alias, if needed (no interpretation of the name)


ALIASES: Tuple[Alias, ...] = (
    Alias("V_G", "mxG", r"\mathrm{mxG}", "mxG", "model parameter (adjustable)"),
    Alias("K_G", "Gu_hS", r"\mathrm{Gu}_{\mathrm{hS}}", "Gu\u2095\u209b", "model parameter (adjustable)"),
    Alias("G", "exG", r"\mathrm{exG}", "exG", "state variable"),
    Alias("k_G", "GL", r"\mathrm{GL}", "GL", "model parameter (frozen, not adjustable)"),
    Alias("tau_p", "pD", r"\mathrm{pD}", "pD", "protocol input (adjustable)",
          "pD (pulse duration, hours) is not the dopamine variable [[D]], which keeps its own name."),
    Alias("T_int", "p_int", r"p_{\mathrm{int}}", "p\u1d62\u2099\u209c", "protocol input (adjustable)"),
)

#: Display wording of engine-registry descriptions that mention an aliased symbol in plain text. The registry itself
#: (`neuroadapt_model.registry`) keeps its canonical description; only the text shown to users is reworded.
DESCRIPTION_WORDING: Dict[str, Tuple[str, str]] = {
    "K_G": ("relative to baseline G", "relative to baseline exG"),
}

BY_CANONICAL: Dict[str, Alias] = {a.canonical: a for a in ALIASES}
BY_ALIAS: Dict[str, Alias] = {a.alias: a for a in ALIASES}


def alias_of(name: str) -> Optional[str]:
    """Plain-text display name of an engine identifier, or None if it has no alias."""
    a = BY_CANONICAL.get(name)
    return a.alias if a else None


def tex_of(name: str) -> Optional[str]:
    """KaTeX of the display name, or None if the identifier has no alias."""
    a = BY_CANONICAL.get(name)
    return a.tex if a else None


def canonical_of(alias: str) -> str:
    """Engine identifier behind a display name (KeyError for an unknown alias)."""
    return BY_ALIAS[alias].canonical


def display_description(name: str, text: str) -> str:
    """Registry description `text` of `name` as shown to users (display names applied); unchanged when there is no rule."""
    rule = DESCRIPTION_WORDING.get(name)
    return text.replace(rule[0], rule[1]) if rule else text


def circuit_labels() -> Dict[str, str]:
    """Display names for the circuit canvas, keyed by engine identifier."""
    return {a.canonical: a.unicode for a in ALIASES}
