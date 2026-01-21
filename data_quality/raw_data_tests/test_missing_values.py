"""Missing value detection tests for raw data."""

import pytest
from sqlalchemy import text

from config.db_config import db_config


@pytest.mark.data_quality
class TestMissingValues:
    """Test for missing values in critical fields."""

    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()

    def test_no_missing_message_ids(self, db_session):
        """Ensure message_id has no missing values."""
        query = text("""
            SELECT COUNT(*) as missing_count
            FROM raw_messages
            WHERE message_id IS NULL OR message_id = ''
        """)
        result = db_session.execute(query).fetchone()
        assert result.missing_count == 0, "Found missing message_id values"

    def test_no_missing_channel_names(self, db_session):
        """Ensure channel_name has no missing values."""
        query = text("""
            SELECT COUNT(*) as missing_count
            FROM raw_messages
            WHERE channel_name IS NULL OR channel_name = ''
        """)
        result = db_session.execute(query).fetchone()
        assert result.missing_count == 0, "Found missing channel_name values"

    def test_no_missing_dates(self, db_session):
        """Ensure message_date has no missing values."""
        query = text("""
            SELECT COUNT(*) as missing_count
            FROM raw_messages
            WHERE message_date IS NULL
        """)
        result = db_session.execute(query).fetchone()
        assert result.missing_count == 0, "Found missing message_date values"

    def test_missing_value_percentage(self, db_session):
        """Check overall missing value percentage is acceptable."""
        query = text("""
            SELECT 
                COUNT(*) as total_rows,
                SUM(CASE WHEN message_id IS NULL THEN 1 ELSE 0 END) as missing_ids,
                SUM(CASE WHEN channel_name IS NULL THEN 1 ELSE 0 END) as missing_channels,
                SUM(CASE WHEN message_date IS NULL THEN 1 ELSE 0 END) as missing_dates
            FROM raw_messages
        """)
        result = db_session.execute(query).fetchone()

        total = result.total_rows
        if total > 0:
            missing_pct = (
                (result.missing_ids + result.missing_channels + result.missing_dates)
                / (total * 3)
                * 100
            )
            assert (
                missing_pct < 1.0
            ), f"Missing value percentage {missing_pct:.2f}% exceeds 1% threshold"
