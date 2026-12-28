"""Numerical facts about the frozen engine that the architecture page and its tests rely on. READ-ONLY: the engine is called,
never modified, and nothing here changes a model value. This file lives in `tests/` (not `app/`) because application code must
call the engine, not import its equations (tests/test_app_bridge.py); the app reads the result from the artifact
`app/docs/dependency_verification.json`, which `tests/test_architecture.py` regenerates and compares.
    python tests/verification.py --write      # rewrite the artifact
`sample_states()` is the set of states at which the equation terms and the dependency graph are verified (rest, mid-pulse,
displaced, stressed and a deliberately "hot" state in which every positive-part threshold is exceeded, so no term is silent by
accident). `dependency_pairs()` measures which state X changes which state Y's time derivative by perturbing X, the numerical
Jacobian structure that `equation_terms.edges()` must reproduce."""
from __future__ import annotations
from functools import lru_cache
from typing import List, Set, Tuple
import numpy as np
import sys
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core import engine_bridge as eb  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

A_REFERENCE = 2.0
#: Contested switches turned ON (and M_bias != 0) so that terms and dependencies that are 0 in the Reference can be exercised.
SWITCHES_ON = dict(rho_A=1.5, gamma_A2A=0.4, iota_C=0.3, psi2=0.2, M=0.3)


def sample_states():
    """(engine, baseline, [(state vector, eps)]): eight (state, input) points."""
    eng = eb.load_engine()
    base = eng.cal.baseline()
    x0 = np.array(base.x, float)
    pts = [(x0.copy(), 0.0), (x0.copy(), 1.0)]
    for scale in (1.7, 3.0):
        x = x0 * np.array([1, scale, 1, scale, scale, 1, 1, 0.8, 1.1, 0.9, 1, 1], float)
        for name, val in (("Mr", 0.1 * scale), ("Cy", 0.2 * scale), ("S", 0.5 * scale), ("D", 1 + scale), ("Ca", 0.3 * scale)):
            x[STATE_NAMES.index(name)] = val
        pts += [(x, 0.0), (x, 1.0)]
    hot = x0.copy()
    for name, val in (("D", 4.0), ("G", 3.5), ("Ca", 0.6), ("Nu", 3.0), ("Ad", 2.5), ("Mr", 0.5), ("Cy", 1.5), ("U", 0.8),
                      ("W1", 1.5), ("W2", 1.4), ("S", 3.0), ("R", 0.4)):
        hot[STATE_NAMES.index(name)] = val
    pts += [(hot, 1.0), (hot, 0.0)]
    return eng, base, pts


def reference_model(switches_on: bool = False):
    eng = eb.load_engine()
    return replace_params(eng.mp, **SWITCHES_ON) if switches_on else eng.mp


@lru_cache(maxsize=2)
def dependency_pairs(switches_on: bool) -> Tuple[Tuple[str, str], ...]:
    """Pairs for the frozen Reference (`False`) or with every contested switch on (`True`)."""
    return pairs_for(reference_model(switches_on))


def pairs_for(mp) -> Tuple[Tuple[str, str], ...]:
    """(source state, destination state) pairs, source != destination, for which perturbing the source changes the destination's
    derivative anywhere in `sample_states()`, for the model parameters `mp`."""
    eng, base, pts = sample_states()
    dv = eng.cal.derived
    pairs: Set[Tuple[str, str]] = set()
    for x, eps in pts:
        ref = np.array(rhs(list(x), eps, A_REFERENCE, mp, dv, base.N1, base.N2))
        for j, src in enumerate(STATE_NAMES):
            x2 = list(x)
            x2[j] = x2[j] * (1 + 1e-3) + 1e-4
            d = np.array(rhs(x2, eps, A_REFERENCE, mp, dv, base.N1, base.N2)) - ref
            for i, dst in enumerate(STATE_NAMES):
                if i != j and abs(d[i]) > 1e-9 * (1 + abs(ref[i])):
                    pairs.add((src, dst))
    return tuple(sorted(pairs))


def dependency_summary() -> dict:
    structural, active = dependency_pairs(True), dependency_pairs(False)
    return {"structural": len(structural), "active": len(active),
            "silenced": sorted(set(structural) - set(active)), "method": "numerical perturbation of the engine's right-hand side"}


ARTIFACT = ROOT / "app" / "docs" / "dependency_verification.json"


def artifact() -> dict:
    """The dependency structure measured on the frozen engine, as stored for the application."""
    return {"method": "Each state is perturbed (relative 1e-3 plus 1e-4) at 8 sample states and the change of every other "
                      "state's derivative is compared with a 1e-9 relative threshold.",
            "sample_states": len(sample_states()[2]), "A": A_REFERENCE, "switches_on": SWITCHES_ON,
            "config_hash": eb.load_engine().config_hash,
            "structural_pairs": [list(p) for p in dependency_pairs(True)],
            "active_pairs": [list(p) for p in dependency_pairs(False)]}


if __name__ == "__main__":
    if "--write" in sys.argv:
        ARTIFACT.write_text(json.dumps(artifact(), indent=1) + "\n")
        print("wrote", ARTIFACT)
