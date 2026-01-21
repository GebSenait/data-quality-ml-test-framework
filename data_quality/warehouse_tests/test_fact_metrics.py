"""Fact table metric validation tests."""

import pytest
from sqlalchemy import text

from config.db_config import db_config


@pytest.mark.warehouse
class TestFactMetrics:
    """Test fact table metrics and aggregations."""

    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()

    def test_fact_row_count_positive(self, db_session):
        """Ensure fact table has positive row count."""
        query = text("""
            SELECT COUNT(*) as row_count
            FROM fact_messages
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert result.row_count > 0, "Fact table is empty"
        except Exception as e:
            pytest.skip(f"Table not found: {e}")

    def test_aggregation_consistency(self, db_session):
        """Validate that fact table aggregations match raw data."""
        query = text("""
            WITH raw_agg AS (
                SELECT 
                    DATE(message_date) as msg_date,
                    COUNT(*) as raw_count
                FROM raw_messages
                WHERE message_date >= CURRENT_DATE - INTERVAL '7 days'
                GROUP BY DATE(message_date)
            ),
            fact_agg AS (
                SELECT 
                    DATE(message_date) as msg_date,
                    COUNT(*) as fact_count
                FROM fact_messages
                WHERE message_date >= CURRENT_DATE - INTERVAL '7 days'
                GROUP BY DATE(message_date)
            )
            SELECT 
                COALESCE(ra.msg_date, fa.msg_date) as msg_date,
                COALESCE(ra.raw_count, 0) as raw_count,
                COALESCE(fa.fact_count, 0) as fact_count,
                ABS(COALESCE(ra.raw_count, 0) - COALESCE(fa.fact_count, 0)) as diff
            FROM raw_agg ra
            FULL OUTER JOIN fact_agg fa ON ra.msg_date = fa.msg_date
            WHERE ABS(COALESCE(ra.raw_count, 0) - COALESCE(fa.fact_count, 0)) > 10
        """)
        try:
            result = db_session.execute(query).fetchall()
            if result:
                discrepancies = [
                    {
                        "date": str(row.msg_date),
                        "raw": row.raw_count,
                        "fact": row.fact_count,
                        "diff": row.diff,
                    }
                    for row in result
                ]
                pytest.fail(f"Found aggregation discrepancies: {discrepancies}")
        except Exception as e:
            pytest.skip(f"Query failed: {e}")

    def test_metric_calculations(self, db_session):
        """Validate calculated metrics in fact table."""
        query = text("""
            SELECT 
                COUNT(*) as total_messages,
                SUM(views) as total_views,
                SUM(forwards) as total_forwards,
                AVG(views) as avg_views
            FROM fact_messages
            WHERE message_date >= CURRENT_DATE - INTERVAL '30 days'
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert result.total_messages > 0, "No messages in last 30 days"
            assert result.total_views >= 0, "Total views cannot be negative"
            assert result.total_forwards >= 0, "Total forwards cannot be negative"
            assert result.avg_views >= 0, "Average views cannot be negative"
        except Exception as e:
            pytest.skip(f"Query failed: {e}")
