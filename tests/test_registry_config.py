"""Task 2 tests: parameter registry and configuration format."""

import copy
import dataclasses
from pathlib import Path

import pytest
import yaml

from neuroadapt_model import registry
from neuroadapt_model.config_io import (
    ConfigError,
    config_hash,
    load_config,
    parse_config,
    resolved_dict,
    save_config,
)
from neuroadapt_model.params import (
    AnalysisSettings,
    ModelParams,
    Protocol,
    check_params,
    errors,
    make_model_params,
    make_protocol,
)

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "configs" / "reference.yaml"


def _raw():
    with open(REF) as fh:
        return yaml.safe_load(fh)


@pytest.mark.invariant
def test_reference_config_loads_and_has_no_errors():
    cfg = load_config(REF)
    assert cfg.name == "reference"
    assert not errors(cfg.violations)


@pytest.mark.invariant
def test_every_default_lies_in_its_ranges():
    for s in registry.specs():
        if s.default is None:
            continue
        lo, hi = s.hard_range
        slo, shi = s.sample_range
        assert lo <= s.default <= hi, s.name
        assert slo <= s.default <= shi, f"{s.name} default outside its sampling window"
        assert lo <= slo and shi <= hi, f"{s.name}: sample_range must sit inside hard_range"


@pytest.mark.invariant
def test_registry_and_dataclass_are_in_sync():
    names = {f.name for f in dataclasses.fields(ModelParams)}
    assert names == set(registry.MODEL_NAMES)
    assert {f.name for f in dataclasses.fields(Protocol)} - {"A"} >= {"tau_p", "T_int", "n", "T_rec"}
    assert set(registry.PROTOCOL_NAMES) == {f.name for f in dataclasses.fields(Protocol)}


def test_primary_defaults_match_approved_decisions():
    mp = make_model_params()
    p = make_protocol()
    assert mp.k_Cy == 0.02
    assert mp.r7 == 300.0
    assert mp.f_conv == 0.7
    assert mp.inv_tau_W1 == 0.02 and mp.inv_tau_W2 == 0.02
    assert mp.rho_A == 0.0 and mp.psi2 == 0.0
    assert mp.M == 0.0
    assert p.T_rec == 168.0
    assert AnalysisSettings().T_conf == 24.0
    assert mp.K_A2A_m is None and mp.K_A2A_m_eff == mp.K_A2A
    assert mp.K_7 == pytest.approx(450.0)


def test_value_classes_are_never_empirical():
    # No parameter is classified as empirically supported anywhere in the registry.
    assert {s.value_class for s in registry.specs()} <= {"X", "D", "C"}
    assert all(s.evidence_id == "" for s in registry.specs())


def test_unknown_keys_rejected():
    raw = _raw()
    raw["parameters"]["not_a_param"] = 1.0
    with pytest.raises(ConfigError) as ei:
        parse_config(raw)
    assert "not_a_param" in str(ei.value)
    raw = _raw()
    raw["bogus_section"] = {}
    with pytest.raises(ConfigError):
        parse_config(raw)


@pytest.mark.parametrize(
    "section,key,value,fragment",
    [
        ("parameters", "k_Cy", 5.0, "range"),
        ("parameters", "inv_tau_W1", 0.0, "inv_tau_W"),  # primary requires strictly positive
        ("parameters", "K_A2A", 0.1, "K_A2A"),  # must exceed K_A1
        ("parameters", "U_max", 0.9, "U_max"),
        ("protocol", "T_rec", 24.0, "T_rec"),  # not > T_conf (and below 48 h)
        ("protocol", "T_int", 0.5, "T_int"),  # < tau_p + w
        ("parameters", "mu_g", 0.9, "mu"),
    ],
)
def test_invalid_configs_rejected_with_clear_messages(section, key, value, fragment):
    raw = _raw()
    raw.setdefault(section, {})[key] = value
    with pytest.raises(ConfigError) as ei:
        parse_config(raw)
    assert fragment in str(ei.value)


