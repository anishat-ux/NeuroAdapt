"""Read-only access to the evidence registry (`evidence/registry.csv`), shared by the parameter guide and the equation terms.
Nothing here edits or interprets the registry: statuses are returned exactly as recorded (all values are exploratory and every
source is `recalled_unverified`; the literature review may only lower, never raise, an entry's standing)."""
from __future__ import annotations
import csv
import re
from functools import lru_cache
from typing import Dict, List, Set
from .engine_bridge import ROOT

PATH = ROOT / "evidence" / "registry.csv"


@lru_cache(maxsize=1)
def rows() -> List[Dict[str, str]]:
    return list(csv.DictReader(open(PATH))) if PATH.exists() else []


def tokens(value: str) -> Set[str]:
    """`E3;E4;E5` -> {E3, E4, E5};  `E4;algebra y12;Mp` -> {E4, y12, Mp};  `none` -> {}."""
    out = {t for t in re.split(r"[;,\s]+", value or "") if t and t not in ("algebra", "none", "not", "implemented", "in", "v1", "(project", "statement)")}
    return out


def rows_for(equation: str, parameters: Set[str]) -> List[Dict[str, str]]:
    """Registry rows that name equation `equation` (e.g. `E4`) and at least one of `parameters`."""
    return [r for r in rows() if equation in tokens(r["equation_ids"]) and tokens(r["parameter_symbols"]) & set(parameters)]
