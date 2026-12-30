# Disorder-profile claim audit

Audit only. Verifies the identical-profiles claim against the configuration and checks that the presentation keeps the four required distinctions clean.

## Verification against the actual configuration

Loaded all five primary profiles through `app/core/profiles.py`:

| Profile | Values changed vs Reference | M_bias | parameterized |
|---|---|---|---|
| reference | 0 | 0.0 | False |
| bd_inspired | 0 | 0.0 | False |
| mdd_inspired | 0 | 0.0 | False |
| scz_inspired | 0 | 0.0 | False |
| adhd_inspired | 0 | 0.0 | False |

**Confirmed: the four disorder-inspired profiles are identical to the Reference** (zero changed values each). The presentation's central claim is true.

## Are the four distinctions kept clean?

The documents must distinguish (a) a mathematical Reference baseline, (b) a hypothetical disorder-inspired profile, (c) a biologically calibrated disorder model, (d) a clinically validated model.

- **(a) vs (c)/(d):** the docs repeatedly say the Reference is "a self-consistent mathematical baseline, not a clinically verified healthy brain" (Q&A; explanation). Clean.
- **(b) vs (c):** the docs say the disorder profiles are "hypothetical configurations ... currently hold the same values as the Reference" and that assigning disorder values "defensibly needs a measurement ... in compatible units" (Q&A; guide step 4). They never call the profiles calibrated. Clean.
- **(c) vs (d):** the docs never claim clinical validation; they state "not a diagnostic or validated model" (guide step 1). Clean.
- **Identical != equivalence:** stated explicitly in the guide, script, Q&A, and (verified in the prior checkpoint) in the app's comparison note. Clean.

## Wording that could blur the distinctions

- **Q&A, first answer** ("the conditions most discussed in the ... literature we reviewed"): this implies a literature-based selection that no research document supports. It does not blur (a)-(d), but it overstates the basis for *which* disorders were chosen. Flagged in the scientific-accuracy audit (claim 12) and corrections item M1.
- No other blurring found. The term "disorder-inspired" is used consistently and is appropriately hedged.

## Does the presentation imply the disorders were biologically modeled?

No. Every mention pairs the disorder name with "inspired", "hypothetical", "currently identical to Reference", or "no defensible values". A skeptical reader is told, in multiple places, that no disorder biology has been encoded.

## Verdict

The identical-profiles claim is factually correct and consistently, honestly presented. The four required distinctions are maintained. The only issue is the unsupported disorder-*selection* rationale in the first Q&A answer (minor, reword), not the identical-values framing itself.
