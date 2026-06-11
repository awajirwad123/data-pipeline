# Data Flow — data-pipeline

## Overview

The pipeline runs in five sequential stages. Each stage emits structured logs
and Prometheus metrics. Failures in the Transform stage are routed to a dead-letter
queue (DLQ) rather than failing the entire run.

## Stage Diagram

```mermaid
flowchart TD
    A[Kafka Topics\norders / payments / users] -->|consume| B[Go Ingester]
    B -->|write raw JSON| C[(Staging DB\nPostgres)]
    C -->|SQLAlchemy extract| D[Python Extract]
    D -->|pandas DataFrame| E[Python Transform]
    E -->|Pydantic validate| F{Valid?}
    F -- Yes --> G[Python Load\nIceberg Writer]
    F -- No --> H[(Dead-Letter Table)]
    G --> I[(Iceberg Warehouse\nS3 / GCS)]
    E -->|metrics| J[Prometheus]
    G -->|metrics| J
```

## Kafka Topics Consumed

| Topic | Source Service | Key Format |
|-------|---------------|------------|
| orders.created | order-api | order_id (UUID) |
| payments.completed | payment-service | payment_id (UUID) |
| users.updated | auth-api | user_id (UUID) |

## Transform Rules

1. Timestamps must be converted from Unix epoch milliseconds to ISO 8601.
2. `amount_cents` is divided by 100 to produce `amount_usd` (decimal).
3. PII fields (`email`) are pseudonymised with SHA-256 before load.
4. Records older than 90 days are dropped at the Extract stage.
5. Any record failing Pydantic validation is written to the DLQ with the full
   validation error attached as `_dlq_reason`.

## Warehouse Table Layout

```mermaid
erDiagram
    fact_payments {
        UUID payment_id PK
        UUID order_id
        UUID user_id_hash
        DECIMAL amount_usd
        STRING currency
        STRING status
        DATE partition_date
    }
    dim_users {
        UUID user_id_hash PK
        STRING roles
        DATE created_date
    }
    fact_payments }|--|| dim_users : "user_id_hash"
```
