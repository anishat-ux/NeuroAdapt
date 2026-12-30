# Demonstration instructions

A reproducible way to demonstrate the full five-brain workflow **without touching production data**. The key is the `NEUROADAPT_RESULTS_DIR` environment variable, which redirects the experiment store to a directory you choose.

## Safe demo store

The app and engine read `NEUROADAPT_RESULTS_DIR` (see `app/core/experiment_store.py`, `STORE_DIR`). Set it to a dedicated demo directory so nothing is written to the normal production store (`results/experiments/`).

```
export NEUROADAPT_RESULTS_DIR=/tmp/neuroadapt_demo_store
mkdir -p "$NEUROADAPT_RESULTS_DIR"
```

This stage verified the workflow in exactly that store. To start fresh, delete and recreate it; to inspect the last run, leave it in place (it is separate from production).

## Option 1 — Live app (for a judge demo)

```
export NEUROADAPT_RESULTS_DIR=/tmp/neuroadapt_demo_store
mkdir -p "$NEUROADAPT_RESULTS_DIR"
.venv/bin/streamlit run app/streamlit_app.py
```
Then, in the browser:
1. Go to **Saved Experiments & Comparison → Profiles & runs**.
2. (Optional) run profiles one at a time with **"Run this profile and save"**, selecting Reference, then each disorder-inspired profile; or
3. Press **"Run all five primary profiles (A-secondary)"** to run and save all five at once; the app jumps to **Compare all five experiments**.
4. Open **Single experiment results** to inspect any saved experiment (identity, saved parameters, metrics, graphs from saved output).
5. In **Compare all five experiments**, see the overlaid panels and the metric table; the note explains the profiles currently share the Reference configuration under NAB-1.
6. To show persistence: stop the app (Ctrl-C) and relaunch with the **same** `NEUROADAPT_RESULTS_DIR`; the five records are still listed and openable.
7. **Custom Brain:** select "Custom Brain (new, starts from the Reference)", adjust sliders (including M_bias), **Save as new**, then run it — it saves as an independent exploratory record and cannot overwrite an official profile.

## Option 2 — Headless reproducible script (what this stage ran)

```
export NEUROADAPT_RESULTS_DIR=/tmp/neuroadapt_demo_store
mkdir -p "$NEUROADAPT_RESULTS_DIR"
.venv/bin/python - <<'PY'
from app.core import experiment_store as ES, comparison as CMP
saved = ES.run_all_primary()                       # five independent records
ids = [s.id for s in saved]
assert len(set(ids)) == 5
for i in ids:                                      # individual reopen + integrity
    e = ES.load_experiment(i); assert e.ok
cs = CMP.build_set(ids)                             # five-way comparison
print("n=", len(cs.experiments), "same_protocol=", cs.same_protocol, "ref_index=", cs.reference_index)
PY
# "restart": a fresh process reads the same store
.venv/bin/python -c "from app.core import experiment_store as ES; rows,_=ES.list_experiments(); print('after restart:', len(rows), 'records')"
```

Expected: five `completed` records with unique IDs; comparison `n=5`, `same_protocol=True`, `reference_index=0`; after "restart", 5 records still present.

## Guarantees
- Nothing is written to production `results/experiments/` as long as `NEUROADAPT_RESULTS_DIR` points at the demo directory.
- Official profile values and the frozen Reference/NAB-1 baseline are never changed by running experiments.
- Records are write-once; a rerun creates a new directory, never overwriting an existing one.
