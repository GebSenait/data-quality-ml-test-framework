"""Top products API endpoint tests."""
import pytest
from config.api_config import api_config


@pytest.mark.api
class TestTopProducts:
    """Test top products analytical endpoint."""
    
    @pytest.fixture(scope="class")
    def client(self):
        """Create HTTP client."""
        client = api_config.get_client()
        yield client
        client.close()
    
    def test_top_products_endpoint_exists(self, client):
        """Test top products endpoint exists and returns valid response."""
        response = client.get("/api/reports/top-products")
        
        assert response.status_code == 200, (
            f"Top products endpoint failed with status {response.status_code}"
        )
        
        data = response.json()
        assert isinstance(data, (dict, list)), "Response is not a valid JSON object/array"
    
    def test_top_products_response_schema(self, client):
        """Validate top products response schema."""
        response = client.get("/api/reports/top-products")
        
        if response.status_code == 200:
            data = response.json()
            
            # If it's a list, check structure
            if isinstance(data, list):
                if len(data) > 0:
                    item = data[0]
                    assert "product" in item or "name" in item or "id" in item, (
                        "Product items missing identifier field"
                    )
            # If it's a dict, check for expected fields
            elif isinstance(data, dict):
                assert "products" in data or "data" in data or "results" in data, (
                    "Response missing expected data field"
                )
    
    def test_top_products_pagination(self, client):
        """Test pagination parameters if supported."""
        # Test with limit parameter
        response = client.get("/api/reports/top-products", params={"limit": 10})
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                assert len(data) <= 10, "Pagination limit not respected"
    
    def test_top_products_time_range(self, client):
        """Test time range filtering if supported."""
        response = client.get(
            "/api/reports/top-products",
            params={"start_date": "2024-01-01", "end_date": "2024-12-31"}
        )
        
        # Should return 200 or 400 (if params invalid)
        assert response.status_code in [200, 400], (
            f"Unexpected status code: {response.status_code}"
        )

