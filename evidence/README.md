# Evidence registry

**Status: scaffold. No literature text has been reviewed.** Every row in `registry.csv` has
`source_status = recalled_unverified`: author-year citations were recalled from memory and
must be checked against the sources you supply. None of them is a verified reference, and
none is claimed to be.

## Rules

1. A qualitative finding never justifies an arbitrary numerical parameter. Where the
   "what it can justify" column says "existence/sign/form", the value remains exploratory.
2. `parameter_value_status` is `exploratory` unless a value has been shown to be empirically
   supported from a verified source. Currently every parameter is exploratory.
3. A row may only be set to `source_status = verified_from_supplied_text` together with the
   `verified_in` field (file and page/section of the supplied text).
4. The human transcriptomic findings stay separate from the assumed exposure mechanisms. The
   datasets do not measure repeated exposure and do not establish a causal vulnerability
   mechanism; they can only suggest which parameter families to explore (row E26).
5. Contested mechanisms (E07 astrocytic calcium to nucleotide release, E18 D2 potentiation
   without dopamine) are OFF by default and have independent switches.

## Columns

See `schema.md`. Coverage of parameters by evidence rows is printed by
`python scripts/run_reference_report.py --evidence-coverage` and checked in
`tests/test_evidence.py`.

## Completing it (Stage 5)

Replace each `Not identified (VERIFY)` and each recalled citation with the exact citation
from the supplied text, fill `species`, `brain_region` and `experimental_system_and_method`
from that text, and change `source_status` and `verified_in`. Update `evidence_type` and
the "can / cannot justify" columns from the verified source, not from memory.
