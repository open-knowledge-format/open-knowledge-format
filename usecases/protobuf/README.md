# Pairing Protocol Buffers with OKF

> **Status:** Draft use case proposed for community discussion.

Protocol Buffers (`.proto` files and [Buf](https://buf.build) modules) define
wire-level service and message contracts, while [OKF](../../SPEC.md) captures
the domain context, operational invariants, policies, and trust history around
them. Pairing the two lets engineers and AI agents navigate an API's *meaning*
and *rules* without duplicating or drifting from its authoritative schema.

## Where the boundary sits

| Concern | Authoritative home | Rationale |
| --- | --- | --- |
| Package names, field numbers, wire types, `oneof`s, enum tags, compatibility rules | **`.proto` / Buf** | Enforced by `protoc` / `buf breaking` and code generation. OKF concepts should summarize fields for discovery, never act as the source of truth for wire numbers. |
| Why an RPC exists, business invariants, idempotency, SLOs, auth scopes, cross-domain policies | **OKF concepts** | Operational and domain rules cannot be expressed in Protobuf syntax and need human review (`verified`) and cross-links to policies, runbooks, and tables. |
| Deprecation migration guidance and replacement links | **Both** | `option deprecated = true` marks the wire deprecation in `.proto`; OKF adds `status: deprecated`, `superseded_by`, `stale_after`, and migration instructions. |
| Provenance, freshness, and review history | **OKF frontmatter (§5)** | Tracks which schema revision a concept came from (`sources`), what generated it (`generated`), and who reviewed the operational claims (`verified`). |

## How to link the two

1. **Logical identifier (`resource`):** Point each schema-backed concept at its
   fully qualified Protobuf symbol, e.g. `resource: proto://acme.orders.v1.OrderService`.
2. **Schema provenance (`sources` + footnote):** Cite the `.proto` file in
   `sources` and join claims to it with a footnote (`[^proto-schema]`):
   - **Bundled asset (self-contained):** Place the `.proto` file inside the
     bundle as a non-Markdown asset (§3.2), such as
     `schemas/acme/orders/v1/orders.proto`, and set
     `sources[].resource: /schemas/acme/orders/v1/orders.proto`. Offline agents
     can inspect both the OKF concept and the exact `.proto` file.
   - **External repository or registry:** Set `sources[].resource` to a pinned
     URL with a URI scheme (for example a commit-pinned Git URL or Buf Schema
     Registry URL) so consumers never treat a bare repo path as a broken
     bundle-relative link (§6.2).
3. **Type and lifecycle links (§6.1 / §6.4):** Link RPC requests, responses,
   and nested message/enum types with standard bundle-relative Markdown links
   (`[Order](/messages/acme/orders/v1/Order.md)`). Link deprecated symbols to
   their replacements with `superseded_by` (§5.4).
4. **Concept layout (suggested):** One concept per service, message, or enum
   (`services/<pkg>/<Service>.md`, `messages/<pkg>/<Message>.md`,
   `enums/<pkg>/<Enum>.md`) alongside human-authored domain concepts
   (`policies/`, `playbooks/`, `metrics/`).

## What an agent should do

When answering a question about an API, checking blast radius, or generating
client code:

1. **Orient in OKF first.** Read `index.md` for scope and `okf_version`, then
   open the target service or message concept and check its trust tier (§5.3),
   `status`, and `stale_after`.
2. **Follow operational links before acting.** Check linked policies, SLOs, and
   invariants, and follow `superseded_by` when a symbol is `deprecated`.
3. **Read the linked `.proto` for wire truth.** Whenever exact field numbers,
   wire types, package options, or codegen imports matter, read the `.proto`
   file referenced by `sources[].resource` rather than trusting a summary table.
4. **Never fabricate verification.** Automated schema-to-OKF generators should
   stamp `generated` and `sources` only; `verified` is added only after human
   or process review of the operational claims.

## Worked example

### Authoritative schema (`schemas/acme/orders/v1/orders.proto`)

```protobuf
syntax = "proto3";
package acme.orders.v1;

enum OrderStatus {
  ORDER_STATUS_UNSPECIFIED = 0;
  ORDER_STATUS_PENDING = 1;
  ORDER_STATUS_SHIPPED = 2;
  ORDER_STATUS_CANCELLED = 3;
}

message Order {
  string order_id = 1;
  OrderStatus status = 2;
}

message GetOrderRequest {
  string order_id = 1;
}

message LegacyOrderV0 {
  option deprecated = true;
  string legacy_id = 1;
}

service OrderService {
  rpc GetOrder(GetOrderRequest) returns (Order);
}
```

### Paired service concept (`services/acme/orders/v1/OrderService.md`)

```markdown
---
type: Protobuf Service
title: OrderService
description: Provides read access to customer orders.
resource: proto://acme.orders.v1.OrderService
status: stable
generated:
  at: "2026-10-31T00:00:00Z"
  by: schema-extractor/0.2.0
verified:
  - by: human:orders-api-lead
    at: "2026-11-01T00:00:00Z"
sources:
  - id: proto-schema
    resource: /schemas/acme/orders/v1/orders.proto
    title: acme/orders/v1/orders.proto
---

# OrderService

Provides read access to customer orders. [^proto-schema]

## Operational Contract

- **Idempotency:** `GetOrder` is read-only and safe to retry on `UNAVAILABLE`.
- **Authorization:** Requires OAuth scope `orders.read`; cross-tenant reads
  return `NOT_FOUND`.
- **Policy:** Status transitions are governed by the
  [Order Cancellation Policy](/policies/order-cancellation-policy.md).

## Methods

| Method | Request | Response |
| --- | --- | --- |
| `GetOrder` | [GetOrderRequest](/messages/acme/orders/v1/GetOrderRequest.md) | [Order](/messages/acme/orders/v1/Order.md) |

[^proto-schema]: Derived from `schemas/acme/orders/v1/orders.proto`.
```

### Deprecated message with replacement (`messages/acme/orders/v1/LegacyOrderV0.md`)

```markdown
---
type: Protobuf Message
title: LegacyOrderV0
description: Deprecated v0 order record retained for migration.
resource: proto://acme.orders.v1.LegacyOrderV0
status: deprecated
superseded_by: /messages/acme/orders/v1/Order.md
stale_after: "2027-01-01"
verified:
  - by: human:orders-api-lead
    at: "2026-11-01T00:00:00Z"
sources:
  - id: proto-schema
    resource: /schemas/acme/orders/v1/orders.proto
    title: acme/orders/v1/orders.proto
---

# LegacyOrderV0

Deprecated v0 order record retained for migration. [^proto-schema]

Do not build new integrations on `LegacyOrderV0`; migrate callers to
[Order](/messages/acme/orders/v1/Order.md) before `2027-01-01`.

[^proto-schema]: Derived from `schemas/acme/orders/v1/orders.proto`.
```

## Reference implementation

This pattern is tool-agnostic and can be authored by hand or generated from any
`protoc` / Buf pipeline. A full runnable worked bundle (validated with
`okf-generate`'s `validate.py --strict`), `buf.gen.yaml`, and optional Go
tooling (`protoc-gen-okf` and `okf-proto` for schema ingestion and lossless
`.binpb` / ProtoJSON bundle exchange) is available at
[`ghchinoy/okf-proto` → `usecases/protobuf/`](https://github.com/ghchinoy/okf-proto/tree/main/usecases/protobuf).
