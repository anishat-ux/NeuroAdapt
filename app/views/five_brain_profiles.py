"""EXPERIMENT nav page: Five Brain Profiles.

Thin wrapper over the shared saved-experiment workspace (`saved_experiments.render`) pinned to the
'Profiles & runs' sub-view. No separate execution or storage: it uses the one experiment store and
frozen engine. Select Reference or a disorder-inspired profile, adjust its controls, run and save.
"""
from app.views import saved_experiments as SE

SE.render(
    "runs",
    title="Five Brain Profiles",
    subtitle=("Select the Reference or one of the four disorder-inspired profiles, configure its parameters where "
              "allowed, then run and save it as an experiment. Run them one at a time, or use **Run all five primary "
              "profiles** to run and save the whole set at once."),
)
