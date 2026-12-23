# Operating models in OKF

> **Status:** Draft use case proposed for community discussion. Contributed by opmodal, from the OPmL export schema for governed operating models.

**This guide shows how to represent an operating model as an OKF bundle: its processes, the suppliers, inputs, outputs, and customers around them (SIPOC), the roles and systems that carry them, and the controls that govern them.**

An operating model says how an organization does its work and who answers for it. Ask an agent "who owns this process", "what feeds that one", or "what breaks if this system changes", and the answer has to come from a structured record that is current and was reviewed. In most organizations the parts sit apart: a process map in a diagramming tool, a RACI spreadsheet, an org chart, a system inventory, and a control register that disagree at the edges.

An OKF bundle suits this knowledge because it is small enough to read, reviewable in version control, and honest about its own trust. This guide maps SIPOC (Suppliers, Inputs, Process, Outputs, Customers) onto OKF concept types, uses the core trust vocabulary for accountability, and adds five extension keys for facts core does not name. A complete sample bundle sits next to this guide in [`sample-bundle/`](sample-bundle/): a fictional insurer, 14 concepts, validated with no errors or warnings.

## At a glance

```yaml
type: Process
title: Claims Notification and Triage
x-opmodal-code: "P-01"
x-opmodal-owner: "human:sarah-whitfield"
x-opmodal-relations:
  - { type: feeds, target: /processes/claims-settlement.md }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:30:00Z" }
stale_after: "2027-11-30T00:00:00Z"
```

The `type` makes the file a concept. The `# SIPOC` table on the page links its supplier, input, output, and customer. `x-opmodal-owner` names the person who answers for it, `verified` records the sign-off, and `stale_after` says when the sign-off must be renewed.

---

## 1. The problem

**Operating-model knowledge decides real work, and it lives in scattered documents.** A typical firm keeps its process map in a diagramming tool, ownership in a spreadsheet, systems in a configuration inventory, controls in a risk register, and the steps themselves in a procedure document. Each copy is maintained by a different team and goes stale on its own schedule. Asked "who owns the claims settlement process" or "what breaks if the policy administration system is unavailable", an agent either cannot answer or answers from the most recently edited document, with no way to tell how current or approved that answer is.

**Three things are needed, and a flat document cannot give any of them.** A concept per element, with a type: a page for each process, supplier, input, output, customer, role, system, and control, small enough to link, review, and retire on its own. Trust that can be read off the record: who is accountable for this process, which named person signed it off, and whether the sign-off still applies after the last change. A graph: "who owns X", "what feeds Y", and "what breaks if Z changes" are queries over relationships, so the links between concepts have to be the operating model, not a diagram someone exported.

**Where the boundary sits.** SIPOC is a diagram convention, not a file format. There is no second artifact for OKF to sit beside here; the map itself is the knowledge. The useful boundary is between the reviewed operating model, which is this bundle, and the systems of record (the workflow tool, the HR directory, the GRC register) that hold the live rows and timestamps. A bundle generated from those systems is a view: the systems stay the record. That division is what makes the trust fields meaningful. The bundle states what the governed record holds, and the generator writes the values.

**What OKF already gives.** A bundle is a directory of Markdown files with YAML frontmatter, one concept per file, where `type` is required and any other key is optional (§3, §4). Links between concepts are standard Markdown links and form the bundle graph (§6). Provenance, trust, and lifecycle have a small vocabulary: `sources`, `generated`, `verified`, `status`, `superseded_by`, `stale_after` (§5). OKF deliberately does not fix a taxonomy of concept types; a producer names its own. That is exactly what an operating model needs: eight type names of its own and five extension keys for facts the core does not cover.

## 2. Mapping SIPOC to OKF

**One concept per element, each with its own type.** A process, each of its suppliers, inputs, outputs, and customers, and the roles, systems, and controls around it are separate concepts, one per Markdown file. Each carries a `type` from a small vocabulary defined by this guide:

| SIPOC element | `type` | What the page states |
| :---- | :---- | :---- |
| Supplier | `Supplier` | A party that provides an input; external, or internal to the firm. |
| Input | `Input` | What a process consumes, with its contents. |
| Process | `Process` | The work: its steps, its owner, its paths to the other elements. |
| Output | `Output` | What a process produces and who receives it. |
| Customer | `Customer` | The party that receives an output. |
| Roles, systems, controls | `Role`, `System`, `Control` | The supporting concepts a process page points at: who does the work, where it runs, and what governs it. |

