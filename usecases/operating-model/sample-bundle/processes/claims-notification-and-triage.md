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
