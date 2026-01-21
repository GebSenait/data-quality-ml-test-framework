"""API health check tests."""

import pytest

from config.api_config import api_config


@pytest.mark.api
class TestHealth:
    """Test API health and availability."""

    @pytest.fixture(scope="class")
    def client(self):
        """Create HTTP client."""
        client = api_config.get_client()
        yield client
        client.close()

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert (
            response.status_code == 200
        ), f"Health check failed with status {response.status_code}"

        data = response.json()
        assert "status" in data, "Health response missing 'status' field"
        assert data["status"] in [
            "healthy",
            "ok",
        ], f"Unexpected health status: {data['status']}"

    def test_api_availability(self, client):
        """Test API base URL is accessible."""
        try:
            response = client.get("/")
            # Accept 200, 404, or 405 (method not allowed) as valid responses
            assert response.status_code in [
                200,
                404,
                405,
            ], f"API not accessible. Status: {response.status_code}"
        except Exception as e:
            pytest.fail(f"API not accessible: {e}")
