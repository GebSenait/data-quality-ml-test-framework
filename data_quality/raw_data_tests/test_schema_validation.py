"""Schema validation tests for raw Telegram data."""

import pytest
from sqlalchemy import text

from config.db_config import db_config


@pytest.mark.data_quality
class TestSchemaValidation:
    """Test raw data schema integrity."""

    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()

    def test_message_id_not_null(self, db_session):
        """Validate message_id is never null."""
        query = text("""
            SELECT COUNT(*) as null_count
            FROM raw_messages
            WHERE message_id IS NULL
        """)
        result = db_session.execute(query).fetchone()
        assert result.null_count == 0, "Found null message_id values"

    def test_channel_name_not_null(self, db_session):
        """Validate channel_name is never null."""
        query = text("""
            SELECT COUNT(*) as null_count
            FROM raw_messages
            WHERE channel_name IS NULL
        """)
        result = db_session.execute(query).fetchone()
        assert result.null_count == 0, "Found null channel_name values"

    def test_message_date_not_null(self, db_session):
        """Validate message_date is never null."""
        query = text("""
            SELECT COUNT(*) as null_count
            FROM raw_messages
            WHERE message_date IS NULL
        """)
        result = db_session.execute(query).fetchone()
        assert result.null_count == 0, "Found null message_date values"

    def test_required_columns_exist(self, db_session):
        """Validate all required columns exist in raw_messages table."""
        query = text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'raw_messages'
            AND column_name IN ('message_id', 'channel_name', 'message_date', 'message_text')
        """)
        result = db_session.execute(query).fetchall()
        columns = [row[0] for row in result]

        required_columns = [
            "message_id",
            "channel_name",
            "message_date",
            "message_text",
        ]
        for col in required_columns:
            assert col in columns, f"Required column {col} not found"

    def test_message_id_is_unique(self, db_session):
        """Validate message_id uniqueness."""
        query = text("""
            SELECT message_id, COUNT(*) as count
            FROM raw_messages
            GROUP BY message_id
            HAVING COUNT(*) > 1
        """)
        result = db_session.execute(query).fetchall()
        assert len(result) == 0, f"Found {len(result)} duplicate message_id values"
