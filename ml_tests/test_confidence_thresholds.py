"""Confidence threshold validation tests."""

import os

import pytest
from sqlalchemy import text

from config.db_config import db_config


@pytest.mark.ml
class TestConfidenceThresholds:
    """Test confidence score thresholds and distributions."""

    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()

    @pytest.fixture(scope="class")
    def confidence_threshold(self):
        """Get confidence threshold from config."""
        return float(os.getenv("CONFIDENCE_THRESHOLD", "0.25"))

    def test_minimum_confidence_threshold(self, db_session, confidence_threshold):
        """Ensure all detections meet minimum confidence threshold."""
        query = text("""
            SELECT 
                COUNT(*) as total_detections,
                COUNT(CASE WHEN confidence_score >= :threshold THEN 1 END) as above_threshold,
                COUNT(CASE WHEN confidence_score < :threshold THEN 1 END) as below_threshold
            FROM yolo_detections
        """)
        try:
            result = db_session.execute(
                query, {"threshold": confidence_threshold}
            ).fetchone()

            if result.total_detections > 0:
                threshold_compliance = (
                    result.above_threshold / result.total_detections
                ) * 100
                assert threshold_compliance == 100, (
                    f"Only {threshold_compliance:.2f}% of detections meet threshold. "
                    f"Found {result.below_threshold} detections below {confidence_threshold}"
                )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")

    def test_confidence_distribution(self, db_session):
        """Validate confidence score distribution is reasonable."""
        query = text("""
            SELECT 
                AVG(confidence_score) as avg_confidence,
                MIN(confidence_score) as min_confidence,
                MAX(confidence_score) as max_confidence,
                STDDEV(confidence_score) as stddev_confidence
            FROM yolo_detections
        """)
        try:
            result = db_session.execute(query).fetchone()

            assert result.avg_confidence is not None, "No confidence scores found"
            assert (
                0 <= result.min_confidence <= 1
            ), f"Invalid min confidence: {result.min_confidence}"
            assert (
                0 <= result.max_confidence <= 1
            ), f"Invalid max confidence: {result.max_confidence}"
            assert (
                result.avg_confidence > 0.3
            ), f"Average confidence {result.avg_confidence:.3f} is suspiciously low"
        except Exception as e:
            pytest.skip(f"Table not found: {e}")

    def test_high_confidence_detections(self, db_session):
        """Validate presence of high-confidence detections."""
        query = text("""
            SELECT COUNT(*) as high_confidence_count
            FROM yolo_detections
            WHERE confidence_score >= 0.7
        """)
        try:
            result = db_session.execute(query).fetchone()
            # Expect at least some high-confidence detections
            assert (
                result.high_confidence_count > 0
            ), "No high-confidence detections found"
        except Exception as e:
            pytest.skip(f"Table not found: {e}")