**The type values are a convention of this guide, not a change to OKF.** OKF registers no type names and requires consumers to accept unknown ones (§4.1). Producer schemas can name the types they emit.

### Folder layout

One folder per type, one concept per file, one `index.md` per folder:

```text
sample-bundle/
  index.md            okf_version "0.3", title, description
  log.md
  processes/          claims-notification-and-triage.md, claims-settlement.md,
                      claims-settlement-manual.md (retired)
  suppliers/          motor-repair-network.md
  inputs/             claim-notification.md, repair-estimate.md
  outputs/            triage-decision.md, settlement-payment.md
  customers/          policyholder.md
  roles/              claims-team-leader.md, claims-handler.md
  systems/            claims-management-system.md, policy-administration-system.md
  controls/           four-eyes-settlement-approval.md
```

### Stating a process SIPOC

The process page states its SIPOC in a `# SIPOC` section, as a two-column table of element role and linked concepts:

| Element | Concepts |
| :---- | :---- |
| Suppliers | [Policyholder](sample-bundle/customers/policyholder.md) (notifies the claim) |
| Inputs | [Claim Notification](sample-bundle/inputs/claim-notification.md) |
| Outputs | [Triage Decision](sample-bundle/outputs/triage-decision.md) |
| Customers | [Claims Handler](sample-bundle/roles/claims-handler.md) (receives the routed claim) |

The links are ordinary OKF links, so the bundle graph already contains every SIPOC edge. The row label is what gives each edge its kind in readable prose, which is where §6.1 places it. Each element page links back to the process or processes it belongs to, so a consumer can walk the graph in either direction. Where one party holds two SIPOC roles, the party stays one concept and the links express both roles: the Policyholder in the sample supplies the Claim Notification and is the customer who receives the Settlement Payment.

### Frontmatter used, by type

| Type | Fields in the sample |
| :---- | :---- |
| `Process` | `type`, `title`, `description`, `tags`; `x-opmodal-code`, `x-opmodal-owner`, `x-opmodal-department`, `x-opmodal-platform-status`, `x-opmodal-relations`; `generated`, `verified`, `stale_after`, `sources` |
| `Supplier`, `Input`, `Output`, `Customer` | `type`, `title`, `description`, `tags`; `generated`, `verified`; `sources` where a source document backs the description |
| `Role` | `type`, `title`, `description`, `tags`; `generated`, `verified` |
| `System` | `type`, `title`, `description`, `tags`; `x-opmodal-owner`; `generated`, `verified` |
| `Control` | `type`, `title`, `description`, `tags`; `x-opmodal-owner`, `x-opmodal-relations`; `generated`, `verified`, `stale_after`, `sources` |

Only `type` is required by OKF; every other field above is optional and carries meaning when present.

### Worked files, one per type

Each file below is a verbatim copy of a concept from the sample bundle.

**Process**, `processes/claims-notification-and-triage.md`:

````markdown
---
type: Process
title: Claims Notification and Triage
description: Receive a first notification of loss, validate cover, and route the claim to the right handler.
tags: [claims, motor, triage]
x-opmodal-code: "P-01"
x-opmodal-owner: "human:sarah-whitfield"
x-opmodal-department: "Claims"
x-opmodal-platform-status: "Signed Off"
x-opmodal-relations:
  - { type: feeds, target: /processes/claims-settlement.md }
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:30:00Z" }
stale_after: "2027-11-30T00:00:00Z"
sources:
  - id: claims-handling-policy
    resource: https://wiki.tarnside.example/claims/handling-policy
    title: Claims Handling Policy
    author: "team:claims-operations"
    last_modified: "2026-10-01T00:00:00Z"
---

# Overview

Claims Notification and Triage is the entry point for every motor claim. It
receives a [Claim Notification](../inputs/claim-notification.md) from the
[Policyholder](../customers/policyholder.md) or their broker, confirms that a
policy is in force in the
[Policy Administration System](../systems/policy-administration-system.md), and
routes the claim to a [Claims Handler](../roles/claims-handler.md).

Triage is completed within one working day of notification, per the Claims
Handling Policy.[^claims-handling-policy]

# SIPOC

