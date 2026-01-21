"""Visual content API endpoint tests."""

import pytest

from config.api_config import api_config


@pytest.mark.api
class TestVisualContent:
    """Test visual content stats endpoint (ML-driven)."""

    @pytest.fixture(scope="class")
    def client(self):
        """Create HTTP client."""
        client = api_config.get_client()
        yield client
        client.close()

    def test_visual_content_stats(self, client):
        """Test visual content statistics endpoint."""
        response = client.get("/api/reports/visual-content")

        assert (
            response.status_code == 200
        ), f"Visual content endpoint failed with status {response.status_code}"

        data = response.json()
        assert isinstance(data, dict), "Response is not a valid JSON object"

    def test_image_categories_present(self, client):
        """Validate image categories are present in response."""
        response = client.get("/api/reports/visual-content")

        if response.status_code == 200:
            data = response.json()

            # Check for image_categories field
            if "image_categories" in data:
                categories = data["image_categories"]
                assert isinstance(
                    categories, dict
                ), "image_categories should be a dictionary"

                # Validate expected categories
                expected_categories = [
                    "promotional",
                    "product_display",
                    "lifestyle",
                    "other",
                ]
                for category in expected_categories:
                    if category in categories:
                        assert isinstance(
                            categories[category], (int, float)
                        ), f"Category {category} count should be numeric"
                        assert (
                            categories[category] >= 0
                        ), f"Category {category} count cannot be negative"

    def test_confidence_metrics(self, client):
        """Validate confidence score metrics if present."""
        response = client.get("/api/reports/visual-content")

        if response.status_code == 200:
            data = response.json()

            # Check for confidence-related metrics
            if "avg_confidence" in data or "confidence" in data:
                confidence_field = data.get("avg_confidence") or data.get(
                    "confidence", {}
                )

                if isinstance(confidence_field, dict):
                    avg_conf = confidence_field.get("average") or confidence_field.get(
                        "mean"
                    )
                else:
                    avg_conf = confidence_field

                if avg_conf is not None:
                    assert (
                        0 <= avg_conf <= 1
                    ), f"Average confidence {avg_conf} must be between 0 and 1"
