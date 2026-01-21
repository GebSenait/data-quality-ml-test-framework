"""API configuration and client setup."""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()


class APIConfig:
    """API configuration and client handler."""
    
    def __init__(self):
        self.base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
        self.timeout = int(os.getenv("API_TIMEOUT", "30"))
    
    def get_client(self):
        """Create and return HTTP client."""
        return httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            follow_redirects=True
        )
    
    def get_async_client(self):
        """Create and return async HTTP client."""
        return httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            follow_redirects=True
        )


# Global instance
api_config = APIConfig()

