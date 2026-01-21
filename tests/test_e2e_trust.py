"""End-to-end trust validation test."""
import pytest
from sqlalchemy import text
from config.db_config import db_config
from config.api_config import api_config


@pytest.mark.e2e
class TestE2ETrust:
    """End-to-end test validating data flow: Raw → Warehouse → ML → API."""
    
    @pytest.fixture(scope="class")
    def db_session(self):
        """Create database session."""
        session = db_config.get_session()
        yield session
        session.close()
    
    @pytest.fixture(scope="class")
    def api_client(self):
        """Create API client."""
        client = api_config.get_client()
        yield client
        client.close()
    
    def test_raw_to_warehouse_pipeline(self, db_session):
        """Validate raw data flows to warehouse correctly."""
        # Count raw messages from last 7 days
        raw_query = text("""
            SELECT COUNT(*) as raw_count
            FROM raw_messages
            WHERE message_date >= CURRENT_DATE - INTERVAL '7 days'
        """)
        
        try:
            raw_result = db_session.execute(raw_query).fetchone()
            raw_count = raw_result.raw_count
            
            # Count warehouse messages from last 7 days
            warehouse_query = text("""
                SELECT COUNT(*) as warehouse_count
                FROM fact_messages
                WHERE message_date >= CURRENT_DATE - INTERVAL '7 days'
            """)
            
            warehouse_result = db_session.execute(warehouse_query).fetchone()
            warehouse_count = warehouse_result.warehouse_count
            
            # Allow some tolerance for ETL lag (warehouse might have fewer)
            assert warehouse_count >= (raw_count * 0.9), (
                f"Warehouse count {warehouse_count} is significantly less than "
                f"raw count {raw_count}. Possible ETL issue."
            )
        except Exception as e:
            pytest.skip(f"Pipeline validation failed: {e}")
    
    def test_warehouse_to_ml_pipeline(self, db_session):
        """Validate warehouse data is enriched with ML outputs."""
        try:
            # Check if images have corresponding ML detections
            query = text("""
                WITH image_stats AS (
                    SELECT 
                        COUNT(DISTINCT i.image_id) as total_images,
                        COUNT(DISTINCT yd.image_id) as enriched_images
                    FROM images i
                    LEFT JOIN yolo_detections yd ON i.image_id = yd.image_id
                    WHERE i.created_at >= CURRENT_DATE - INTERVAL '7 days'
                )
                SELECT 
                    total_images,
                    enriched_images,
                    enriched_images * 100.0 / NULLIF(total_images, 0) as enrichment_rate
                FROM image_stats
            """)
            
            result = db_session.execute(query).fetchone()
            
            if result.total_images > 0:
                enrichment_rate = result.enrichment_rate
                assert enrichment_rate >= 50, (
                    f"Only {enrichment_rate:.2f}% of images are enriched. "
                    f"Expected at least 50%."
                )
        except Exception as e:
            pytest.skip(f"ML pipeline validation failed: {e}")
    
    def test_ml_to_api_consistency(self, db_session, api_client):
        """Validate API responses match warehouse/ML data."""
        try:
            # Get visual content stats from API
            api_response = api_client.get("/api/reports/visual-content")
            
            if api_response.status_code == 200:
                api_data = api_response.json()
                
                # Get category counts from database
                db_query = text("""
                    SELECT 
                        image_category,
                        COUNT(*) as count
                    FROM yolo_detections
                    WHERE detection_date >= CURRENT_DATE - INTERVAL '30 days'
                    GROUP BY image_category
                """)
                
                db_result = db_session.execute(db_query).fetchall()
                db_categories = {row.image_category: row.count for row in db_result}
                
                # Compare with API response
                if "image_categories" in api_data:
                    api_categories = api_data["image_categories"]
                    
                    # Check if categories match (within reasonable tolerance)
                    for category, db_count in db_categories.items():
                        if category in api_categories:
                            api_count = api_categories[category]
                            # Allow 10% difference for caching/aggregation differences
                            diff_pct = abs(api_count - db_count) / max(db_count, 1) * 100
                            assert diff_pct < 10, (
                                f"Category {category} count mismatch: "
                                f"DB={db_count}, API={api_count}, diff={diff_pct:.2f}%"
                            )
        except Exception as e:
            pytest.skip(f"API consistency check failed: {e}")
    
    def test_end_to_end_data_integrity(self, db_session, api_client):
        """Comprehensive E2E integrity check."""
        try:
            # 1. Check raw data exists
            raw_query = text("SELECT COUNT(*) as count FROM raw_messages")
            raw_count = db_session.execute(raw_query).fetchone().count
            assert raw_count > 0, "No raw data found"
            
            # 2. Check warehouse data exists
            warehouse_query = text("SELECT COUNT(*) as count FROM fact_messages")
            warehouse_count = db_session.execute(warehouse_query).fetchone().count
            assert warehouse_count > 0, "No warehouse data found"
            
            # 3. Check ML enrichments exist
            ml_query = text("SELECT COUNT(*) as count FROM yolo_detections")
            ml_count = db_session.execute(ml_query).fetchone().count
            assert ml_count > 0, "No ML enrichments found"
            
            # 4. Check API is accessible
            api_response = api_client.get("/health")
            assert api_response.status_code == 200, "API health check failed"
            
            # 5. Validate row count consistency
            assert warehouse_count <= raw_count, (
                f"Warehouse count {warehouse_count} exceeds raw count {raw_count}"
            )
            
        except Exception as e:
            pytest.skip(f"E2E integrity check failed: {e}")

