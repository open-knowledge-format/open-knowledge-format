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
