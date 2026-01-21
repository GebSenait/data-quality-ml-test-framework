"""Volume anomaly detection tests for daily message counts."""
import pytest
import os
from sqlalchemy import text
from datetime import datetime, timedelta
from config.db_config import db_config


@pytest.mark.data_quality
class TestVolumeAnomalies:
    """Test for volume anomalies in daily message counts."""
    
    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()
    
    @pytest.fixture(scope="class")
    def anomaly_threshold(self):
        """Get volume anomaly threshold from config."""
        return float(os.getenv("VOLUME_ANOMALY_THRESHOLD", "0.5"))
    
    def test_daily_volume_consistency(self, db_session, anomaly_threshold):
        """Detect daily volume spikes/drops exceeding threshold."""
        query = text("""
            WITH daily_counts AS (
                SELECT 
                    DATE(message_date) as message_day,
                    COUNT(*) as message_count
                FROM raw_messages
                WHERE message_date >= CURRENT_DATE - INTERVAL '30 days'
                GROUP BY DATE(message_date)
            ),
            stats AS (
                SELECT 
                    AVG(message_count) as avg_count,
                    STDDEV(message_count) as stddev_count
                FROM daily_counts
            )
            SELECT 
                dc.message_day,
                dc.message_count,
                s.avg_count,
                s.stddev_count,
                ABS(dc.message_count - s.avg_count) / NULLIF(s.avg_count, 0) as change_ratio
            FROM daily_counts dc
            CROSS JOIN stats s
            WHERE ABS(dc.message_count - s.avg_count) / NULLIF(s.avg_count, 0) > :threshold
            ORDER BY change_ratio DESC
        """)
        
        result = db_session.execute(
            query, 
            {"threshold": anomaly_threshold}
        ).fetchall()
        
        if result:
            anomalies = [
                {
                    "date": str(row.message_day),
                    "count": row.message_count,
                    "avg": row.avg_count,
                    "change_ratio": row.change_ratio
                }
                for row in result
            ]
            pytest.fail(
                f"Found {len(anomalies)} volume anomalies exceeding {anomaly_threshold*100}% threshold: "
                f"{anomalies[:5]}"  # Show first 5
            )
    
    def test_no_future_dated_messages(self, db_session):
        """Ensure no messages are dated in the future."""
        query = text("""
            SELECT COUNT(*) as future_count
            FROM raw_messages
            WHERE message_date > CURRENT_TIMESTAMP
        """)
        result = db_session.execute(query).fetchone()
        assert result.future_count == 0, f"Found {result.future_count} future-dated messages"
    
    def test_reasonable_date_range(self, db_session):
        """Validate message dates are within reasonable historical range."""
        query = text("""
            SELECT 
                MIN(message_date) as min_date,
                MAX(message_date) as max_date
            FROM raw_messages
        """)
        result = db_session.execute(query).fetchone()
        
        # Check minimum date is not too old (e.g., before 2020)
        min_date = result.min_date
        assert min_date >= datetime(2020, 1, 1), f"Found messages dated before 2020: {min_date}"
        
        # Check maximum date is not in the future
        max_date = result.max_date
        assert max_date <= datetime.now(), f"Found messages dated in the future: {max_date}"

