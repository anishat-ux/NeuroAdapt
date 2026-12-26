"""Task 11 tests: evidence registry schema, honesty rules, and parameter coverage."""

import pytest

from neuroadapt_model.evidence import (
    REQUIRED_COLUMNS, coverage, load_evidence, parameter_links, validate_evidence,
)
from neuroadapt_model.registry import REGISTRY


@pytest.fixture(scope="module")
def rows():
    return load_evidence()


def test_schema_is_valid(rows):
    assert validate_evidence(rows) == []
    assert set(REQUIRED_COLUMNS) <= set(rows[0])


def test_no_row_is_claimed_verified_while_no_literature_was_reviewed(rows):
    """No supplied literature has been reviewed, so no row may be marked verified."""
    assert all(r["source_status"] == "recalled_unverified" for r in rows)
    assert all(r["verified_in"] == "" for r in rows)


def test_every_parameter_value_is_exploratory(rows):
    assert all(r["parameter_value_status"] == "exploratory" for r in rows)
    assert all(c["value_status"] == "exploratory" for c in coverage(rows))


def test_validator_rejects_dishonest_rows(rows):
    bad = [dict(rows[0])]
    bad[0]["source_status"] = "verified_from_supplied_text"  # without verified_in
    assert any("requires verified_in" in p for p in validate_evidence(bad))
    bad = [dict(rows[0])]
    bad[0]["parameter_value_status"] = "empirically_supported"  # from an unverified source
    assert any("cannot be empirically_supported" in p for p in validate_evidence(bad))
    bad = [dict(rows[0])]
    bad[0]["parameter_symbols"] = "not_a_parameter"
    assert any("unknown parameter symbol" in p for p in validate_evidence(bad))
    bad = [dict(rows[0])]
    bad[0]["citation"] = "Smith 2020, Nature"  # recalled but not marked VERIFY
    assert any("must be marked VERIFY" in p for p in validate_evidence(bad))


def test_key_mechanisms_are_covered_and_contested_ones_are_flagged(rows):
    links = parameter_links(rows)
    for name in ("V_G", "K_12", "r7", "eps_A1", "omega", "kappa1", "lambda2", "psi2", "rho_A", "gamma_A2A", "k_UD", "M"):
        assert links[name], f"{name} has no evidence row"
    by_id = {r["id"]: r for r in rows}
    assert by_id["E07"]["evidence_type"] == "contested" and "rho_A" in by_id["E07"]["parameter_symbols"]
    assert by_id["E18"]["evidence_type"] == "contested" and "psi2" in by_id["E18"]["parameter_symbols"]
    assert "never" not in by_id["E26"]["what_it_can_justify"]  # sanity: wording unchanged
    assert "any parameter value" in by_id["E26"]["what_it_cannot_justify"]


def test_coverage_table_lists_every_registry_parameter(rows):
    cov = coverage(rows)
    assert {c["parameter"] for c in cov} == set(REGISTRY)
    unlinked = [c["parameter"] for c in cov if c["n_rows"] == 0]
    # parameters with no evidence row are explicitly exploratory (reported, not hidden)
    assert all(c["value_status"] == "exploratory" for c in cov if c["parameter"] in unlinked)
