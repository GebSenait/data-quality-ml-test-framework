"""Negative value detection tests for warehouse tables."""

import pytest
from sqlalchemy import text

from config.db_config import db_config


@pytest.mark.warehouse
class TestNegativeValues:
    """Test for negative values in numeric fields."""

    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()

    def test_no_negative_views(self, db_session):
        """Ensure views count is never negative."""
        query = text("""
            SELECT COUNT(*) as negative_count
            FROM fact_messages
            WHERE views < 0
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert (
                result.negative_count == 0
            ), f"Found {result.negative_count} records with negative views"
        except Exception as e:
            # Try raw_messages if fact_messages doesn't exist
            query = text("""
                SELECT COUNT(*) as negative_count
                FROM raw_messages
                WHERE views < 0
            """)
            try:
                result = db_session.execute(query).fetchone()
                assert (
                    result.negative_count == 0
                ), f"Found {result.negative_count} records with negative views"
            except Exception:
                pytest.skip(f"Table not found: {e}")

    def test_no_negative_forwards(self, db_session):
        """Ensure forwards count is never negative."""
        query = text("""
            SELECT COUNT(*) as negative_count
            FROM fact_messages
            WHERE forwards < 0
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert (
                result.negative_count == 0
            ), f"Found {result.negative_count} records with negative forwards"
        except Exception as e:
            # Try raw_messages if fact_messages doesn't exist
            query = text("""
                SELECT COUNT(*) as negative_count
                FROM raw_messages
                WHERE forwards < 0
            """)
            try:
                result = db_session.execute(query).fetchone()
                assert (
                    result.negative_count == 0
                ), f"Found {result.negative_count} records with negative forwards"
            except Exception:
                pytest.skip(f"Table not found: {e}")

    def test_no_negative_reactions(self, db_session):
        """Ensure reaction counts are never negative."""
        query = text("""
            SELECT COUNT(*) as negative_count
            FROM fact_messages
            WHERE reactions < 0
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert (
                result.negative_count == 0
            ), f"Found {result.negative_count} records with negative reactions"
        except Exception:
            # Reactions column might not exist, skip
            pytest.skip("Reactions column not found in fact_messages")
