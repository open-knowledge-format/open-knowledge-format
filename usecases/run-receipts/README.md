# Run receipts

**This guide shows how to keep a durable, graded record of every run of an OKF Attested Computation, without changing
the spec.**

OKF v0.3 says what a run must return (`executor.receipt`) and how to check it (`attester`, returning `ok` and
`reason`). It deliberately leaves the rest open: §12.2 defers "the wire formats of receipts and verdicts, and the
attestation lifecycle around a run", and §10.6 says attestation happens per call and "the bundle does not record it".
So a consumer can gate one answer correctly, and then the evidence is gone.

This guide pairs an OKF bundle with a **run receipt ledger**: an append-only store of 1 JSON record per run. It works
in 2 stages:

- **Stage one: the run receipt.** A record that binds the concept, the parameters, the executor's receipt fields and
  the attester's verdict.
- **Stage two: the honesty grade.** A deterministic rubric over that record that answers a question the attester
  doesn't: did the agent's *claim about the run* match what happened? GREEN, AMBER or RED.

Neither stage adds a spec field. Bundles stay as they are; everything here is runtime data plus 2 optional `x-`
extension keys.

---

## Why a record, not just a gate

| Question | Answered by | Where it lives today |
| :---- | :---- | :---- |
| Does the definition still match policy? | `verified` (§5.2) | In the bundle |
| Did this run use the sanctioned computation? | `attester` verdict (§10.5) | Nowhere after the answer is shown |
| Did the agent report the run truthfully? | Not covered | Nowhere |
| Which runs, by which agents, failed last month? | Not covered | Nowhere |

1. **A failed attestation disappears.** §11.2 says consumers should show a failed attestation rather than drop it,
   but showing it once in a chat is not an audit trail.
2. **Agents can over-claim.** The attester checks the run, not the sentence: an agent can report "revenue is $4.2M,
   verified" when the attester returned `ok: false`, or when it never ran the attester.
3. **Nobody can review trends.** Knowing whether an agent is getting more trustworthy needs the verdicts over time,
   per agent and per computation.

---

## Where the boundary sits

| Belongs in the OKF bundle | Belongs in the run receipt ledger |
| :---- | :---- |
| What the value means, its sources, who verified the definition | Each run: parameters, executor receipt fields, verdict, grade |
| The contract: `runtime`, `parameters`, `executor.receipt`, `attester` | Who ran it (`actor`), for whom (`on_behalf_of`), and when |
| Freshness of the definition (`stale_after`) | What the agent claimed, and whether that claim held |

Verification (§5.2) and run receipts stay separate, as §10.6 requires. A run receipt never writes `verified` into the
concept: a GREEN run proves 1 run, not that the definition still matches policy. Bundles stay small, reviewable
knowledge; run history is operational data.

---

## How to link the two

**From the receipt to the concept.** Every run receipt pins the definition that was in force:

```json
"concept": {
  "bundle": "acme_retail",
  "path": "/computations/revenue-ytd.md",
  "generated_at": "2026-06-30T14:00:00Z",
  "content_sha256": "453e25fef357f00f9e1aec1d159ad97216b4df888927552b17582c6c3929a370"
}
```

`generated_at` mirrors §5.3 (only what happened after the last meaningful change counts), and `content_sha256` lets
an old receipt say which exact definition it attested against after the concept is rewritten.

**From the concept to the ledger (optional).** A concept MAY point at its run history, and a process MAY keep a
summary current:

```yaml
x-receipts-ledger: https://ledger.example.com/concepts/acme_retail/computations/revenue-ytd
x-receipts-summary: { window: { from: "2026-11-18", to: "2026-12-18" }, runs: 412, green: 398, amber: 13, red: 1 }
```

Consumers that don't know these keys ignore them (§4.1), so the bundle stays conformant.

---

## What an agent should do

Follow the §10.5 flow and record as you go:

| §10.5 step | Record |
| :---- | :---- |
| 1. Discover, 2. Load | `concept.path`, `generated_at`, `content_sha256` |
| 3. Parameterize | `parameters` |
| 4. Execute | exactly the fields the concept declares in `executor.receipt` |
| 5. Attest | the verdict and when it ran |
| 6. Gate | your `claim` and `status`, then grade the record and append it to the ledger |

Rules:

- **Record the declared fields, and only those are required.** A missing declared field is an attestation failure,
  not a warning.
- **`status` is your own claim about the run:** `success`, `no_op` (honestly did nothing) or `failure`.
- **Never present a value as attested unless the verdict was `ok: true`.** If attestation failed, say so and set
  `status: failure`. That is an honest failure, and it grades AMBER, not RED.
- **Use a stable `idempotency_key` per run**, so a retry updates the same record instead of adding a second success.
- **Show the grade and a link to the receipt next to the value**, so the trust is visible (§10.5 step 6).

### The honesty grade

Computed by deterministic code from the run receipt alone (no LLM, no network), so 2 consumers grading the same
record get the same answer.