| Element | Concepts |
| :---- | :---- |
| Suppliers | [Policyholder](../customers/policyholder.md) (notifies the claim) |
| Inputs | [Claim Notification](../inputs/claim-notification.md) |
| Outputs | [Triage Decision](../outputs/triage-decision.md) |
| Customers | [Claims Handler](../roles/claims-handler.md) (receives the routed claim) |

# Steps

1. The [Claims Handler](../roles/claims-handler.md) receives the
   [Claim Notification](../inputs/claim-notification.md) in the
   [Claims Management System](../systems/claims-management-system.md).
2. The handler validates that a policy is in force in the
   [Policy Administration System](../systems/policy-administration-system.md).
3. The handler records the [Triage Decision](../outputs/triage-decision.md):
   the cover outcome, the assigned handler, and the priority.
4. The decision feeds [Claims Settlement](claims-settlement.md).

# Accountability

The process is owned by the
[Claims Team Leader](../roles/claims-team-leader.md), Sarah Whitfield, and runs
in the [Claims Management System](../systems/claims-management-system.md).

[^claims-handling-policy]: Claims Handling Policy
````

**Supplier**, `suppliers/motor-repair-network.md`:

````markdown
---
type: Supplier
title: Motor Repair Network
description: Approved network of independent repairers that provides repair estimates and repair capacity.
tags: [claims, motor, supplier]
x-opmodal-relations:
  - { type: supplies, target: /inputs/repair-estimate.md }
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:priya-nair", at: "2026-11-14T09:10:00Z" }
sources:
  - id: supplier-register
    resource: https://wiki.tarnside.example/claims/repair-network
    title: Approved repair network register
    author: "team:claims-operations"
    last_modified: "2026-10-20T00:00:00Z"
---

# Overview

The Motor Repair Network is an external supplier of repair capacity and costed
repair estimates to Tarnside Assurance. It supplies the
[Repair Estimate](../inputs/repair-estimate.md) input to
[Claims Settlement](../processes/claims-settlement.md).[^supplier-register]

[^supplier-register]: Approved repair network register
````

**Input**, `inputs/claim-notification.md`:

````markdown
---
type: Input
title: Claim Notification
description: A first notification of loss from a policyholder or broker.
tags: [claims, input]
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:45:00Z" }
sources:
  - id: claims-handling-policy
    resource: https://wiki.tarnside.example/claims/handling-policy
    title: Claims Handling Policy
    author: "team:claims-operations"
    last_modified: "2026-10-01T00:00:00Z"
---

# Overview

A Claim Notification is the first notification of a loss: the policy number,
the date and time of the loss, a description, and contact details. It is
provided by the [Policyholder](../customers/policyholder.md) or their broker
and received in the
[Claims Management System](../systems/claims-management-system.md).

It is the input to
[Claims Notification and Triage](../processes/claims-notification-and-triage.md).[^claims-handling-policy]

# Contents

| Field | Example |
| :---- | :---- |
| Policy number | MO-2026-004182 |
| Date and time of loss | 2026-11-03T06:40:00Z |
| Description | Windscreen and bonnet damage from a storm |
| Contact details | Policyholder name, phone, and email |

[^claims-handling-policy]: Claims Handling Policy
````

**Output**, `outputs/triage-decision.md`:

````markdown
---
type: Output
title: Triage Decision
description: The recorded decision that validates cover, assigns a handler, and routes the claim to settlement.
tags: [claims, output, triage]
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:50:00Z" }
sources:
  - id: claims-handling-policy
    resource: https://wiki.tarnside.example/claims/handling-policy
    title: Claims Handling Policy
    author: "team:claims-operations"
    last_modified: "2026-10-01T00:00:00Z"
---

# Overview

The Triage Decision is the output of
[Claims Notification and Triage](../processes/claims-notification-and-triage.md):
the recorded cover outcome, the assigned
[Claims Handler](../roles/claims-handler.md), and the priority. It is the input
that starts [Claims Settlement](../processes/claims-settlement.md).[^claims-handling-policy]

# Contents

| Field | Description |
| :---- | :---- |
| Cover outcome | Covered, not covered, or refer |
| Assigned handler | The [Claims Handler](../roles/claims-handler.md) |
| Priority | Standard or urgent |
| Recorded at | When the decision was saved in the [Claims Management System](../systems/claims-management-system.md) |

[^claims-handling-policy]: Claims Handling Policy
````

**Customer**, `customers/policyholder.md`:

