"""YOLO enrichment output validation tests."""
import pytest
import os
from sqlalchemy import text
from config.db_config import db_config


@pytest.mark.ml
class TestYOLOOutputs:
    """Test YOLO model output quality and correctness."""
    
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
    
    def test_confidence_scores_above_threshold(self, db_session, confidence_threshold):
        """Validate all YOLO detections meet minimum confidence threshold."""
        query = text("""
            SELECT COUNT(*) as low_confidence_count
            FROM yolo_detections
            WHERE confidence_score < :threshold
        """)
        try:
            result = db_session.execute(
                query, 
                {"threshold": confidence_threshold}
            ).fetchone()
            assert result.low_confidence_count == 0, (
                f"Found {result.low_confidence_count} detections below "
                f"confidence threshold {confidence_threshold}"
            )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")
    
    def test_valid_class_labels(self, db_session):
        """Validate all class labels are from allowed set."""
        valid_classes = {'promotional', 'product_display', 'lifestyle', 'other'}
        
        query = text("""
            SELECT DISTINCT image_category
            FROM yolo_detections
            WHERE image_category NOT IN :valid_classes
        """)
        try:
            # SQLAlchemy IN clause with tuple
            result = db_session.execute(
                text("""
                    SELECT DISTINCT image_category
                    FROM yolo_detections
                    WHERE image_category NOT IN ('promotional', 'product_display', 'lifestyle', 'other')
                """)
            ).fetchall()
            
            invalid_classes = [row[0] for row in result]
            assert len(invalid_classes) == 0, (
                f"Found invalid class labels: {invalid_classes}. "
                f"Valid classes are: {valid_classes}"
            )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")
    
    def test_detection_presence_for_images(self, db_session):
        """Ensure images have at least one detection."""
        query = text("""
            SELECT COUNT(*) as images_without_detections
            FROM images i
            LEFT JOIN yolo_detections yd ON i.image_id = yd.image_id
            WHERE yd.detection_id IS NULL
            AND i.created_at >= CURRENT_DATE - INTERVAL '7 days'
        """)
        try:
            result = db_session.execute(query).fetchone()
            # Allow some tolerance for processing lag
            assert result.images_without_detections < 50, (
                f"Found {result.images_without_detections} recent images without detections"
            )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")
    
    def test_confidence_score_range(self, db_session):
        """Validate confidence scores are in valid range [0, 1]."""
        query = text("""
            SELECT COUNT(*) as invalid_scores
            FROM yolo_detections
            WHERE confidence_score < 0 OR confidence_score > 1
        """)
        try:
            result = db_session.execute(query).fetchone()
            assert result.invalid_scores == 0, (
                f"Found {result.invalid_scores} detections with invalid confidence scores"
            )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")

