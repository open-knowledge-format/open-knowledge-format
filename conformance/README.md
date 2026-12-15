# OKF consumer conformance suite

Test vectors for the parts of OKF v0.3 where two consumers can disagree. They are not normative. If this suite and `SPEC.md` disagree, `SPEC.md` governs and this suite has a bug.

## Files

- `bundle/` is an OKF bundle. Each concept is small and isolates one rule: trust tiers (§5.3), staleness (§5.5), status and replacement (§5.4), and which files are concepts (§3.2).
- `expected.json` gives, for each concept ID, the result that a consumer must report when the current time is the `now` value in the file.
- `digest.json` has vectors for the draft content digests in SPEC.md Appendix C.2.

## Expected fields

| Field | Meaning |
| :---- | :---- |
| `trust` | `unverified`, `machine-confirmed`, or `human-reviewed`. |
| `stale` | `true` when `now >= stale_after`, or when `stale_after` cannot be parsed. |
| `status` | The status that the consumer reports. An absent status is `stable`. |
| `current` | `true` for `stable` and `draft`. `false` for `deprecated` and for any other value. |
| `verified_before_change` | `true` when verification events exist and all of them are older than `generated.at`. |
| `replacement_id` | The concept ID that `superseded_by` resolves to, only when the status is `deprecated`. |

`not_concepts` lists the Markdown files that a consumer must skip. Reserved files (`index.md`, `log.md`) and paths that start with `.` are not listed. They are not part of the result at all.

## Run it

`tests/test_conformance.py` runs the suite against the scan script of the `okf-consume` skill:

```
.venv/bin/pytest tests/test_conformance.py
```

To test another consumer, read `expected.json`, load `bundle/` with `now` fixed to the given value, and compare each field.
