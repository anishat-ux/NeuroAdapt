"""Evidence registry loader, validator and parameter coverage.

The registry lives in evidence/registry.csv and is kept SEPARATE from the code. This module
only reads and checks it. It never upgrades a row's status: `verified_from_supplied_text`
requires a `verified_in` location, and every parameter value stays `exploratory` unless a
row says `empirically_supported`.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

from .registry import REGISTRY

EVIDENCE_PATH = Path(__file__).resolve().parents[2] / "evidence" / "registry.csv"
REQUIRED_COLUMNS = (
    "id", "claim", "equation_ids", "parameter_symbols", "citation", "source_status", "verified_in", "species",
    "brain_region", "experimental_system_and_method", "evidence_type", "what_it_can_justify",
    "what_it_cannot_justify", "parameter_value_status", "notes",
)
SOURCE_STATUS = ("recalled_unverified", "verified_from_supplied_text")
EVIDENCE_TYPE = ("directly_measured", "indirectly_supported", "contested")
VALUE_STATUS = ("empirically_supported", "exploratory")


def load_evidence(path: Path = EVIDENCE_PATH) -> List[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def validate_evidence(rows: List[dict]) -> List[str]:
    """Return a list of problems (empty = valid)."""
    problems: List[str] = []
    if not rows:
        return ["registry is empty"]
    missing = [c for c in REQUIRED_COLUMNS if c not in rows[0]]
    if missing:
        problems.append(f"missing columns: {missing}")
        return problems
    ids = set()
    for r in rows:
        rid = r["id"]
        if rid in ids:
            problems.append(f"{rid}: duplicate id")
        ids.add(rid)
        if r["source_status"] not in SOURCE_STATUS:
            problems.append(f"{rid}: bad source_status {r['source_status']!r}")
        if r["evidence_type"] not in EVIDENCE_TYPE:
            problems.append(f"{rid}: bad evidence_type {r['evidence_type']!r}")
        if r["parameter_value_status"] not in VALUE_STATUS:
            problems.append(f"{rid}: bad parameter_value_status {r['parameter_value_status']!r}")
        if r["source_status"] == "verified_from_supplied_text" and not r["verified_in"].strip():
            problems.append(f"{rid}: verified_from_supplied_text requires verified_in")
        if r["source_status"] == "recalled_unverified" and "VERIFY" not in r["citation"] and not r["citation"].startswith("None") \
                and not r["citation"].startswith("Project") and not r["citation"].startswith("Not identified"):
            problems.append(f"{rid}: recalled citation must be marked VERIFY")
        if r["parameter_value_status"] == "empirically_supported" and r["source_status"] != "verified_from_supplied_text":
            problems.append(f"{rid}: a value cannot be empirically_supported from an unverified source")
        for sym in [s for s in r["parameter_symbols"].split(";") if s and s != "none"]:
            if sym not in REGISTRY:
                problems.append(f"{rid}: unknown parameter symbol {sym!r}")
    return problems


def parameter_links(rows: List[dict]) -> Dict[str, List[str]]:
    """parameter name -> evidence ids that mention it."""
    links: Dict[str, List[str]] = {n: [] for n in REGISTRY}
    for r in rows:
        for sym in [s for s in r["parameter_symbols"].split(";") if s and s != "none"]:
            if sym in links:
                links[sym].append(r["id"])
    return links


def coverage(rows: List[dict]) -> List[dict]:
    """Per parameter: linked evidence ids, whether any link is verified, and value status."""
    links = parameter_links(rows)
    by_id = {r["id"]: r for r in rows}
    out = []
    for name, spec in REGISTRY.items():
        ids = links[name]
        verified = any(by_id[i]["source_status"] == "verified_from_supplied_text" for i in ids)
        emp = any(by_id[i]["parameter_value_status"] == "empirically_supported" for i in ids)
        out.append({"parameter": name, "evidence_ids": ";".join(ids), "n_rows": len(ids),
                    "any_verified": verified, "value_status": "empirically_supported" if emp else "exploratory",
                    "registry_value_class": spec.value_class})
    return out
