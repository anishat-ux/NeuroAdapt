# Evidence registry schema (`registry.csv`)

| Column | Meaning | Allowed values |
|---|---|---|
| `id` | Stable id (E01, E02, ...) | unique |
| `claim` | The biological relationship or modelling assumption | free text |
| `equation_ids` | Where it enters the model | e.g. `E2`, `algebra N1,N2`, `none` |
| `parameter_symbols` | Registry names of the parameters it concerns, `;`-separated | names in `parameter_registry.csv`, or `none` |
| `citation` | Exact citation. For recalled items it is marked `(recalled ...; VERIFY)` | free text |
| `source_status` | Provenance of the citation | `recalled_unverified`, `verified_from_supplied_text` |
| `verified_in` | File and location in the supplied text. Required when `verified_from_supplied_text` | free text or empty |
| `species`, `brain_region`, `experimental_system_and_method` | From the source (unverified while recalled) | free text |
| `evidence_type` | `directly_measured`, `indirectly_supported`, or `contested` | enumerated |
| `what_it_can_justify` | What the evidence supports in this model | free text |
| `what_it_cannot_justify` | What it does not support | free text |
| `parameter_value_status` | `empirically_supported` or `exploratory` | enumerated |
| `notes` | Caveats | free text |
