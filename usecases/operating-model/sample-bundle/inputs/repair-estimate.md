---
type: Input
title: Repair Estimate
description: A costed repair estimate for the damaged vehicle from an approved repairer.
tags: [claims, input, motor]
generated: { by: "opmodal-export/1.12", at: "2026-11-10T08:00:00Z" }
verified:
  - { by: "human:sarah-whitfield", at: "2026-11-12T14:47:00Z" }
sources:
  - id: supplier-register
    resource: https://wiki.tarnside.example/claims/repair-network
    title: Approved repair network register
    author: "team:claims-operations"
    last_modified: "2026-10-20T00:00:00Z"
---

# Overview

A Repair Estimate states the labour, parts, and paint cost to repair the
insured vehicle. It is provided by the
[Motor Repair Network](../suppliers/motor-repair-network.md) and consumed by
[Claims Settlement](../processes/claims-settlement.md) when the claim is to be
settled by repair.[^supplier-register]

# Contents

| Field | Description |
| :---- | :---- |
| Repairer | The approved repairer issuing the estimate |
| Labour | Hours and rate |
| Parts | Parts required and cost |
| Paint and materials | Paint and materials cost |
| Total | The estimated repair cost |

[^supplier-register]: Approved repair network register
