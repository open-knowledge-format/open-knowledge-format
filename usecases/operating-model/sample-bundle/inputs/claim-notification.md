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
