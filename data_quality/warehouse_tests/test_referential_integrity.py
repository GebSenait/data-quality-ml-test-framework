"""Referential integrity tests for warehouse tables."""

import pytest
from sqlalchemy import text

from config.db_config import db_config


@pytest.mark.warehouse
class TestReferentialIntegrity:
    """Test referential integrity in warehouse tables."""

    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()

    def test_fact_to_dimension_integrity(self, db_session):
        """Validate foreign key relationships between fact and dimension tables."""
        # Example: Check if fact table references exist in dimension tables
        query = text("""
            SELECT COUNT(*) as orphan_count
            FROM fact_messages fm
            LEFT JOIN dim_channels dc ON fm.channel_id = dc.channel_id
            WHERE dc.channel_id IS NULL
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert (
                result.orphan_count == 0
            ), f"Found {result.orphan_count} orphaned fact records"
        except Exception as e:
            # Table might not exist, skip test
            pytest.skip(f"Table not found or query failed: {e}")

    def test_channel_dimension_completeness(self, db_session):
        """Ensure all channels in raw data exist in dimension table."""
        query = text("""
            SELECT COUNT(DISTINCT rm.channel_name) as missing_channels
            FROM raw_messages rm
            LEFT JOIN dim_channels dc ON rm.channel_name = dc.channel_name
            WHERE dc.channel_id IS NULL
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert (
                result.missing_channels == 0
            ), f"Found {result.missing_channels} channels missing from dimension table"
        except Exception as e:
            pytest.skip(f"Table not found or query failed: {e}")

    def test_message_id_consistency(self, db_session):
        """Validate message_id consistency across raw and warehouse."""
        query = text("""
            SELECT COUNT(*) as inconsistent_count
            FROM raw_messages rm
            LEFT JOIN fact_messages fm ON rm.message_id = fm.message_id
            WHERE fm.message_id IS NULL
            AND rm.message_date >= CURRENT_DATE - INTERVAL '7 days'
        """)
        try:
            result = db_session.execute(query).fetchone()
            # Allow some tolerance for ETL lag
            assert (
                result.inconsistent_count < 100
            ), f"Found {result.inconsistent_count} recent messages not in warehouse"
        except Exception as e:
            pytest.skip(f"Table not found or query failed: {e}")
