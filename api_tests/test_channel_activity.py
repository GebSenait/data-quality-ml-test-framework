"""Channel activity API endpoint tests."""
import pytest
from config.api_config import api_config


@pytest.mark.api
class TestChannelActivity:
    """Test channel activity analytical endpoint."""
    
    @pytest.fixture(scope="class")
    def client(self):
        """Create HTTP client."""
        client = api_config.get_client()
        yield client
        client.close()
    
    def test_channel_activity_endpoint(self, client):
        """Test channel activity endpoint exists."""
        response = client.get("/api/reports/channel-activity")
        
        assert response.status_code == 200, (
            f"Channel activity endpoint failed with status {response.status_code}"
        )
        
        data = response.json()
        assert isinstance(data, (dict, list)), "Response is not a valid JSON object/array"
    
    def test_channel_activity_response_structure(self, client):
        """Validate channel activity response structure."""
        response = client.get("/api/reports/channel-activity")
        
        if response.status_code == 200:
            data = response.json()
            
            # Check for channel-related fields
            if isinstance(data, list):
                if len(data) > 0:
                    item = data[0]
                    assert any(
                        field in item for field in ["channel", "channel_name", "name"]
                    ), "Channel items missing identifier field"
            elif isinstance(data, dict):
                # Check for activity metrics
                assert any(
                    field in data for field in ["channels", "data", "activity", "results"]
                ), "Response missing expected data field"

