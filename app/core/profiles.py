"""Experimental parameter profiles: the five primary profiles and researcher-defined Custom Brain profiles.

Pure Python (no Streamlit). A profile is a complete, explicit set of the 16 adjustable model parameters plus M_bias.
Nothing here simulates: a profile is turned into an `engine_bridge.RunRequest`, and the frozen engine stays the only
source of model behaviour.

Profiles
  reference      The Reference. Values are read from the frozen `configs/reference.yaml` through the engine (never from a
                 profile file), and the file `profiles/primary/reference.json` only records where they come from and the
                 config hash. It cannot be edited or saved. The Reference is a fixed mathematical baseline configuration,
                 not a clinically verified normal human brain.
  bd_inspired, mdd_inspired, scz_inspired, adhd_inspired
                 Hypothetical exploratory configurations, not representations of diagnosed individuals and not clinically
                 validated. They are NOT YET PARAMETERIZED: every value equals the Reference. Evidence-informed candidate
                 directions from the supplied literature review are recorded as metadata and are NOT applied.
  custom         Researcher-named Custom Brain profiles, saved under `profiles/custom/`. Not associated with any diagnosis.
                 Only custom profiles may set M_bias (an abstract circuit-bias parameter, not a diagnosis-specific mechanism).

Isolation: a `Profile` is immutable (frozen dataclass, read-only value mapping); edits produce a new object; `snapshot()`
returns an independent deep copy for storing with an experiment. Saving never happens implicitly: a primary preset is
overwritten only with `confirm_overwrite=True` (the previous file is kept in `profiles/primary/history/`), the Reference is
never written, and an existing custom profile is replaced only with `overwrite=True`.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from types import MappingProxyType
from typing import Dict, List, Mapping, Optional, Tuple

from . import engine_bridge as eb
from neuroadapt_model.registry import REGISTRY  # noqa: E402

SCHEMA = "neuroadapt-profile/1"
PROFILE_DIR = eb.ROOT / "profiles"
PRIMARY_KEYS: Tuple[str, ...] = ("reference", "bd_inspired", "mdd_inspired", "scz_inspired", "adhd_inspired")
REFERENCE_KEY = "reference"
CUSTOM_BRAIN_KEY = "custom_brain"           # the unsaved Custom Brain working profile (starts at the Reference)
#: The locked protocol of the primary five-condition comparison (identical stimulation for all five).
PRIMARY_PROTOCOL = "A-secondary"

#: The adjustable parameters, grouped by their mathematical/biological role in the equations. Exactly the existing
#: adjustable set (`engine_bridge.ADJUSTABLE_MODEL_PARAMS`) plus M_bias; no frozen parameter is made adjustable.
#: There is no neuronal group: no neuronal parameter is adjustable (kappa_N, beta1, beta2 ... are frozen).
CATEGORIES: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("Astrocytic parameters", ("V_G", "K_G", "phi_Ca", "tau_Ca")),
    ("Purinergic signaling", ("a_N", "k_E", "k_Ad", "r7")),
    ("Microglial parameters", ("s_M", "k_X7", "k_Cy", "k_off")),
    ("Synaptic plasticity", ("eta1", "eta2", "kappa1", "lambda2")),
)
MODEL_PARAMS: Tuple[str, ...] = tuple(p for _, ps in CATEGORIES for p in ps)
OTHER_CATEGORY = "Other model parameters"   # M_bias only (Custom Brain only)
assert set(MODEL_PARAMS) == set(eb.ADJUSTABLE_MODEL_PARAMS) and len(MODEL_PARAMS) == 16, "categories != adjustable set"

#: Words that would associate a custom profile with a diagnosis (custom profiles must not be).
_DIAGNOSIS_WORDS = re.compile(r"\b(bd|bipolar|mdd|depress\w*|schizo\w*|scz|adhd|attention[- ]deficit|mania|manic|psychos\w*|"
                              r"psychotic|disorder\w*|patient\w*)\b", re.I)
REVIEW_DOCUMENT = "_NeuroAdapt_Scientific_Literature_Review_and_Evi.pdf"

#: How an APPLIED numerical value was obtained. A literature-supported DIRECTION never makes a value evidence-based on its
#: own: a value is classified only by the researcher, the default for any new value is `exploratory_assumption`, and the
#: evidence-based classes require a stated justification and source.
VALUE_BASIS: Dict[str, str] = {
    "directly_measured": "measured directly for this model quantity (requires justification and source)",
    "literature_derived": "derived from a published quantitative result (requires justification and source)",
    "estimated": "estimated by a stated method, e.g. fitting or sensitivity analysis (requires justification)",
    "exploratory_assumption": "exploratory modeling assumption; not derived from data",
}
EVIDENCE_BASES = frozenset({"directly_measured", "literature_derived"})
CONFIDENCE = ("high", "moderate", "low", "unassessed")
DEFAULT_JUSTIFICATION = "Researcher-set exploratory value; no quantitative justification recorded."
CITATION_STATUS = ("cited in the user-supplied Consensus literature review; not independently retrieved or verified")


class ProfileError(ValueError):
    """Invalid profile content or a refused save."""


def bounds(param: str) -> Tuple[float, float]:
    """Allowed range: the registered sampling window, i.e. exactly the existing slider bounds."""
    lo, hi = REGISTRY[param].sample_range
    return float(lo), float(hi)


def reference_values() -> Dict[str, float]:
    """The 16 adjustable parameters at their frozen Reference values (read from the engine, `configs/reference.yaml`)."""
    mp = eb.load_engine().mp
    return {p: float(getattr(mp, p)) for p in MODEL_PARAMS}


@dataclass(frozen=True)
class Profile:
    key: str
    name: str
    kind: str                                   # 'reference' | 'primary' | 'custom'
    description: str
    values: Mapping[str, float]                 # all 16 adjustable parameters, explicit
    M_bias: float = 0.0
    hypothetical: bool = True
    evidence_status: str = ""                   # summary of the literature situation for this profile
    #: research hypotheses: biological finding + proposed direction (NOT applied; no value)
    candidate_directions: Tuple[Mapping, ...] = ()
    notes: str = ""
    meta: Mapping[str, object] = field(default_factory=dict)
    #: one record per APPLIED value that differs from the Reference: value, basis, justification, sources, confidence
    parameter_settings: Tuple[Mapping, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "values", MappingProxyType({p: float(self.values[p]) for p in MODEL_PARAMS}
                                                            if set(self.values) == set(MODEL_PARAMS) else dict(self.values)))
        object.__setattr__(self, "candidate_directions", tuple(MappingProxyType(dict(c)) for c in self.candidate_directions))
        object.__setattr__(self, "meta", MappingProxyType(dict(self.meta)))
        object.__setattr__(self, "parameter_settings",
                           tuple(MappingProxyType(dict(c, sources=tuple(c.get("sources", ())),
                                                       limitations=tuple(c.get("limitations", ()))))
                                 for c in self.parameter_settings))
        validate(self)

    # ---- derived facts
    @property
    def is_reference(self) -> bool:
        return self.kind == "reference"

    @property
    def editable(self) -> bool:
        return not self.is_reference

    @property
    def allows_m_bias(self) -> bool:
        return self.kind == "custom"

    @property
    def parameterized(self) -> bool:
        """True when at least one value differs from the Reference (derived from the values, never stored)."""
        return not self.is_reference and bool(self.changed_vs_reference())

    def setting(self, param: str) -> Optional[Mapping]:
        return next((c for c in self.parameter_settings if c["parameter"] == param), None)

    @property
    def parameterization_status(self) -> str:
        """Plain summary derived from the applied values and their recorded basis."""
        if self.is_reference:
            return "Reference (frozen defaults)"
        if not self.parameterized:
            return "unparameterized: every value equals the Reference"
        by = {}
        for c in self.parameter_settings:
            by.setdefault(c["value_basis"], []).append(c["parameter"])
        parts = [f"{b.replace('_', ' ')}: {', '.join(ps)}" for b, ps in sorted(by.items())]
        return f"parameterized: {len(self.parameter_settings)} value(s) differ from the Reference ({'; '.join(parts)})"

    @property
    def status_note(self) -> str:
        if self.kind != "primary":
            return ""
        if not self.parameterized:
            return ("NOT YET PARAMETERIZED: every parameter value equals the Reference. The candidate directions are research "
                    "hypotheses recorded for later investigation and are NOT applied. Identical outputs to the Reference would "
                    "not establish biological equivalence.")
        return ("PARAMETERIZED: the values listed under the applied parameter settings differ from the Reference, each with its "
                "own recorded basis. A literature-supported direction does not make a numerical value evidence-based; a value "
                "marked 'exploratory assumption' is a modeling choice, not a finding.")

    def changed_vs_reference(self) -> Dict[str, Tuple[float, float]]:
        """{param: (Reference value, profile value)} for every value that differs (M_bias included)."""
        ref = reference_values()
        out = {p: (ref[p], v) for p, v in self.values.items() if v != ref[p]}
        if self.M_bias != 0.0:
            out["M"] = (0.0, self.M_bias)
        return out

    def with_values(self, values: Optional[Mapping[str, float]] = None, M_bias: Optional[float] = None) -> "Profile":
        """A NEW profile with some values changed (this one is untouched). Validated like any profile."""
        new = dict(self.values)
        new.update({k: float(v) for k, v in (values or {}).items()})
        m = self.M_bias if M_bias is None else float(M_bias)
        return self._rebuild(new, m, _settings_for(self, new, m))

    def with_setting_metadata(self, param: str, **fields) -> "Profile":
        """A NEW profile whose record for the applied value of `param` carries the given basis/justification/sources/
        confidence/limitations. The value itself cannot be changed here."""
        allowed = {"value_basis", "justification", "sources", "confidence", "limitations", "finding", "proposed_direction"}
        bad = set(fields) - allowed
        if bad:
            raise ProfileError("cannot set: " + ", ".join(sorted(bad)))
        if self.setting(param) is None:
            raise ProfileError(f"{param} has no applied value that differs from the Reference")
        settings = [dict(c, **fields) if c["parameter"] == param else dict(c) for c in self.parameter_settings]
        return self._rebuild(dict(self.values), self.M_bias, settings)

    def _rebuild(self, values, M_bias, settings) -> "Profile":
        return Profile(self.key, self.name, self.kind, self.description, values, M_bias, self.hypothetical,
                       self.evidence_status, tuple(dict(c) for c in self.candidate_directions), self.notes, dict(self.meta),
                       tuple(settings))

    # ---- serialisation
    def to_dict(self) -> dict:
        d = {"schema": SCHEMA, "key": self.key, "name": self.name, "kind": self.kind, "description": self.description,
             "hypothetical": self.hypothetical, "clinically_validated": False,
             # derived on every write from the values; never trusted on load
             "parameterized": self.parameterized, "parameterization_status": self.parameterization_status,
             "status_note": self.status_note,
             "parameter_values": dict(self.values), "M_bias": self.M_bias, "evidence_status": self.evidence_status,
             "candidate_directions": [dict(c) for c in self.candidate_directions],
             "parameter_settings": [dict(c, sources=list(c["sources"]), limitations=list(c["limitations"]))
                                    for c in self.parameter_settings],
             "notes": self.notes}
        d.update({k: v for k, v in self.meta.items() if k not in d})
        return json.loads(json.dumps(d))       # plain, independent copy

    def content_hash(self) -> str:
        """sha256 of the values that determine a simulation (parameter values and M_bias)."""
        core = {"parameter_values": dict(sorted(self.values.items())), "M_bias": self.M_bias}
        return hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()

    def snapshot(self) -> dict:
        """Complete, independent record of this profile at this moment (to be stored with an experiment)."""
        d = self.to_dict()
        d["changed_vs_reference"] = {p: {"reference": a, "profile": b} for p, (a, b) in self.changed_vs_reference().items()}
        d["reference_config_hash"] = eb.load_engine().config_hash
        d["profile_content_hash"] = self.content_hash()
        return d

    def request(self, protocol_key: str = PRIMARY_PROTOCOL) -> eb.RunRequest:
        """Engine request for this profile on a documented protocol. Only values that differ from the Reference are sent
        as overrides; the engine re-checks every value."""
        ref = reference_values()
        ov = tuple(sorted((p, v) for p, v in self.values.items() if v != ref[p]))
        return eb.RunRequest.from_named(protocol_key, M=float(self.M_bias), overrides=ov)


# ------------------------------------------------------------------------------------------------ applied-value records
def _direction(ref: float, value: float) -> str:
    return "increase" if value > ref else "reduce"


def _settings_for(p: Profile, values: Mapping[str, float], M_bias: float) -> List[dict]:
    """Setting records matching `values`: an unchanged value keeps its record; a new or changed value gets a fresh record
    classified as an exploratory assumption (never as evidence); a value back at the Reference loses its record."""
    ref = dict(reference_values(), M=0.0)
    cur = dict(values, M=M_bias)
    old = {c["parameter"]: dict(c) for c in p.parameter_settings}
    out = []
    for k in [*MODEL_PARAMS, "M"]:
        if cur[k] == ref[k]:
            continue
        prev = old.get(k)
        if prev is not None and prev["value"] == cur[k]:
            out.append(prev)
            continue
        cand = next((c for c in p.candidate_directions if c.get("parameter") == k), None)
        out.append({"parameter": k, "value": cur[k], "reference_value": ref[k], "actual_direction": _direction(ref[k], cur[k]),
                    "finding": (cand or {}).get("finding", ""), "proposed_direction": (cand or {}).get("direction"),
                    "value_basis": "exploratory_assumption", "justification": DEFAULT_JUSTIFICATION,
                    "sources": [], "confidence": "unassessed",
                    "limitations": ["The numerical magnitude is not derived from data."]})
    return out


def _validate_settings(p: Profile) -> None:
    ref = dict(reference_values(), M=0.0)
    cur = dict(p.values, M=p.M_bias)
    changed = {k for k in cur if cur[k] != ref[k]}
    recs = {}
    for c in p.parameter_settings:
        k = c.get("parameter")
        if k in recs:
            raise ProfileError(f"{k}: more than one applied-value record")
        recs[k] = c
    if p.is_reference:
        if recs:
            raise ProfileError("the Reference has no applied-value records")
        return
    if set(recs) != changed:
        miss, extra = sorted(changed - set(recs)), sorted(set(recs) - changed)
        raise ProfileError("applied-value records must match the changed values"
                           + (f"; missing: {', '.join(miss)}" if miss else "") + (f"; not changed: {', '.join(extra)}" if extra else ""))
    for k, c in recs.items():
        if float(c.get("value", float("nan"))) != cur[k] or float(c.get("reference_value", float("nan"))) != ref[k]:
            raise ProfileError(f"{k}: recorded value or Reference value does not match the profile")
        if c.get("actual_direction") != _direction(ref[k], cur[k]):
            raise ProfileError(f"{k}: recorded direction does not match the value")
        pd_ = c.get("proposed_direction")
        if pd_ is not None and pd_ != c["actual_direction"]:
            raise ProfileError(f"{k}: the value goes in the opposite direction to the proposed direction ({pd_})")
        basis = c.get("value_basis")
        if basis not in VALUE_BASIS:
            raise ProfileError(f"{k}: value_basis must be one of {', '.join(VALUE_BASIS)}")
        if c.get("confidence") not in CONFIDENCE:
            raise ProfileError(f"{k}: confidence must be one of {', '.join(CONFIDENCE)}")
        just = (c.get("justification") or "").strip()
        if basis != "exploratory_assumption" and (not just or just == DEFAULT_JUSTIFICATION):
            raise ProfileError(f"{k}: a '{basis.replace('_', ' ')}' value needs a stated justification")
        if basis in EVIDENCE_BASES and not list(c.get("sources") or ()):
            raise ProfileError(f"{k}: a '{basis.replace('_', ' ')}' value needs at least one source")
        if basis in EVIDENCE_BASES and c.get("confidence") == "unassessed":
            raise ProfileError(f"{k}: an evidence-based value needs an assessed confidence")


# ------------------------------------------------------------------------------------------------ validation
def validate(p: Profile) -> None:
    if p.kind not in ("reference", "primary", "custom"):
        raise ProfileError(f"unknown profile kind {p.kind!r}")
    unknown = set(p.values) - set(MODEL_PARAMS)
    if unknown:
        frozen = sorted(u for u in unknown if u in REGISTRY)
        raise ProfileError("not adjustable in the app (frozen): " + ", ".join(frozen) if frozen
                           else "unknown parameter(s): " + ", ".join(sorted(unknown)))
    missing = set(MODEL_PARAMS) - set(p.values)
    if missing:
        raise ProfileError("profile must list every adjustable parameter; missing: " + ", ".join(sorted(missing)))
    for k, v in p.values.items():
        if not math.isfinite(v):
            raise ProfileError(f"{k}: value must be finite")
        lo, hi = bounds(k)
        if not lo <= v <= hi:
            raise ProfileError(f"{k} = {v:g} is outside its allowed range [{lo:g}, {hi:g}]")
    if not math.isfinite(p.M_bias):
        raise ProfileError("M_bias must be finite")
    if p.M_bias != 0.0 and p.kind != "custom":
        raise ProfileError("M_bias must be 0 in the primary profiles; it is adjustable in Custom Brain only")
    lo, hi = bounds("M")
    if not lo <= p.M_bias <= hi:
        raise ProfileError(f"M_bias = {p.M_bias:g} is outside its allowed range [{lo:g}, {hi:g}]")
    if p.kind == "reference":
        if dict(p.values) != reference_values():
            raise ProfileError("the Reference profile must equal the frozen Reference configuration")
    if p.kind in ("primary", "custom") and not p.hypothetical:
        raise ProfileError("every non-Reference profile is hypothetical")
    if p.kind == "custom" and _DIAGNOSIS_WORDS.search(p.name or ""):
        raise ProfileError("a Custom Brain profile must not be named after a psychiatric diagnosis")
    _validate_settings(p)


# ------------------------------------------------------------------------------------------------ loading
def _primary_dir(base: Path) -> Path:
    return base / "primary"


def _custom_dir(base: Path) -> Path:
    return base / "custom"


def load_reference(base: Path = PROFILE_DIR) -> Profile:
    """The Reference profile: values from the frozen engine configuration; the file is only checked, never trusted for values."""
    doc = json.loads((_primary_dir(base) / "reference.json").read_text())
    eng = eb.load_engine()
    if doc.get("config_hash") != eng.config_hash or eng.config_hash != eb.FROZEN_CONFIG_HASH:
        raise ProfileError("configs/reference.yaml does not match the frozen Reference config hash")
    if "parameter_values" in doc:
        raise ProfileError("reference.json must not contain parameter values (they come from configs/reference.yaml)")
    return Profile(REFERENCE_KEY, doc["name"], "reference", doc["description"], reference_values(), 0.0,
                   hypothetical=False, evidence_status=doc.get("evidence_status", ""),
                   notes=doc.get("notes", ""),
                   meta={"values_source": doc["values_source"], "config_hash": doc["config_hash"], "locked": True})


def _from_doc(doc: dict, expect_kind: str) -> Profile:
    if doc.get("schema") != SCHEMA:
        raise ProfileError(f"unsupported profile schema {doc.get('schema')!r}")
    if doc.get("kind") != expect_kind:
        raise ProfileError(f"expected a {expect_kind} profile, found {doc.get('kind')!r}")
    if doc.get("clinically_validated", False):
        raise ProfileError("profiles are never clinically validated")
    # derived fields (parameterized, parameterization_status, status_note) are recomputed, never read back
    known = {"schema", "key", "name", "kind", "description", "hypothetical", "clinically_validated", "parameterized",
             "parameterization_status", "status_note", "parameter_values", "M_bias", "evidence_status",
             "candidate_directions", "parameter_settings", "notes"}
    return Profile(doc["key"], doc["name"], doc["kind"], doc.get("description", ""), doc["parameter_values"],
                   float(doc.get("M_bias", 0.0)), bool(doc.get("hypothetical", True)),
                   doc.get("evidence_status", ""), tuple(doc.get("candidate_directions", ())), doc.get("notes", ""),
                   {k: v for k, v in doc.items() if k not in known}, tuple(doc.get("parameter_settings", ())))


def load_primary(key: str, base: Path = PROFILE_DIR) -> Profile:
    if key not in PRIMARY_KEYS:
        raise KeyError(key)
    if key == REFERENCE_KEY:
        return load_reference(base)
    p = _from_doc(json.loads((_primary_dir(base) / f"{key}.json").read_text()), "primary")
    if p.key != key:
        raise ProfileError(f"{key}.json declares key {p.key!r}")
    return p


def load_primary_all(base: Path = PROFILE_DIR) -> Tuple[Profile, ...]:
    return tuple(load_primary(k, base) for k in PRIMARY_KEYS)


def custom_brain(base: Path = PROFILE_DIR) -> Profile:
    """The unsaved Custom Brain starting point: Reference values, M_bias = 0, no diagnosis."""
    return Profile(CUSTOM_BRAIN_KEY, "Custom Brain", "custom",
                   "Researcher-defined exploratory configuration. Not associated with any psychiatric diagnosis.",
                   reference_values(), 0.0, True, "exploratory (researcher-defined values)")


def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    if not s:
        raise ProfileError("profile name must contain letters or digits")
    return s[:60]


def list_custom(base: Path = PROFILE_DIR) -> List[Profile]:
    d = _custom_dir(base)
    return [_from_doc(json.loads(f.read_text()), "custom") for f in sorted(d.glob("*.json"))] if d.exists() else []


def load_custom(key: str, base: Path = PROFILE_DIR) -> Profile:
    p = _from_doc(json.loads((_custom_dir(base) / f"{key}.json").read_text()), "custom")
    if p.key != key:
        raise ProfileError(f"{key}.json declares key {p.key!r}")
    return p


# ------------------------------------------------------------------------------------------------ saving (explicit only)
def _atomic_write(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(doc, f, indent=2, sort_keys=False)
        f.write("\n")
    os.replace(tmp, path)


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def save_primary(profile: Profile, confirm_overwrite: bool = False, base: Path = PROFILE_DIR) -> Path:
    """Overwrite a primary preset with new values. Requires explicit confirmation; the Reference is never written.
    The previous file is copied to `history/` first, so nothing is lost."""
    if profile.is_reference or profile.key == REFERENCE_KEY:
        raise ProfileError("the Reference profile is locked and cannot be saved")
    if profile.kind != "primary" or profile.key not in PRIMARY_KEYS:
        raise ProfileError("not a primary preset")
    if not confirm_overwrite:
        raise ProfileError("overwriting a saved preset needs explicit confirmation")
    path = _primary_dir(base) / f"{profile.key}.json"
    if path.exists():
        hist = _primary_dir(base) / "history" / f"{profile.key}_{_stamp()}.json"
        hist.parent.mkdir(parents=True, exist_ok=True)
        hist.write_bytes(path.read_bytes())
    doc = profile.to_dict()
    doc["saved_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _atomic_write(path, doc)
    return path


def save_custom(profile: Profile, name: str, overwrite: bool = False, base: Path = PROFILE_DIR) -> Profile:
    """Save the values of `profile` as a named Custom Brain profile. Returns the saved profile."""
    key = slugify(name)
    if key in PRIMARY_KEYS or key == CUSTOM_BRAIN_KEY:
        raise ProfileError(f"{name!r} is reserved for a primary profile")
    m = profile.M_bias if profile.allows_m_bias else 0.0
    settings = [dict(c) for c in profile.parameter_settings if c["parameter"] != "M" or m != 0.0]
    new = Profile(key, name.strip(), "custom",
                  "Researcher-defined exploratory configuration. Not associated with any psychiatric diagnosis.",
                  dict(profile.values), m, True, "exploratory (researcher-defined values)",
                  meta={"derived_from": profile.key, "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                  parameter_settings=tuple(settings))
    path = _custom_dir(base) / f"{key}.json"
    if path.exists() and not overwrite:
        raise ProfileError(f"a custom profile named {name!r} already exists")
    _atomic_write(path, new.to_dict())
    return new
