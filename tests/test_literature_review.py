"""Stage 4 Task 5: literature-review coverage, firewall language, evidence-status rules, and preservation audit."""
import csv
import hashlib
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "docs" / "literature_review.md"
SOURCES = ROOT / "docs" / "literature_sources.md"
REGISTRY = ROOT / "evidence" / "registry.csv"

EQUATIONS = [f"E{i}" for i in range(1, 13)]  # E1..E12
KEY_COUPLINGS = ["dopamine", "cytokine", "P2X7", "stress threshold"]
ALLOWED_ASSESSMENTS = {"challenged", "contested", "insufficient_evidence", "weakly_supported", "no_change"}
FORBIDDEN_STATUSES = {"supported", "verified", "empirically_calibrated", "empirically_supported"}


def _rows():
    return list(csv.DictReader(open(REGISTRY)))


# ---------------------------------------------------------------- coverage
def test_review_and_registry_cover_all_27_entries():
    ids = [r["id"] for r in _rows()]
    assert ids == [f"E{i:02d}" for i in range(1, 28)]
    text = REVIEW.read_text()
    for cid in ids:
        assert cid in text, f"{cid} missing from literature_review.md"


def test_all_12_equations_have_review_coverage():
    """Every state equation E1..E12 is discussed in the review. E7 is covered via an explicit coverage-gap note
    (it has no dedicated registry entry); all others are referenced by at least one registry entry too."""
    joined_eq = " ".join(r["equation_ids"] for r in _rows())
    text = REVIEW.read_text()
    for eq in EQUATIONS:
        assert re.search(rf"\b{eq}\b", text), f"{eq} not discussed in the review"
    for eq in EQUATIONS:
        if eq == "E7":  # documented gap: covered in the review, no registry row points at it
            assert "Coverage gap" in text and "equation E7" in text
            continue
        assert re.search(rf"\b{eq}\b", joined_eq), f"{eq} not referenced by any evidence entry"


def test_key_couplings_are_reviewed():
    text = REVIEW.read_text().lower()
    assert "dopamine" in text and "plasticity" in text        # dopamine->plasticity (E16-E18)
    assert "cytokine" in text and "uptake" in text            # cytokine->uptake (E03)
    assert "p2x7" in text                                     # P2X7 threshold (E10)
    assert "stress" in text and "threshold" in text           # stress thresholds (E20, sigma/C_S)


# ---------------------------------------------------------------- persistent-state firewall
def test_persistent_state_firewall_language_present():
    text = REVIEW.read_text()
    firewall = ("protocol-driven transition to a second stable high-stress attractor; whether a real neuron"
                "\u2013glia system has an equivalent attractor under these conditions is an open empirical question")
    assert firewall in text, "exact firewall sentence missing"
    assert "UNSUPPORTED" in text and "biological persistence" in text.lower()
    # mathematical result preserved and kept separate
    assert "two stable equilibria" in text and "saddle" in text
    assert "dimensionless" in text and "biomarker" in text
    # ablation facts preserved exactly
    assert "k_MS" in text and "k_UC" in text and "sigma_G" in text and "k_Cy" in text
    low = text.lower()
    assert "exploratory" in low and "uncalibrated" in low


def test_persistent_state_does_not_assert_biological_discovery():
    low = REVIEW.read_text().lower()
    # the review must not claim the model demonstrates/proves a biological persistent state
    for bad in ["demonstrates a biological", "proves addiction", "establishes causation",
                "shows that the brain", "confirms a biological persistent"]:
        assert bad not in low, bad


# ---------------------------------------------------------------- evidence-status rules
def test_new_columns_added_and_originals_preserved_byte_for_byte():
    rows = _rows()
    orig_cols = ["id", "claim", "equation_ids", "parameter_symbols", "citation", "source_status", "verified_in",
                 "species", "brain_region", "experimental_system_and_method", "evidence_type",
                 "what_it_can_justify", "what_it_cannot_justify", "parameter_value_status", "notes"]
    new_cols = ["literature_assessment", "assessment_basis", "key_challenge", "upgrade_candidate"]
    assert list(rows[0].keys()) == orig_cols + new_cols
    snap = ROOT / "evidence" / "registry_pre_task5.csv"
    assert snap.exists(), "pre-Task-5 registry snapshot missing"
    old = list(csv.DictReader(open(snap)))
    assert len(old) == len(rows)
    for a, b in zip(old, rows):
        for k in orig_cols:
            assert a[k] == b[k], (a["id"], k)


def test_no_entry_upgraded_and_assessments_valid():
    for r in _rows():
        assert r["source_status"] == "recalled_unverified", r["id"]
        assert r["parameter_value_status"] == "exploratory", r["id"]
        assert r["literature_assessment"] in ALLOWED_ASSESSMENTS, (r["id"], r["literature_assessment"])
        assert r["literature_assessment"] not in FORBIDDEN_STATUSES
        assert r["upgrade_candidate"] == "no", r["id"]
        assert r["assessment_basis"].strip()  # every entry has a documented basis


def test_review_declares_empty_upgrade_list_and_no_supported():
    text = REVIEW.read_text()
    assert 'Upgrade candidates (toward "supported"): none.' in text
    for r in _rows():
        for cell in r.values():
            assert cell not in FORBIDDEN_STATUSES


def test_r7_not_presented_as_established_affinity():
    text = REVIEW.read_text()
    assert "r7" in text
    low = text.lower()
    assert "not an experimentally established affinity" in low or "no verified" in low
    # E10 assessment must separate mechanism direction from the value
    e10 = [r for r in _rows() if r["id"] == "E10"][0]
    assert "insufficient_evidence" in e10["assessment_basis"] and "r7" in e10["assessment_basis"]


# ---------------------------------------------------------------- source verification discipline
def test_sources_have_identifiers_and_verification_levels():
    text = SOURCES.read_text()
    assert "Europe PMC" in text
    assert re.search(r"PMID", text) and re.search(r"DOI", text)
    for level in ("Full", "Abstract", "Record"):
        assert level in text
    # a handful of specific verified identifiers that anchor the strongest challenges
    for pmid in ("41428511", "30926546", "24836816", "33589835", "29643512"):
        assert pmid in text, f"expected verified PMID {pmid} in sources"


# ---------------------------------------------------------------- preservation audit
FROZEN = {
    "src/neuroadapt_model/equations.py": "a1eaa4516430f6748494aa706960068c70ca460033851285a8f83e2b8d00f986",
    "src/neuroadapt_model/algebra.py": "5da1e42a6b382564ed40b66ec418f3b433cdae0319a86591446e03583fd69472",
    "src/neuroadapt_model/baseline.py": "1ef184847cf8098be8ada5871602cc2a19f7eda88c8d7ce4524ebcca1a631937",
    "configs/reference.yaml": "a18e003ff1582adb05d555548afdc09c7f441723b465fb6282b3047947dc3847",
}


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_frozen_engine_and_config_unchanged():
    for rel, h in FROZEN.items():
        assert _sha(ROOT / rel) == h, f"{rel} changed during Task 5"


def test_preserved_experiment_record_unchanged():
    rec = (ROOT / "experiments" / "Reference_five_pulse_persistent_state.json").read_text()
    import json
    d = json.loads(rec)
    assert d["hash_exact"].startswith("d6c80b17e58d9d08")
    assert d["hash_rounded"].startswith("b22df7c663b49ddc")
    assert "NOT evidence that typical human neural systems" in d["note"]


def test_registry_row_count_unchanged():
    assert len(_rows()) == 27
