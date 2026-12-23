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
