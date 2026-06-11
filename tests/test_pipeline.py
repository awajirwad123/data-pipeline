"""
Pytest tests for the data-pipeline transform and load stages.
"""
import pytest
from decimal import Decimal
from datetime import datetime, timezone


class TestTransform:
    def test_timestamp_converted_from_epoch_ms_to_iso(self, transformer):
        record = {"event_time_ms": 1_700_000_000_000, "amount_cents": 999}
        result = transformer.transform(record)
        assert result["event_time"].endswith("Z") or "+" in result["event_time"]

    def test_amount_cents_converted_to_usd(self, transformer):
        record = {"event_time_ms": 1_700_000_000_000, "amount_cents": 4999}
        result = transformer.transform(record)
        assert result["amount_usd"] == Decimal("49.99")

    def test_email_pii_is_pseudonymised(self, transformer):
        record = {"email": "alice@example.com", "event_time_ms": 1_700_000_000_000}
        result = transformer.transform(record)
        assert result.get("email") is None
        assert len(result.get("email_hash", "")) == 64  # SHA-256 hex

    def test_record_older_than_90_days_is_dropped(self, transformer):
        old_ts_ms = int(datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
        record = {"event_time_ms": old_ts_ms, "amount_cents": 100}
        assert transformer.transform(record) is None


class TestValidation:
    def test_valid_payment_record_passes_schema(self, validator):
        record = {
            "payment_id": "550e8400-e29b-41d4-a716-446655440000",
            "order_id": "660e8400-e29b-41d4-a716-446655440000",
            "amount_usd": "49.99",
            "currency": "USD",
            "status": "succeeded",
        }
        validated = validator.validate(record)
        assert validated is not None

    def test_missing_required_field_routes_to_dlq(self, validator):
        record = {"payment_id": "abc", "amount_usd": "10.00"}
        result = validator.validate(record)
        assert result is None
        assert validator.last_error is not None
        assert "_dlq_reason" in validator.last_error


class TestLoad:
    def test_valid_records_are_written_to_warehouse(self, loader, sample_records):
        rows_written = loader.load(sample_records)
        assert rows_written == len(sample_records)

    def test_empty_batch_writes_zero_rows(self, loader):
        assert loader.load([]) == 0
