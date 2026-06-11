# Changelog — data-pipeline

## [1.4.0] - 2026-03-15
### Added
- Go ingester component replaces Python Kafka consumer for 4× throughput improvement.
- Dead-letter queue table and routing for invalid records.

### Changed
- Iceberg writer upgraded to PyArrow 16 for vectorised column writes.

## [1.3.0] - 2026-01-08
### Added
- PII pseudonymisation (SHA-256) on email fields before warehouse load.
- Prometheus metrics endpoint for ingest lag, transform error rate, and load throughput.

### Fixed
- Duplicate records could appear in Iceberg table when pipeline retried after partial failure.

## [1.2.0] - 2025-10-20
### Added
- `--backfill` CLI flag to replay events from a specific date range.
- Structured JSON logging via structlog.

## [1.0.0] - 2025-07-01
### Added
- Initial release: Python-only pipeline consuming orders.created and payments.completed.
