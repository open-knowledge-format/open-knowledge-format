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