````markdown
---
type: Customer
title: Policyholder
description: The insured customer who notifies a claim and receives the settlement.
tags: [claims, customer, external]
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:55:00Z" }
sources:
  - id: claims-handling-policy
    resource: https://wiki.tarnside.example/claims/handling-policy
    title: Claims Handling Policy
    author: "team:claims-operations"
    last_modified: "2026-10-01T00:00:00Z"
---

# Overview

The Policyholder is the insured customer. In the claims SIPOC the same party
appears in two roles: it supplies the
[Claim Notification](../inputs/claim-notification.md) to triage, and it is the
customer who receives the
[Settlement Payment](../outputs/settlement-payment.md).[^claims-handling-policy]

One concept represents the party; links from the two processes express the two
SIPOC roles.

[^claims-handling-policy]: Claims Handling Policy
````

**Role**, `roles/claims-team-leader.md`:

````markdown
---
type: Role
title: Claims Team Leader
description: The role accountable for the claims processes and their operating-model records.
tags: [claims, role]
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:priya-nair", at: "2026-11-14T09:15:00Z" }
---

# Overview

The Claims Team Leader is accountable for the claims processes and signs off
their operating-model records. The role is held by Sarah Whitfield
(`human:sarah-whitfield`).

It owns
[Claims Notification and Triage](../processes/claims-notification-and-triage.md),
[Claims Settlement](../processes/claims-settlement.md), and the
[Four-Eyes Settlement Approval](../controls/four-eyes-settlement-approval.md)
control.
````

**System**, `systems/claims-management-system.md`:

````markdown
---
type: System
title: Claims Management System
description: The claims record of truth where notifications, decisions, reserves, and payments are recorded.
tags: [claims, system]
x-opmodal-owner: "team:claims-platform"
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:priya-nair", at: "2026-11-14T09:25:00Z" }
---

# Overview

The Claims Management System is the record of truth for claims. Every
[Claim Notification](../inputs/claim-notification.md),
[Triage Decision](../outputs/triage-decision.md), reserve, and
[Settlement Payment](../outputs/settlement-payment.md) is recorded in it, and
it supports both
[Claims Notification and Triage](../processes/claims-notification-and-triage.md)
and [Claims Settlement](../processes/claims-settlement.md).

It is owned by the Claims Platform team (`team:claims-platform`).
````

**Control**, `controls/four-eyes-settlement-approval.md`:

````markdown
---
type: Control
title: Four-Eyes Settlement Approval
description: A second-person approval required before a settlement above the handler's authority is paid.
tags: [claims, control]
x-opmodal-owner: "human:sarah-whitfield"
x-opmodal-relations:
  - { type: controls, target: /processes/claims-settlement.md }
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:40:00Z" }
stale_after: "2027-11-30T00:00:00Z"
sources:
  - id: settlement-authority-matrix
    resource: https://wiki.tarnside.example/claims/settlement-authority
    title: Settlement Authority Matrix
    author: "team:claims-operations"
    last_modified: "2026-09-15T00:00:00Z"
---

# Overview

The Four-Eyes Settlement Approval control requires a second person, the
[Claims Team Leader](../roles/claims-team-leader.md), to approve a settlement
above the authority set by the Settlement Authority Matrix[^settlement-authority-matrix]
before the [Settlement Payment](../outputs/settlement-payment.md) is released.
It applies to [Claims Settlement](../processes/claims-settlement.md).

# Operation

1. The [Claims Handler](../roles/claims-handler.md) proposes the settlement in
   the [Claims Management System](../systems/claims-management-system.md).
2. The Claims Team Leader reviews the proposal, the
   [Repair Estimate](../inputs/repair-estimate.md) where one exists, and the
   authority on the matrix.
3. The approval is recorded against the claim. An unapproved settlement above
   authority cannot be released.

# Failure modes

- A settlement paid without the second approval.
- An approval given by the same person who proposed the settlement.

[^settlement-authority-matrix]: Settlement Authority Matrix
````

---

## 3. Accountability and trust

**One actor convention runs through the whole bundle.** OKF §7 defines actor IDs as `<scheme>:<id>` (for people, teams, and automated processes) or `<producer>/<version>` for a tool or agent. The core uses them in `generated.by`, `verified[].by`, and `sources[].author`. This guide uses the same strings in `x-opmodal-owner`, so an owner is read exactly as a verifier is.

