"""Standard scientific-status wording shown in the app (single place, so pages cannot drift).
Symbols are written as `[[name]]` tokens and typeset as KaTeX once, here, by `app.core.mathtext.render`."""
from .mathtext import render as _r

MODEL_STATUS = _r(
    "NeuroAdapt is an exploratory mathematical model. Its parameters are exploratory placeholders and it is "
    "not biologically validated. It does not predict individual patients and does not establish causality."
)
REFERENCE = _r(
    "The Reference is a mathematical reference condition. It is not a validated typical human neural system."
)
M_BIAS = _r(
    "[[M_bias]] values other than $0$ are hypothetical mathematical perturbations. They are not clinically calibrated "
    "bipolar-disorder parameters and do not represent individual patients."
)
DOPAMINE = _r(
    "In the current model configuration dopamine is net protective (via the D2 term: lower mean activity, smaller "
    "activity-driven stress input, slower loss of repair reserve). This is a mathematical model result, not an "
    "established biological conclusion."
)
SENSITIVITY = _r(
    "Global sensitivity screening uses PRCC on valid draws. Sobol analysis was not completed: even after the documented "
    "reparameterization of [[C_S]] and [[f_conv]], $31.0\\%$ of $10{,}000$ draws were invalid ($27.1\\%$ because the calibrated baseline "
    "cytokine $\\mathrm{Cy}_0$ exceeds $2$, the top of the [[C_S]] range; $4.0\\%$ because the admissible [[f_conv]] interval was empty), far above "
    "the pre-specified $2\\%$ limit, so no imputation or forced run was allowed."
)
ANIMATION = _r(
    "The circuit animation is a schematic driven by computed model trajectories. It is not an anatomical or molecular "
    "reconstruction."
)
PROTOCOL_B = _r(
    "Experiment B demonstrates the persistent-state behavior (bistability) of the model. It is not presented as a "
    "typical biological response."
)
