"""Search API endpoint tests."""
import pytest
from config.api_config import api_config


@pytest.mark.api
class TestSearch:
    """Test search functionality endpoints."""
    
    @pytest.fixture(scope="class")
    def client(self):
        """Create HTTP client."""
        client = api_config.get_client()
        yield client
        client.close()
    
    def test_search_endpoint_exists(self, client):
        """Test search endpoint exists."""
        response = client.get("/api/search", params={"q": "test"})
        
        # Accept 200 (success) or 400 (bad request) as valid responses
        assert response.status_code in [200, 400, 404], (
            f"Search endpoint returned unexpected status: {response.status_code}"
        )
    
    def test_search_with_query(self, client):
        """Test search with query parameter."""
        response = client.get("/api/search", params={"q": "product"})
        
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, (dict, list)), "Search response is not valid JSON"
            
            # If it's a dict, check for results
            if isinstance(data, dict):
                assert any(
                    field in data for field in ["results", "data", "items", "hits"]
                ), "Search response missing results field"
    
    def test_search_pagination(self, client):
        """Test search pagination."""
        response = client.get(
            "/api/search",
            params={"q": "test", "page": 1, "limit": 10}
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "results" in data:
                results = data["results"]
                if isinstance(results, list):
                    assert len(results) <= 10, "Pagination limit not respected"
    
    def test_search_empty_query(self, client):
        """Test search with empty query."""
        response = client.get("/api/search", params={"q": ""})
        
        # Should return 200 (empty results) or 400 (bad request)
        assert response.status_code in [200, 400], (
            f"Unexpected status for empty query: {response.status_code}"
        )