| Actor | Means | In the sample |
| :---- | :---- | :---- |
| `human:<id>` | A named person. | `human:sarah-whitfield`, the Claims Team Leader, accountable owner of both live processes and the control, and the signer of their records. |
| `team:<id>` | A group of people. | `team:claims-platform`, owner of the Claims Management System; `team:claims-operations`, author of the policy documents in `sources`. |
| `process:<id>` | An automated process. | `process:claims-controls-check`, a nightly check on Claims Settlement; `process:platform-inventory`, the nightly check that verifies the Policy Administration System. |
| `<producer>/<version>` | A tool or agent. | `opmodal-export/1.12`, the exporter written into `generated.by`. |

**The trust vocabulary maps onto governance facts.**

| Field | What it records | In the sample |
| :---- | :---- | :---- |
| `generated` | `{ by, at }`: which producer wrote the content, and when the content last changed in meaning | `by: "opmodal-export/1.12"`, `at: "2026-11-10T08:00:00Z"` |
| `verified` | The checks that confirmed the concept, each `{ by, at }` | The Claims Team Leader's sign-off on 12 November 2026; a nightly `process:claims-controls-check` on 11 November |
| `x-opmodal-owner` | The actor accountable for the concept | `human:sarah-whitfield` on both live processes and the control; `team:claims-platform` on a system |
| `sources` | What the content derives from, with credibility signals | The Claims Handling Policy and the Settlement Authority Matrix, authored by `team:claims-operations` |
| `stale_after` | The instant the record must be re-certified | 30 November 2027 on the two live processes and the control |

**A named owner does not by itself make a concept human-reviewed.** The trust tier is calculated from `verified` alone (§5.3): unverified when no event is current, machine-confirmed when only non-`human:` actors have current events, and human-reviewed when a current event names a `human:` actor. An `x-opmodal-owner` of `human:sarah-whitfield` tells a reader who answers for the concept; the `human:` event in `verified` is the evidence that the person confirmed the text. In the sample, 13 of 14 concepts are human-reviewed. The Policy Administration System is machine-confirmed: its only verification is the nightly `process:platform-inventory` check. That is the rule working as intended, not a gap in the bundle.

**Why named individuals matter in regulated firms.** In financial services, accountability regimes such as the UK Senior Managers and Certification Regime require a named individual to be accountable for each activity a firm carries out, and a supervisor expects evidence that someone approved the description of a process. Two OKF rules support that directly. A `team:` verifier never reaches the human-reviewed tier, because a team name does not identify the person who did the check (§7): so an organization cannot claim human review on the strength of a group sign-off. And a verification stops counting when the content changes (§5.3): so a sign-off cannot outlive the text it approved. An agent can therefore answer not only who owns a process, but whether a named person confirmed the current text.

**Sign-off is re-earned after every meaningful change.** When the content changes, the producer moves `generated.at` forward. Every `verified` event older than it stops being current and is kept in the file as history; the tier falls back until a person verifies again. This is the property an operating-model record needs: a process edited after review is not still human-reviewed just because it once was. A generator must not keep `verified.at` older than a meaningful edit to the content.

**Do not overload `stale_after` with business deadlines.** `stale_after` is a review date, not the due date of a task in the process. Map the platform's certification or re-review cycle to `stale_after`, and keep business dates (a task's due date, an SLA) as extension keys. An empty or unknown review date is omitted; OKF says not to invent one (§5.5).

## 4. Lifecycle: process versions and retirement

**A process concept has two separate clocks.** Whether it is current is `status`; whether its review has expired is `stale_after`. They answer different questions and should not be set from the same date.

**Retirement uses `status: deprecated` and `superseded_by`.** When a process is replaced, keep its file where it is, set `status: deprecated`, and point `superseded_by` at the concept that replaces it:

```yaml
---
type: Process
title: Claims Settlement (Manual)
description: Retired manual claims settlement process, replaced by Claims Settlement in September 2026.
tags: [claims, motor, retired]
status: deprecated
superseded_by: /processes/claims-settlement.md
x-opmodal-code: "P-02-M"
x-opmodal-owner: "human:sarah-whitfield"
x-opmodal-department: "Claims"
x-opmodal-platform-status: "Archived"
generated: { by: "opmodal-export/1.12", at: "2026-09-30T09:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-09-30T09:30:00Z" }
sources:
  - id: retirement-note
    resource: https://wiki.tarnside.example/claims/retirement-2026-09
    title: Manual settlement retirement note
    author: "team:claims-operations"
    last_modified: "2026-09-28T00:00:00Z"
---
```

