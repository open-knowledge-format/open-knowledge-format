---
type: Output
title: Settlement Payment
description: Payment of the agreed settlement to the policyholder's nominated account.
tags: [claims, output, payment]
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:52:00Z" }
sources:
  - id: claims-handling-policy
    resource: https://wiki.tarnside.example/claims/handling-policy
    title: Claims Handling Policy
    author: "team:claims-operations"
    last_modified: "2026-10-01T00:00:00Z"
---

# Overview

A Settlement Payment is the output of
[Claims Settlement](../processes/claims-settlement.md): the agreed amount paid
to the [Policyholder](../customers/policyholder.md) or, for a repair, to the
repairer. A payment above the handler's authority needs the
[Four-Eyes Settlement Approval](../controls/four-eyes-settlement-approval.md).[^claims-handling-policy]

[^claims-handling-policy]: Claims Handling Policy
