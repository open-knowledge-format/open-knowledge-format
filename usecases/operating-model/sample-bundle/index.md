---
okf_version: "0.3"
title: Tarnside Assurance claims operating model
description: A fictional insurer's claims operating model. Two live processes with their SIPOC elements, roles, systems, and controls. Use it to answer ownership, dependency, and impact questions.
license: CC-BY-4.0
---

# Processes

* [Claims Notification and Triage](processes/claims-notification-and-triage.md) - Receive a first notification of loss, validate cover, and route the claim to the right handler.
* [Claims Settlement](processes/claims-settlement.md) - Assess, reserve, approve, and pay a motor claim.
* [Claims Settlement (Manual) (retired)](processes/claims-settlement-manual.md) - Retired manual claims settlement process, replaced by Claims Settlement.

# Suppliers

* [Motor Repair Network](suppliers/motor-repair-network.md) - Approved network of independent repairers that provides repair estimates and repair capacity.

# Inputs

* [Claim Notification](inputs/claim-notification.md) - A first notification of loss from a policyholder or broker.
* [Repair Estimate](inputs/repair-estimate.md) - A costed repair estimate for the damaged vehicle from an approved repairer.

# Outputs

* [Triage Decision](outputs/triage-decision.md) - The recorded decision that validates cover, assigns a handler, and routes the claim to settlement.
* [Settlement Payment](outputs/settlement-payment.md) - Payment of the agreed settlement to the policyholder's nominated account.

# Customers

* [Policyholder](customers/policyholder.md) - The insured customer who notifies a claim and receives the settlement.

# Roles

* [Claims Team Leader](roles/claims-team-leader.md) - The role accountable for the claims processes and their operating-model records.
* [Claims Handler](roles/claims-handler.md) - The role that validates cover, triages, and settles claims within its authority.

# Systems

* [Claims Management System](systems/claims-management-system.md) - The claims record of truth where notifications, decisions, reserves, and payments are recorded.
* [Policy Administration System](systems/policy-administration-system.md) - The policy record of truth for cover and policyholder details.

# Controls

* [Four-Eyes Settlement Approval](controls/four-eyes-settlement-approval.md) - A second-person approval required before a settlement above the handler's authority is paid.