Consumers that filter to current knowledge exclude a deprecated concept and follow `superseded_by` to the replacement (§5.4). Keeping the old path also keeps old links working: a stored reference to `processes/claims-settlement-manual.md` still resolves, and a reader arriving there is sent to [Claims Settlement](sample-bundle/processes/claims-settlement.md). The retired file keeps its definition and its verification history; it is history, not garbage.

**A revised process is the same concept, not a new one.** When a process changes in place (same code, same path), update the content, move `generated.at`, and add a fresh verification event. Do not mint a new concept file per revision: links, ownership, and the graph would churn for no gain, and history is already kept by the source system and by git. The rule of thumb: a new path is for a new identity or a replacement process; a revised version stays at its path.

**Never reuse a path for a different concept.** When a concept is moved or renamed, keep a short deprecated concept at the old path whose `superseded_by` points at the new path (§5.4). That way a link written against the old path resolves and redirects. If a revision also changes the definition enough that old statements are no longer true, the old statement stays behind as the deprecated file and the new one starts clean.

**Superseded is not stale.** A deprecated concept that is still fresh (or has no `stale_after`) is simply retired. A current concept past `stale_after` is still current, but its review has expired and consumers should say so (§5.5). In the sample the retired process carries no `stale_after`: there is no future review to schedule for a record that is history.

## 5. Extensions

OKF core covers concept shape, links, provenance, trust, and lifecycle. An operating model needs five more facts. All five follow the extension key rules of §4.1: they are permitted at every level, consumers must not reject them, and this guide prefixes them `x-opmodal-` (`x-<producer>-<name>`).

| Key | On | Holds | Why core was not enough | Candidate for core? |
| :---- | :---- | :---- | :---- | :---- |
| `x-opmodal-code` | `Process` | A stable business identifier, for example `P-01` | `title` is a display name that can change; `resource` is the URI of a real underlying asset, and a process is an abstract idea so it has none. The code is the key other systems cite. | No. Producer identity. |
| `x-opmodal-owner` | `Process`, `Control`, `System` | The actor accountable for the concept | The actor convention (§7) exists for who generated, verified, and authored a source. Nothing in core names who answers for the concept. | Worth discussing: every domain has an owner (a table, a metric, a process). |
| `x-opmodal-department` | `Process` | The organizational home, for example `Claims` | `tags` are cross-cutting and unordered; a department is one hierarchical fact. | No. Domain specific. |
| `x-opmodal-platform-status` | `Process` | The source workflow state verbatim, for example `Signed Off` | `status` is the OKF lifecycle (draft, stable, deprecated) and must keep that meaning. The workflow vocabulary (Draft, In Review, Signed Off, Archived) is still wanted as evidence. | No. Producer specific. |
| `x-opmodal-relations` | `Process`, `Supplier`, `Control` | Typed, directed edges: a list of `{ type, target }` | Links are untyped (§6.1). The kind of a relation lives in the prose next to the link, which a consumer cannot read mechanically. | **Yes, the strongest candidate**, and already under discussion. |

**Typed relations use the shape proposed in issue #11.** The entries in `x-opmodal-relations` follow the entry shape already proposed for a possible core key in [`open-knowledge-format/open-knowledge-format#11`](https://github.com/open-knowledge-format/open-knowledge-format/issues/11) (`type`, `target`, and optionally `kind`, `evidence`, `note`). This guide adopts that shape under an extension key rather than proposing a second one; if a core `relations` key lands, the migration is a rename. A `target` is a path resolved as §6: a leading `/` resolves from the bundle root, otherwise from the containing file's directory. The sample writes the root form.

The relation types this guide uses:

| `type` | Direction | Meaning |
| :---- | :---- | :---- |
| `feeds` | `Process` → `Process` | The output of the source is an input of the target. |
| `supplies` | `Supplier` → `Input` | The supplier provides the target input. |
| `controls` | `Control` → `Process` | The control governs the target process. |

A consumer that does not recognize a relation `type` keeps it without giving it a meaning, exactly as with an unknown concept `type` (§11.2). A consumer that does not know `x-opmodal-relations` at all still sees the same relationships as plain links in the page bodies, so nothing is lost by ignoring the key.

