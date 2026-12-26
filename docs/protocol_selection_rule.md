# Pre-specified rule for choosing Experiment A and Experiment B protocols

Written BEFORE any altered condition (c10, c01, c11) was simulated under a candidate
protocol. The rule uses the **Reference condition only**. It must not be tuned after
looking at altered cells, and no protocol may be chosen because it makes the altered
condition look better or worse.

All parameter defaults remain frozen. Everything below is exploratory model behaviour, not
evidence about human neural systems.

## Experiment B (threshold challenge)

The current five-pulse Reference protocol, unchanged:
`A = 2, tau_p = 0.5 h, T_int = 24 h, n = 5, lead-in 24 h, T_rec = 168 h`.
The existing Reference result is preserved under the name
`Reference_five_pulse_persistent_state`.

## Experiment A (primary comparison) -- selection rule

From the Reference-only protocol scan, a candidate protocol qualifies as Experiment A if
ALL of the following hold:

1. **Recovery.** The Reference run, with `T_rec = 336 h`, is uncensored for the overall
   recovery criterion (all of G, S, U, W1, W2, Mr, Cy within tolerance for a 24 h
   confirmation interval) and ends within 1e-3 (scaled) of the baseline equilibrium.
   (See the amendment below for why `T_rec = 336 h`.)
2. **Safety margin on the state.** The smallest boundary ratio alpha* over the post-pulse
   states of the protocol is at least **1.5** (every post-pulse deviation could be
   scaled up by 50% before reaching the basin boundary).
3. **Safety margin on the protocol.** Every protocol in the neighbourhood
   `A x {0.8, 1, 1.2}`, `T_int x {0.8, 1, 1.25}`, `tau_p x {0.8, 1, 1.25}` (same n) also
   recovers. This guards against a protocol that sits next to the boundary in protocol
   space.
4. **Non-triviality.** The protocol still produces a measurable response in the
   Reference: the Reference peak firing response of the D1-type pool exceeds the outcome
   floor and `S_peak` exceeds the outcome floor (otherwise the comparison has nothing to
   measure).
5. **Repeated input.** `n >= 3`, so that adaptation across repeated pulses is observable.
6. **Closeness to Experiment B.** Among protocols meeting 1-4, prefer the one that
   changes the fewest of {n, A, T_int, tau_p} relative to Experiment B; ties are broken by
   the largest minimum alpha*.

If no scanned protocol meets 1-5, the failure is reported and the user decides; the rule
is not relaxed.

## What is reported for every candidate

Pulse count, amplitude, interval, pulse duration; Reference outcome (recovered / persistent
/ slow); minimum alpha* over post-pulse states; and the neighbourhood result. Distances are
reported for every scanned protocol so the choice is auditable.

## Amendment 1 (made before any altered condition was run under a candidate protocol)

Reason: the first Reference scan showed that with the frozen `T_rec = 168 h` even a SINGLE
pulse cannot be confirmed as recovered. The slowest required variable is `U`: its recovery
time under the 5% criterion is 167.4 h, and the 24 h confirmation interval then needs about
191 h. At `T_rec = 240 h` and `336 h` the same run is uncensored (recovery time 167.4 h,
limited by `U`).

Changes: (a) Experiment A uses `T_rec = 336 h` (twice the frozen default) so that slower
recovery of an altered condition is not hidden by censoring (an altered condition can still
be censored beyond 312 h); (b) requirement 5 (`n >= 3`) was added. Experiment B keeps
`T_rec = 168 h`, because it is persistent either way. The frozen parameter defaults are
unchanged; `T_rec` is a protocol setting, not a model parameter. These changes use
Reference results only.

## Result of applying the rule (Reference-only scan, before any altered cell was run)

Nine scanned protocols passed stage 1; all nine also passed criteria 1-5 in stage 2
(`experiments/protocol_transition_map.md`). The rule's tie-break (criterion 6) selects
**Experiment A = n 5, A 2, T_int 24 h, tau_p 0.1 h, T_rec 336 h** (one change from Experiment B).
Verified separately: for every post-pulse state of this protocol the feasible ray extends to
alpha_max >= 2.5 with no flip, so the boundary margin is at least 2.5 (a lower bound).

Limitation: the Reference stress response in this protocol is small (S_peak = 0.0023, about
2.3 times the outcome floor of 0.001), so stress-related contrasts will often fall inside the
neutral floor.

## Amendment 2 (declared BEFORE any altered condition was run; uses Reference results only)

Because the nominated protocol has a small Reference stress response, a SECONDARY protocol is
declared now, by a single objective criterion applied to the qualifying set: the qualifying
protocol with the largest Reference S_peak. That is **n 4, A 2, T_int 24 h, tau_p 0.25 h,
T_rec 336 h** (S_peak 0.108; all post-pulse feasible rays reach alpha_max >= 1.57 with no flip).
It is called **Experiment A (secondary)**. Both protocols are run and reported; neither is
preferred on the basis of altered-condition results.