def test_trec_must_exceed_tconf():
    raw = _raw()
    raw["protocol"]["T_rec"] = 60.0
    raw["analysis"]["T_conf"] = 60.0
    with pytest.raises(ConfigError) as ei:
        parse_config(raw)
    assert "T_rec" in str(ei.value)


def test_gamma_positivity_enforced():
    raw = _raw()
    raw["parameters"]["gamma_A2A"] = 1.0
    raw["parameters"]["K_A2A"] = 1.5  # a2a_m0 = 0.4 => Gamma_min = 0.6 > 0 -> ok
    parse_config(raw)
    # Out of range gamma is rejected by the range check.
    raw["parameters"]["gamma_A2A"] = 3.0
    with pytest.raises(ConfigError):
        parse_config(raw)


def test_persistent_plasticity_variant_is_explicit():
    raw = _raw()
    raw["persistent_plasticity"] = True
    raw["parameters"]["inv_tau_W1"] = 0.0
    raw["parameters"]["inv_tau_W2"] = 0.0
    cfg = parse_config(raw)
    assert cfg.persistent_plasticity
    assert any(v.code == "persistent" for v in cfg.violations)
    # Zero without the flag is an error.
    raw["persistent_plasticity"] = False
    with pytest.raises(ConfigError):
        parse_config(raw)


def test_switches_turn_contested_mechanisms_on_independently():
    raw = _raw()
    raw["switches"] = {"rho_A": "on", "psi2": "off"}
    raw["parameters"].pop("rho_A", None)
    cfg = parse_config(raw)
    assert cfg.model.rho_A == 2.0 and cfg.model.psi2 == 0.0
    raw["switches"] = {"rho_A": "off", "psi2": "on"}
    cfg = parse_config(raw)
    assert cfg.model.rho_A == 0.0 and cfg.model.psi2 == 0.1


def test_hash_is_stable_and_sensitive():
    a = load_config(REF)
    b = load_config(REF)
    assert config_hash(a) == config_hash(b)
    raw = _raw()
    raw["parameters"]["k_Cy"] = 0.03
    assert config_hash(parse_config(raw)) != config_hash(a)
    # The description does not affect the hash.
    raw = _raw()
    raw["description"] = "different text"
    assert config_hash(parse_config(raw)) == config_hash(a)


def test_save_load_round_trip_is_identical(tmp_path):
    cfg = load_config(REF)
    out = tmp_path / "roundtrip.yaml"
    save_config(cfg, out)
    cfg2 = load_config(out)
    assert resolved_dict(cfg2) == resolved_dict(cfg)
    assert config_hash(cfg2) == config_hash(cfg)
    assert cfg2.model == cfg.model


def test_round_trip_preserves_switches_and_persistent(tmp_path):
    raw = _raw()
    raw["switches"] = {"rho_A": "on", "psi2": "on"}
    cfg = parse_config(raw)
    out = tmp_path / "r.yaml"
    save_config(cfg, out)
    cfg2 = load_config(out)
    assert cfg2.model.rho_A == 2.0 and cfg2.model.psi2 == 0.1
    assert config_hash(cfg2) == config_hash(cfg)


def test_conditions_are_validated():
    raw = _raw()
    raw["conditions"] = [{"name": "alt", "scenario": {"preset": "G9"}}]
    with pytest.raises(ConfigError):
        parse_config(raw)
    raw["conditions"] = [{"name": "alt", "scenario": {"preset": "G1", "direction": "reduce", "magnitude": 0.7}}]
    cfg = parse_config(raw)
    assert cfg.conditions[0]["scenario"]["preset"] == "G1"


def test_registry_csv_export(tmp_path):
    out = tmp_path / "reg.csv"
    registry.export_csv(out)
    lines = out.read_text().splitlines()
    assert lines[0].startswith("name,symbol")
    assert len(lines) == len(registry.specs()) + 1


def test_check_params_reports_not_clamps():
    mp = make_model_params()
    bad = dataclasses.replace(mp, W_min=1.2)
    viol = check_params(bad, make_protocol())
    assert any(v.code in ("W_bounds", "range") for v in errors(viol))
    assert bad.W_min == 1.2  # never silently altered