**On the prefix.** The extension keys in this guide carry the `x-opmodal-` prefix that §4.1 recommends (`x-<producer>-<name>`). A producer that already emits such keys bare, as earlier OPmL vaults did for `code`, `owner`, and `department`, is still conformant: the prefix is a SHOULD, and consumers must accept either form. This guide uses the prefixed form throughout, and if a core `relations` key is agreed, `relations` is the natural migration target for the bare name. If the maintainers prefer a different naming, including stripping the `x-opmodal-` prefix or publishing the keys under a neutral prefix, we are glad to change them: the shape is the contribution, not the prefix.

**What is deliberately not extended.** No new required key (everything beyond `type` stays optional); no custom type registry (the eight type names are a convention in this guide, and consumers accept unknown types); no extension for provenance, trust, or freshness, because core already has them and the sample uses them unchanged.

## 6. Consuming it

**Every answer follows the same route.** Read the root `index.md` for the bundle's scope and `okf_version`. Pick the concepts by index entry or by scanning frontmatter, and open the page. Read the frontmatter first: `type`, `title`, `description`, `x-opmodal-owner`, `verified`, `status`, `stale_after`. Follow the links that bear on the question. Report each concept used with its trust tier, status, and freshness, as the `okf-consume` skill requires. No query language is involved: the graph is the Markdown links in the bodies plus the `x-opmodal-relations` entries in frontmatter.

### "Who owns Claims Settlement?"

1. The root `index.md` lists the processes. Open [`processes/claims-settlement.md`](sample-bundle/processes/claims-settlement.md).
2. `x-opmodal-owner` is `human:sarah-whitfield`. The `# Accountability` section links the [Claims Team Leader](sample-bundle/roles/claims-team-leader.md) role, whose page names Sarah Whitfield as the holder.
3. The trust check: `verified` carries a current `human:` event at 2026-11-12T14:35:00Z, after `generated.at` (2026-11-10T08:00:00Z), so the concept is human-reviewed. `stale_after` is 2027-11-30, so it is fresh. The earlier `process:claims-controls-check` event is also current; the most recent event is the human one.

The answer: Sarah Whitfield, the Claims Team Leader, is accountable for Claims Settlement. The record is human-reviewed (signed off 12 November 2026) and fresh until 30 November 2027.

### "What feeds Claims Settlement?"

1. The `# SIPOC` table on the Claims Settlement page names its inputs: the [Triage Decision](sample-bundle/outputs/triage-decision.md) and the [Repair Estimate](sample-bundle/inputs/repair-estimate.md); and its supplier: the [Motor Repair Network](sample-bundle/suppliers/motor-repair-network.md).
2. Follow the typed edges: [Claims Notification and Triage](sample-bundle/processes/claims-notification-and-triage.md) carries `{ type: feeds, target: /processes/claims-settlement.md }`, and the Motor Repair Network carries `{ type: supplies, target: /inputs/repair-estimate.md }`.
3. Each page says the rest: the Triage Decision is produced by triage, and the Repair Estimate comes from the network and is consumed by settlement.

The answer: two inputs feed Claims Settlement. The Triage Decision comes from Claims Notification and Triage, which in turn is notified by the Policyholder. The Repair Estimate comes from the Motor Repair Network, a supplier.

### "What breaks if the Claims Management System changes?"

1. The question is a reverse lookup: find every concept that links to [`systems/claims-management-system.md`](sample-bundle/systems/claims-management-system.md) or names it.
2. The referencing concepts are both live processes (its steps run in the system), the [Claim Notification](sample-bundle/inputs/claim-notification.md) (received in the system), the [Triage Decision](sample-bundle/outputs/triage-decision.md) (recorded in the system), and the [Four-Eyes Settlement Approval](sample-bundle/controls/four-eyes-settlement-approval.md) (proposals and approvals are recorded in the system).
3. Cross-check the control's `x-opmodal-relations`: it carries `{ type: controls, target: /processes/claims-settlement.md }`, so the control's blast radius includes the settlement process.

The answer: a change to the Claims Management System touches both live claims processes, their shared inputs and outputs, and the four-eyes control. The trust tier of each concept used is reported with the answer; a consumer can rank a human-reviewed concept above a machine-confirmed one.

