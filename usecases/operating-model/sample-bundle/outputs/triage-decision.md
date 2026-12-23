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
