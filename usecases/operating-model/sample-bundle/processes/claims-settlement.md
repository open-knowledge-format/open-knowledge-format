---
type: Process
title: Claims Settlement
description: Assess, reserve, approve, and pay a motor claim once triage has accepted it.
tags: [claims, motor, settlement]
x-opmodal-code: "P-02"
x-opmodal-owner: "human:sarah-whitfield"
x-opmodal-department: "Claims"
x-opmodal-platform-status: "Signed Off"
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "process:claims-controls-check", at: "2026-11-11T02:00:00Z" }
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:35:00Z" }
stale_after: "2027-11-30T00:00:00Z"
sources:
  - id: claims-handling-policy
    resource: https://wiki.tarnside.example/claims/handling-policy
    title: Claims Handling Policy
    author: "team:claims-operations"
    last_modified: "2026-10-01T00:00:00Z"
  - id: settlement-authority-matrix
    resource: https://wiki.tarnside.example/claims/settlement-authority
    title: Settlement Authority Matrix
    author: "team:claims-operations"
    last_modified: "2026-09-15T00:00:00Z"
---

# Overview

Claims Settlement takes the claim accepted by
[Claims Notification and Triage](claims-notification-and-triage.md), agrees the
amount, and pays it. Where repairs are needed it obtains a
[Repair Estimate](../inputs/repair-estimate.md) from the
[Motor Repair Network](../suppliers/motor-repair-network.md). It pays the
[Policyholder](../customers/policyholder.md) through the
[Claims Management System](../systems/claims-management-system.md).

Claim handling follows the Claims Handling Policy.[^claims-handling-policy]
Settlement authority is set by the Settlement Authority Matrix.[^settlement-authority-matrix]

# SIPOC

| Element | Concepts |
| :---- | :---- |
| Suppliers | [Motor Repair Network](../suppliers/motor-repair-network.md) |
| Inputs | [Triage Decision](../outputs/triage-decision.md), [Repair Estimate](../inputs/repair-estimate.md) |
| Outputs | [Settlement Payment](../outputs/settlement-payment.md) |
| Customers | [Policyholder](../customers/policyholder.md) |

# Steps

1. The [Claims Handler](../roles/claims-handler.md) reviews the
   [Triage Decision](../outputs/triage-decision.md).
2. Where repairs are needed, the handler requests a
   [Repair Estimate](../inputs/repair-estimate.md) from the
   [Motor Repair Network](../suppliers/motor-repair-network.md).
3. The handler sets the reserve in the
   [Claims Management System](../systems/claims-management-system.md) within
   the authority on the Settlement Authority Matrix.[^settlement-authority-matrix]
4. A settlement above the handler's authority needs the
   [Four-Eyes Settlement Approval](../controls/four-eyes-settlement-approval.md).
5. The handler releases the
   [Settlement Payment](../outputs/settlement-payment.md).

# Accountability

The process is owned by the
[Claims Team Leader](../roles/claims-team-leader.md), Sarah Whitfield.

[^claims-handling-policy]: Claims Handling Policy
[^settlement-authority-matrix]: Settlement Authority Matrix