**A connector does the same thing with three primitives**: parse frontmatter, build the link graph (standard Markdown links plus the `x-opmodal-relations` entries), and apply the §5.3/§5.5 trust and freshness rules. Nothing in this use case needs a bespoke server.

## 7. Open questions for maintainers

1. **Typed relations in core.** Issue #11 proposes an optional `relations` list of `{ type, target }`. Should that shape become a core key, and would operating-model relation names (`feeds`, `supplies`, `controls`) be welcome as conventional values in the same discussion? This guide uses the issue #11 shape under `x-opmodal-relations` and will migrate if a core form is agreed.
2. **An accountable owner in core.** Should OKF define a core or conventional field for the actor accountable for a concept (the §7 actor convention already gives the value type)? `verified` records who confirmed a concept; nothing records who answers for it. The need appears to be cross-domain: processes, tables, metrics, and policies all have owners.
3. **Version identity.** For a process revised over time, is "one concept at a stable path, with `generated.at` moved and re-verification after each change" the recommended pattern, or should a producer mint one concept per version and chain them with `superseded_by`? This guide takes the first path and reserves `superseded_by` for genuine replacements; guidance in the spec would settle it.
4. **`generated.at` for regenerated bundles.** A generator that re-exports the same record byte-identically should keep the existing `generated.at`, or every human verification would fall out of currency on each export (§5.3). Is that the intended reading of "a trivial edit does not change `generated.at`"?
5. **A source that is a governed record behind a login.** OPmL's source is a platform record, not a URL a consumer can fetch. §5.1 allows a `sources[].resource` to be a scope descriptor rather than a URL. Is a descriptor such as `opmodal record <id> in <company>` the recommended form for such sources, or is there a better convention for citing an internal system of record?

---

## Field summary

| Field | Type | Required in OKF | Used in the sample |
| :---- | :---- | :---- | :---- |
| `okf_version` | string | no (root `index.md`) | `"0.3"` |
| `type` | string | **yes** | `Process`, `Supplier`, `Input`, `Output`, `Customer`, `Role`, `System`, `Control` |
| `title` | string | no | every concept |
| `description` | string | no | every concept |
| `tags` | list of strings | no | every concept |
| `generated` | `{ by, at }` | no | every concept |
| `verified` | list of `{ by, at }` | no | every concept |
| `status` | `draft` \| `stable` \| `deprecated` | no | `deprecated` on the retired process |
| `superseded_by` | path | no | the retired process |
| `stale_after` | timestamp | no | both live processes, the control |
| `sources` | list of entries | no | processes, inputs, outputs, customer, supplier, control |
| `x-opmodal-code` | string | no (extension) | processes |
| `x-opmodal-owner` | actor | no (extension) | processes, control, systems |
| `x-opmodal-department` | string | no (extension) | processes |
| `x-opmodal-platform-status` | string | no (extension) | processes |
| `x-opmodal-relations` | list of `{ type, target }` | no (extension) | one process, the supplier, the control |

**On the required column.** OKF requires only `type`; every other row is optional and every field the sample leaves out of a concept stays valid. A bundle that ignores this guide is still a conformant OKF bundle.

## The sample bundle

[`sample-bundle/`](sample-bundle/) is a fictional general insurer, Tarnside Assurance, and 14 concepts: three processes (one retired), one supplier, two inputs, two outputs, one customer, two roles, two systems, and one control. No client names, no client data.

```
sample-bundle/
  index.md
  log.md
  processes/          index.md, claims-notification-and-triage.md,
                      claims-settlement.md, claims-settlement-manual.md
  suppliers/          index.md, motor-repair-network.md
  inputs/             index.md, claim-notification.md, repair-estimate.md
  outputs/            index.md, triage-decision.md, settlement-payment.md
  customers/          index.md, policyholder.md
  roles/              index.md, claims-team-leader.md, claims-handler.md
  systems/            index.md, claims-management-system.md,
                      policy-administration-system.md
  controls/           index.md, four-eyes-settlement-approval.md
```

Validated with the reference validator from `skills/okf-generate/scripts/validate.py`:

```bash
python3 skills/okf-generate/scripts/validate.py usecases/operating-model/sample-bundle --strict
# 24 files checked: 0 errors, 0 warnings, 0 info. The bundle is conformant.
```

The `okf-consume` scanner reports 14 concepts at `okf_version` 0.3: 13 human-reviewed, one machine-confirmed, one deprecated, none stale.
