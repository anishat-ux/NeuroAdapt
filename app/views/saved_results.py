"""EXPERIMENT nav page: Saved Results.

Thin wrapper over the shared saved-experiment workspace (`saved_experiments.render`) pinned to the
'Single experiment results' sub-view. Reopens any saved experiment and shows its own parameter
snapshot, metrics and graphs, rebuilt from the stored record (never from current slider values).
"""
from app.views import saved_experiments as SE

SE.render(
    "results",
    title="Saved Results",
    subtitle=("Open any saved experiment to see its identity, the parameter values it was run with, its metrics, and "
              "its graphs. Results are rebuilt from the saved record and do not change when you edit sliders elsewhere."),
    show_not_parameterized=False,
)
