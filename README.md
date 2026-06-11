# data-pipeline

A hybrid Python + Go ETL pipeline that extracts records from operational databases,
transforms and validates them, and loads them into the analytics data warehouse.


## Architecture Diagram

![data-pipeline ETL architecture diagram](docs/architecture.png)

*ETL stages: Sources → Ingest → Transform → Load → Monitor, orchestrated by Airflow*

## Purpose

`data-pipeline` is the single canonical path for moving operational data to the
analytics warehouse. It runs on a nightly schedule and also supports ad-hoc
backfill runs. Python handles orchestration and transformations; Go handles
high-throughput data ingestion stages for performance-sensitive paths.

## Technology Stack

- **Python 3.12** — orchestration, transformation, schema validation
- **Go 1.22** — high-throughput ingestion workers
- **pandas** — DataFrame transformations
- **SQLAlchemy** — ORM and connection pooling
- **Pydantic v2** — schema validation of extracted records
- **httpx** — async HTTP calls to upstream APIs
- **structlog** — structured JSON log output
- **Apache Kafka** — source event stream
- **Apache Iceberg** — target table format in the warehouse

## Architecture

```mermaid
flowchart LR
    Kafka -->|consume events| go-ingester[Go Ingester]
    go-ingester -->|raw records| staging-db[(Staging DB)]
    staging-db -->|extract| py-transformer[Python Transformer]
    py-transformer -->|validate| SchemaValidator
    SchemaValidator -->|pass| warehouse[(Iceberg Warehouse)]
    SchemaValidator -->|fail| dlq[(Dead-Letter Queue)]
    py-transformer -->|emit metrics| prometheus[Prometheus]
```

## Pipeline Stages

| Stage | Language | Input | Output |
|-------|----------|-------|--------|
| Ingest | Go | Kafka topic | Staging table |
| Extract | Python | Staging table | pandas DataFrame |
| Transform | Python | DataFrame | Validated records |
| Load | Python | Validated records | Iceberg table |
| DLQ | Python | Failed records | Dead-letter table |

## Team

Team: data-platform | Languages: Python, Go | SLA: nightly by 06:00 UTC

## Running

```bash
# Python transformer
pip install -r requirements.txt
python -m pipeline.run --date today

# Go ingester
go run ./cmd/ingester
```

## Testing

```bash
pytest tests/ -v
go test ./...
```
