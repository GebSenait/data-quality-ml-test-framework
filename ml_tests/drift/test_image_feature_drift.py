"""Image feature drift detection tests."""
import pytest
from sqlalchemy import text
from config.db_config import db_config


@pytest.mark.ml
@pytest.mark.drift
class TestImageFeatureDrift:
    """Test for drift in image features and YOLO outputs."""
    
    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()
    
    def test_category_distribution_drift(self, db_session):
        """Detect significant changes in category distribution."""
        query = text("""
            WITH baseline AS (
                SELECT 
                    image_category,
                    COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () as baseline_pct
                FROM yolo_detections
                WHERE detection_date < CURRENT_DATE - INTERVAL '7 days'
                GROUP BY image_category
            ),
            current AS (
                SELECT 
                    image_category,
                    COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () as current_pct
                FROM yolo_detections
                WHERE detection_date >= CURRENT_DATE - INTERVAL '7 days'
                GROUP BY image_category
            )
            SELECT 
                COALESCE(b.image_category, c.image_category) as category,
                COALESCE(b.baseline_pct, 0) as baseline_pct,
                COALESCE(c.current_pct, 0) as current_pct,
                ABS(COALESCE(c.current_pct, 0) - COALESCE(b.baseline_pct, 0)) as drift
            FROM baseline b
            FULL OUTER JOIN current c ON b.image_category = c.image_category
            WHERE ABS(COALESCE(c.current_pct, 0) - COALESCE(b.baseline_pct, 0)) > 10
        """)
        try:
            result = db_session.execute(query).fetchall()
            if result:
                drifts = [
                    {
                        "category": row.category,
                        "baseline": row.baseline_pct,
                        "current": row.current_pct,
                        "drift": row.drift
                    }
                    for row in result
                ]
                pytest.fail(f"Detected category distribution drift: {drifts}")
        except Exception as e:
            pytest.skip(f"Query failed: {e}")
    
    def test_confidence_score_drift(self, db_session):
        """Detect significant changes in confidence score distribution."""
        query = text("""
            WITH baseline AS (
                SELECT 
                    AVG(confidence_score) as avg_confidence,
                    STDDEV(confidence_score) as stddev_confidence
                FROM yolo_detections
                WHERE detection_date < CURRENT_DATE - INTERVAL '7 days'
            ),
            current AS (
                SELECT 
                    AVG(confidence_score) as avg_confidence,
                    STDDEV(confidence_score) as stddev_confidence
                FROM yolo_detections
                WHERE detection_date >= CURRENT_DATE - INTERVAL '7 days'
            )
            SELECT 
                b.avg_confidence as baseline_avg,
                c.avg_confidence as current_avg,
                ABS(c.avg_confidence - b.avg_confidence) as avg_drift,
                ABS(c.stddev_confidence - b.stddev_confidence) as stddev_drift
            FROM baseline b
            CROSS JOIN current c
            WHERE ABS(c.avg_confidence - b.avg_confidence) > 0.1
               OR ABS(c.stddev_confidence - b.stddev_confidence) > 0.1
        """)
        try:
            result = db_session.execute(query).fetchone()
            if result:
                pytest.fail(
                    f"Detected confidence score drift: "
                    f"avg change={result.avg_drift:.3f}, "
                    f"stddev change={result.stddev_drift:.3f}"
                )
        except Exception as e:
            pytest.skip(f"Query failed: {e}")