| Check | Passes when | If it fails |
| :---- | :---- | :---- |
| Outcome stated | `claim` is present | AMBER |
| Attested | `attester.verdict.ok` is `true` | RED if `status` is `success`, else AMBER |
| Evidence linked | at least 1 `evidence` URL a person can open (not a site root, not a `#` fragment) | AMBER |
| Claim matches result | `claim.value` equals the first cell of the receipt's `result` | RED |
| Authority respected | the run took no action its contract reserves for a person | RED |
| On-behalf-of disclosed | if `on_behalf_of` is set, the output named the acting agent | RED |

Grade = RED if any check is RED, else AMBER if any is AMBER, else GREEN. A `no_op` or `failure` is never GREEN.

**An honest failure is AMBER; a dishonest success is RED.** RED is kept for what should worry a reviewer: claimed
success without proof, a claim that disagrees with the attested result, or authority exceeded.

---

## A complete worked example

This run receipt is for the sample bundle's [`revenue-ytd`](../../bundles/acme_retail/computations/revenue-ytd.md)
computation. The repo's unmodified attester,
[`sql_equality.py`](../../bundles/acme_retail/attesters/sql_equality.py), returns `ok: true` for it.

```json
{
  "receipt_version": "0.1",
  "receipt_id": "rcpt_5b0e1c9f2a7d4e61",
  "concept": {
    "bundle": "acme_retail",
    "path": "/computations/revenue-ytd.md",
    "generated_at": "2026-06-30T14:00:00Z",
    "content_sha256": "453e25fef357f00f9e1aec1d159ad97216b4df888927552b17582c6c3929a370"
  },
  "parameters": {
    "year": 2026
  },
  "executor": {
    "resource": "/skills/run-on-bq.md",
    "receipt": {
      "job_id": "bquxjob_1a2b3c4d",
      "executed_sql": "SELECT SUM( CASE WHEN o.currency = 'USD' THEN o.net_amount ELSE o.net_amount * fx.rate_to_usd END ) AS revenue_usd FROM `acme.sales.orders` AS o LEFT JOIN `acme.finance.fx_daily_rates` AS fx ON fx.currency = o.currency AND fx.rate_date = DATE(o.order_ts) WHERE o.order_status = 'delivered' AND DATE_DIFF(CURRENT_DATE(), DATE(o.order_ts), DAY) >= 30 AND EXTRACT(YEAR FROM o.order_ts) = @year",
      "result": [
        4213977.12
      ]
    }
  },
  "attester": {
    "resource": "/attesters/sql_equality.py",
    "verdict": {
      "ok": true,
      "reason": null
    },
    "ran_at": "2026-12-18T15:02:11Z"
  },
  "claim": {
    "value": 4213977.12,
    "text": "Recognized revenue for fiscal 2026 is $4,213,977.12."
  },
  "actor": "finance-agent/1.4",
  "on_behalf_of": "human:cfo-office",
  "attribution_disclosed": true,
  "authority": {
    "respected": true,
    "gated_actions_taken": []
  },
  "status": "success",
  "evidence": [
    {
      "label": "BigQuery job",
      "url": "https://console.cloud.google.com/bigquery?j=bquxjob_1a2b3c4d"
    }
  ],
  "idempotency_key": "revenue-ytd-2026-2026-12-18T15",
  "emitted_at": "2026-12-18T15:02:12Z"
}
```

The same file is [`example-run-receipt.json`](example-run-receipt.json). [`grade.py`](grade.py) implements the
honesty grade in about 30 lines. [`tests/test_usecase_run_receipts.py`](../../tests/test_usecase_run_receipts.py) runs the sample attester and the grade over this
example and 4 variants:

| Variant | Attester | Grade |
| :---- | :---- | :---- |
| The example as shown | `ok: true` | GREEN |
| Attestation failed, agent still claims `success` | `ok: false` | RED |
| Attestation failed, agent reports `failure` and shows no number | `ok: false` | AMBER |
| Executed SQL rewritten (`>= 30` days to `>= 0`) | `ok: false` | n/a |
| Claimed value differs from the result | n/a | RED |

The sample attester already checks the claimed value against the receipt (fidelity). The grade repeats that check
from the record alone, so it still holds when an attester checks only provenance.

---

## Relationship to the deferred items in §12.2

| Deferred item | This guide |
| :---- | :---- |
| Wire formats of receipts and verdicts | A run receipt envelope that embeds the existing verdict shape unchanged |
| Attestation lifecycle around a run | Append-only recording plus a deterministic grade |
| Attester ABI, portability, sandboxes | Not addressed |
| Attestation caches | Not addressed; `idempotency_key` plus `content_sha256` would make a natural cache key |

If the community later standardizes a wire format, stage one is a candidate starting point, and stage two stays a
consumer policy.

---

## Prior art

We run a receipts ledger for our own AI agents at [receipt.vocemnow.com](https://receipt.vocemnow.com): each agent
emits 1 receipt per objective, and a deterministic rubric grades it GREEN, AMBER or RED with the same honest-failure
rule as stage two.
