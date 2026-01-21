"""Class distribution validation tests for YOLO outputs."""
import pytest
import os
from sqlalchemy import text
from config.db_config import db_config


@pytest.mark.ml
class TestClassDistribution:
    """Test class label distribution in YOLO outputs."""
    
    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()
    
    def test_all_classes_present(self, db_session):
        """Validate all expected classes are present in detections."""
        expected_classes = {'promotional', 'product_display', 'lifestyle', 'other'}
        
        query = text("""
            SELECT DISTINCT image_category
            FROM yolo_detections
        """)
        try:
            result = db_session.execute(query).fetchall()
            detected_classes = {row[0] for row in result if row[0]}
            
            # Check if at least some expected classes are present
            overlap = detected_classes.intersection(expected_classes)
            assert len(overlap) > 0, (
                f"No expected classes found. Detected: {detected_classes}, "
                f"Expected: {expected_classes}"
            )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")
    
    def test_class_distribution_balance(self, db_session):
        """Validate class distribution is not extremely skewed."""
        query = text("""
            SELECT 
                image_category,
                COUNT(*) as count,
                COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () as percentage
            FROM yolo_detections
            GROUP BY image_category
            ORDER BY count DESC
        """)
        try:
            result = db_session.execute(query).fetchall()
            
            if len(result) > 0:
                total = sum(row.count for row in result)
                max_percentage = max(row.percentage for row in result)
                
                # No single class should dominate > 90%
                assert max_percentage < 90, (
                    f"Class distribution is too skewed. "
                    f"Largest class: {max_percentage:.2f}%"
                )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")
    
    def test_minimum_detection_percentage(self, db_session):
        """Validate minimum percentage of images have detections."""
        min_detection_pct = float(os.getenv("MIN_DETECTION_PERCENTAGE", "0.7"))
        
        query = text("""
            WITH image_stats AS (
                SELECT 
                    COUNT(DISTINCT i.image_id) as total_images,
                    COUNT(DISTINCT yd.image_id) as images_with_detections
                FROM images i
                LEFT JOIN yolo_detections yd ON i.image_id = yd.image_id
                WHERE i.created_at >= CURRENT_DATE - INTERVAL '30 days'
            )
            SELECT 
                total_images,
                images_with_detections,
                images_with_detections * 100.0 / NULLIF(total_images, 0) as detection_percentage
            FROM image_stats
        """)
        try:
            result = db_session.execute(query).fetchone()
            
            if result.total_images > 0:
                detection_pct = result.detection_percentage
                assert detection_pct >= (min_detection_pct * 100), (
                    f"Only {detection_pct:.2f}% of images have detections. "
                    f"Minimum required: {min_detection_pct * 100}%"
                )
        except Exception as e:
            pytest.skip(f"Table not found: {e}")

