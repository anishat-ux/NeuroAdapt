"""Independent experiment execution and persistent, append-only result storage.

Pure Python (no Streamlit). Every run goes through `engine_bridge.run` (the only way into the frozen engine); this
module only snapshots the inputs, stores the outputs and reads them back.

One experiment = one directory `results/experiments/<id>/` (git-ignored), written once and never overwritten:
  experiment.json   identity, timestamps, immutable profile snapshot, protocol snapshot, request, model version,
                    reproducibility record (config hash, solver, trajectory hashes), outcomes, recovery analysis (with
                    censored / unperturbed flags, never zero-filled), end state, baseline, pulses, warnings, errors, and
                    the sha256 of the time-series file
  timeseries.csv    every sampled series of the run (model time in h, input indicator, 12 states, algebraic outputs) at
                    full float precision, enough to redraw every graph of the run
A rerun creates a new directory with a new id. Files are made read-only after writing.

Comparison groups
  primary       a primary profile (Reference or disorder-inspired) with its SAVED values on the locked A-secondary protocol
  exploratory   everything else: Custom Brain profiles, another protocol, or a primary profile with unsaved changes
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import platform
import shutil
import subprocess
import uuid
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import engine_bridge as eb
from . import profiles as PR
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

SCHEMA = "neuroadapt-experiment/1"
#: Default location; the environment variable NEUROADAPT_RESULTS_DIR can point the app at another directory (for example
#: a temporary one for testing). Saved experiments are never moved or deleted by the app.
STORE_DIR = Path(os.environ["NEUROADAPT_RESULTS_DIR"]) if os.environ.get("NEUROADAPT_RESULTS_DIR") else eb.ROOT / "results" / "experiments"
META_FILE, SERIES_FILE = "experiment.json", "timeseries.csv"
SERIES_COLUMNS: Tuple[str, ...] = ("t", "eps", *STATE_NAMES, *eb.ALGEBRAIC_OUTPUTS)
#: what each stored series is (units are stated, never invented: model states are dimensionless)
COLUMN_UNITS = {"t": "model time (h)", "eps": "input indicator (0 or 1)"}

Runner = Callable[[eb.RunRequest], eb.RunResult]


class StoreError(RuntimeError):
    """A stored experiment is missing, inconsistent or would be overwritten."""


# ------------------------------------------------------------------------------------------------ helpers
def _now() -> datetime:
    return datetime.now(timezone.utc)


def _plain(obj, path: str, replaced: List[str]):
    """JSON-safe copy: numpy scalars become Python numbers; NaN/inf become null and are listed in `replaced`."""
    if isinstance(obj, dict):
        return {str(k): _plain(v, f"{path}.{k}", replaced) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_plain(v, f"{path}[{i}]", replaced) for i, v in enumerate(obj)]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        f = float(obj)
        if not math.isfinite(f):
            replaced.append(path)
            return None
        return f
    return obj


def _git_state() -> Dict[str, object]:
    def git(*args):
        return subprocess.run(["git", *args], cwd=eb.ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    try:
        commit = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
        return {"commit": commit or None, "uncommitted_changes": dirty}
    except Exception:  # git missing or not a repository: recorded, not fatal
        return {"commit": None, "uncommitted_changes": None}


def model_version() -> Dict[str, object]:
    eng = eb.load_engine()
    return {"engine_version": eng.engine_version, "config_file": str(eb.CONFIG_PATH.relative_to(eb.ROOT)),
            "config_hash": eng.config_hash, "frozen_config_hash_matches": eng.config_hash == eb.FROZEN_CONFIG_HASH,
            "frozen_files_match": all(eb.frozen_status().values()), "git": _git_state(),
            "python": platform.python_version(), "numpy": np.__version__}


def protocol_snapshot(protocol_key: str) -> Dict[str, object]:
    p = eb.protocol_by_key(protocol_key)
    return {"key": p.key, "role": p.role, "note": p.note, "values": dict(p.values)}


def comparison_group(profile: PR.Profile, protocol_key: str, unsaved_modifications: bool) -> Tuple[str, str]:
    if profile.kind == "custom":
        return "exploratory", "Custom Brain profile (additional exploratory run)"
    if protocol_key != PR.PRIMARY_PROTOCOL:
        return "exploratory", f"protocol {protocol_key} differs from the locked primary protocol {PR.PRIMARY_PROTOCOL}"
    if unsaved_modifications:
        return "exploratory", "primary profile run with unsaved slider changes (not its saved values)"
    return "primary", f"primary profile with its saved values on the locked {PR.PRIMARY_PROTOCOL} protocol"


def recovery_status(d: Optional[dict]) -> Tuple[str, Optional[float]]:
    """(status, recovery time in h). Status is 'recovered', 'censored', 'unperturbed' or 'not available'. A censored or
    missing recovery time is None, never 0."""
    if not d:
        return "not available", None
    if d.get("unperturbed"):
        return "unperturbed", None
    if d.get("censored"):
        return "censored", None
    t = d.get("t_rec")
    return ("recovered", float(t)) if t is not None else ("not available", None)


def describe_recovery(d: Optional[dict]) -> str:
    status, t = recovery_status(d)
    if status == "recovered":
        return f"{t:.1f} h"
    if status == "censored":
        lb = (d or {}).get("lower_bound")
        return "censored: not recovered within the observation window" + (f" (> {lb:g} h)" if lb is not None else "")
    if status == "unperturbed":
        return "unperturbed (stayed inside its tolerance band)"
    return "not available"


def _request_dict(req: eb.RunRequest) -> dict:
    return {"protocol": dict(req.protocol), "protocol_label": req.protocol_label, "M": req.M, "sample_dt": req.sample_dt,
            "classify": req.classify, "overrides": dict(req.overrides)}


def _request_from(d: dict) -> eb.RunRequest:
    return eb.RunRequest(protocol=tuple(sorted(d["protocol"].items())), protocol_label=d["protocol_label"], M=float(d["M"]),
                         sample_dt=float(d["sample_dt"]), classify=bool(d["classify"]),
                         overrides=tuple(sorted((k, float(v)) for k, v in d["overrides"].items())))


def _write_series(path: Path, series: Dict[str, np.ndarray]) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(SERIES_COLUMNS)
        cols = [np.asarray(series[c], dtype=float) for c in SERIES_COLUMNS]
        for row in zip(*cols):
            w.writerow([repr(float(v)) for v in row])        # repr: exact round trip of every float64


def _read_series(path: Path) -> Dict[str, np.ndarray]:
    with path.open(newline="") as f:
        r = csv.reader(f)
        head = next(r)
        if tuple(head) != SERIES_COLUMNS:
            raise StoreError(f"{path.name}: unexpected columns")
        data = np.array([[float(x) for x in row] for row in r], dtype=float)
    out = {c: data[:, i].copy() for i, c in enumerate(SERIES_COLUMNS)}
    for a in out.values():
        a.setflags(write=False)
    return out


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ run + save
@dataclass(frozen=True)
class SavedExperiment:
    id: str
    meta: dict                     # parsed experiment.json
    result: eb.RunResult           # rebuilt from disk (series read-only), usable by the existing plotting functions

    @property
    def ok(self) -> bool:
        return self.meta["status"] == "completed"


def run_experiment(profile: PR.Profile, protocol_key: str = PR.PRIMARY_PROTOCOL, *, unsaved_modifications: bool = False,
                   batch_id: Optional[str] = None, note: str = "", store_dir: Optional[Path] = None,
                   runner: Runner = eb.run) -> SavedExperiment:
    """Snapshot `profile` and the protocol, run the engine, store the experiment, and return it as reloaded from disk."""
    store_dir = Path(store_dir) if store_dir is not None else STORE_DIR
    started = _now()
    snapshot = profile.snapshot()                         # independent copy: later edits cannot reach this run
    proto = protocol_snapshot(protocol_key)
    group, group_reason = comparison_group(profile, protocol_key, unsaved_modifications)
    req = profile.request(protocol_key)
    if group == "primary" and dict(req.protocol) != dict(eb.protocol_by_key(PR.PRIMARY_PROTOCOL).values):
        raise StoreError("a primary experiment must use the locked primary protocol")
    res = runner(req)
    finished = _now()
    exp_id = f"{started.strftime('%Y%m%dT%H%M%S%fZ')}_{profile.key}_{uuid.uuid4().hex[:8]}"
    replaced: List[str] = []
    meta = {
        "schema": SCHEMA, "id": exp_id, "status": "completed" if res.ok else "failed",
        "profile": {"key": profile.key, "name": profile.name, "kind": profile.kind,
                    "hypothetical": profile.hypothetical, "parameterized": profile.parameterized},
        "comparison_group": group, "comparison_group_reason": group_reason, "batch_id": batch_id, "note": note,
        "unsaved_modifications": bool(unsaved_modifications),
        "run_started_utc": started.isoformat(), "run_finished_utc": finished.isoformat(),
        "profile_snapshot": snapshot, "protocol_snapshot": proto, "request": _request_dict(req),
        "model_version": model_version(), "deterministic": True,
        "random_seed": None,   # the engine has no stochastic process; a seed would be recorded here if one were added
        "errors": list(res.errors), "warnings": list(res.warnings),
        "record": res.record, "outcomes": res.outcomes, "recovery": res.recovery, "end_class": res.end_class,
        "baseline": res.baseline, "pulses": [list(p) for p in res.pulses],
        "series_file": SERIES_FILE if res.ok else None, "series_columns": list(SERIES_COLUMNS) if res.ok else [],
        "column_units": COLUMN_UNITS, "units_note": "all model variables are dimensionless (fractions, multiples of the "
                                                   "Reference baseline or abstract indices); time is model time in hours",
    }
    meta = _plain(meta, "meta", replaced)
    meta["non_finite_replaced_by_null"] = replaced
    return _commit(exp_id, meta, res.series if res.ok else None, store_dir)


def _commit(exp_id: str, meta: dict, series: Optional[Dict[str, np.ndarray]], store_dir: Path) -> SavedExperiment:
    """Write into a hidden temporary directory, then rename it into place; refuse to replace anything."""
    store_dir = Path(store_dir) if store_dir is not None else STORE_DIR
    store_dir.mkdir(parents=True, exist_ok=True)
    final = store_dir / exp_id
    if final.exists():
        raise StoreError(f"experiment {exp_id} already exists; results are never overwritten")
    tmp = store_dir / f".tmp_{exp_id}"
    tmp.mkdir()
    try:
        if series is not None:
            _write_series(tmp / SERIES_FILE, series)
            meta["series_sha256"] = _sha256(tmp / SERIES_FILE)
        else:
            meta["series_sha256"] = None
        (tmp / META_FILE).write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")
        for f in tmp.iterdir():
            f.chmod(0o444)
        if final.exists():
            raise StoreError(f"experiment {exp_id} already exists; results are never overwritten")
        os.rename(tmp, final)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return load_experiment(exp_id, store_dir)


def run_all_primary(store_dir: Optional[Path] = None, profiles_dir: Optional[Path] = None, runner: Runner = eb.run,
                    note: str = "") -> List[SavedExperiment]:
    """Run the five primary profiles one after another, each from its SAVED file and its own snapshot, on the locked
    primary protocol. They share a batch id. Refuses to run if the frozen Reference configuration has changed."""
    store_dir = Path(store_dir) if store_dir is not None else STORE_DIR
    profiles_dir = Path(profiles_dir) if profiles_dir is not None else PR.PROFILE_DIR
    eng = eb.load_engine()
    if eng.config_hash != eb.FROZEN_CONFIG_HASH:
        raise StoreError("the Reference configuration does not match its frozen hash")
    ref_before = PR.load_reference(profiles_dir).content_hash()
    batch = f"batch_{_now().strftime('%Y%m%dT%H%M%S%fZ')}_{uuid.uuid4().hex[:6]}"
    out = [run_experiment(PR.load_primary(k, profiles_dir), PR.PRIMARY_PROTOCOL, batch_id=batch, note=note,
                          store_dir=store_dir, runner=runner) for k in PR.PRIMARY_KEYS]
    if PR.load_reference(profiles_dir).content_hash() != ref_before or eb.load_engine().config_hash != eb.FROZEN_CONFIG_HASH:
        raise StoreError("the Reference changed during the batch")                      # cannot happen; checked anyway
    return out


# ------------------------------------------------------------------------------------------------ reading
def load_experiment(exp_id: str, store_dir: Optional[Path] = None) -> SavedExperiment:
    store_dir = Path(store_dir) if store_dir is not None else STORE_DIR
    d = store_dir / exp_id
    if not (d / META_FILE).exists():
        raise StoreError(f"no saved experiment {exp_id}")
    meta = json.loads((d / META_FILE).read_text())
    if meta.get("schema") != SCHEMA or meta.get("id") != exp_id:
        raise StoreError(f"{exp_id}: not a valid experiment record")
    series: Dict[str, np.ndarray] = {}
    if meta["status"] == "completed":
        f = d / SERIES_FILE
        if not f.exists() or _sha256(f) != meta["series_sha256"]:
            raise StoreError(f"{exp_id}: time-series file missing or changed since it was saved")
        series = _read_series(f)
    res = eb.RunResult(ok=meta["status"] == "completed", request=_request_from(meta["request"]), errors=list(meta["errors"]),
                       warnings=list(meta["warnings"]), series=series, pulses=[tuple(p) for p in meta["pulses"]],
                       baseline=dict(meta["baseline"]), outcomes=dict(meta["outcomes"]), recovery=meta["recovery"],
                       end_class=dict(meta["end_class"]), record=dict(meta["record"]))
    return SavedExperiment(exp_id, meta, res)


def list_experiments(store_dir: Optional[Path] = None) -> Tuple[List[dict], List[str]]:
    """(summaries, problems), newest first. Reads only experiment.json; unreadable entries are reported, not hidden."""
    store_dir = Path(store_dir) if store_dir is not None else STORE_DIR
    rows, problems = [], []
    if not store_dir.exists():
        return rows, problems
    for d in sorted((p for p in store_dir.iterdir() if p.is_dir() and not p.name.startswith(".")), reverse=True):
        try:
            m = json.loads((d / META_FILE).read_text())
            if m.get("schema") != SCHEMA:
                raise StoreError("unknown schema")
            rows.append({"id": m["id"], "profile": m["profile"]["name"], "profile_key": m["profile"]["key"],
                         "kind": m["profile"]["kind"], "group": m["comparison_group"], "protocol": m["protocol_snapshot"]["key"],
                         "started_utc": m["run_started_utc"], "status": m["status"], "batch_id": m.get("batch_id"),
                         "end_state": (m.get("end_class") or {}).get("label", "n/a"),
                         "recovery": describe_recovery((m.get("recovery") or {}).get("overall")),
                         "changed_vs_reference": len(m["profile_snapshot"]["changed_vs_reference"]),
                         "unsaved_modifications": m.get("unsaved_modifications", False)})
        except Exception as e:  # a damaged directory must not hide the others
            problems.append(f"{d.name}: {e}")
    return rows, problems


# ------------------------------------------------------------------------------------------------ export
def export_zip(ids: Sequence[str], store_dir: Optional[Path] = None) -> bytes:
    """Zip of the selected experiments (their stored files, unchanged) plus a summary CSV of outcomes and metadata."""
    store_dir = Path(store_dir) if store_dir is not None else STORE_DIR
    buf = io.BytesIO()
    summary = io.StringIO()
    w = csv.writer(summary)
    w.writerow(["id", "profile", "profile_kind", "comparison_group", "protocol", "started_utc", "status", "end_state",
                "recovery_status", "recovery_time_h", *eb.KEY_OUTCOMES, "config_hash", "trajectory_hash_exact",
                "profile_content_hash"])
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for i in ids:
            e = load_experiment(i, store_dir)                                 # verifies the files first
            for f in sorted((store_dir / i).iterdir()):
                z.write(f, f"{i}/{f.name}")
            m = e.meta
            st, t = recovery_status((m.get("recovery") or {}).get("overall"))
            w.writerow([i, m["profile"]["name"], m["profile"]["kind"], m["comparison_group"], m["protocol_snapshot"]["key"],
                        m["run_started_utc"], m["status"], (m.get("end_class") or {}).get("label", ""), st,
                        "" if t is None else repr(t), *["" if m["outcomes"].get(k) is None else repr(m["outcomes"][k])
                                                        for k in eb.KEY_OUTCOMES],
                        m["model_version"]["config_hash"], (m.get("record") or {}).get("trajectory_hash_exact", ""),
                        m["profile_snapshot"]["profile_content_hash"]])
        z.writestr("summary.csv", summary.getvalue())
        z.writestr("README.txt", "NeuroAdapt saved experiments. Each folder holds experiment.json (parameter and protocol "
                   "snapshot, model version, outcomes, recovery, metadata) and timeseries.csv (all sampled series). Empty "
                   "recovery_time_h means censored, unperturbed or not available (see recovery_status), never zero. "
                   "Profiles are hypothetical and not clinically validated.\n")
    return buf.getvalue()
