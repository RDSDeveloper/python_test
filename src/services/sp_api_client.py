"""
Amazon SP-API HTTP client with LWA authentication and AWS SigV4 signing.
Handles all HTTP requests to SP-API endpoints.
"""
import time
import requests
from typing import Dict, Any, Optional, Union
from urllib.parse import urlencode
from structlog import get_logger

from src.services.auth_service import lwa_auth_service
from src.services.sigv4_service import sigv4_service
from src.config.settings import settings

logger = get_logger(__name__)


class SPAPIClient:
    """HTTP client for Amazon SP-API with authentication and signing."""
    
    def __init__(self):
        self.base_url = settings.sp_api_base_url
        self.session = requests.Session()
        self.session.timeout = 30
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0 / settings.rate_limit_per_second
        
    def _rate_limit(self) -> None:
        """Ensure we respect SP-API rate limits."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _get_headers(self, method: str = "GET", body: Optional[str] = None) -> Dict[str, str]:
        """
        Get authenticated headers for SP-API request.
        
        Args:
            method: HTTP method
            body: Request body (if any)
            
        Returns:
            Dict containing all required headers
        """
        # Get LWA access token
        access_token = lwa_auth_service.get_access_token()
        
        # Base headers
        headers = {
            "x-amz-access-token": access_token,
            "User-Agent": "SP-API-ETL/1.0"
        }
        
        # Sign the request with SigV4
        signed_headers = sigv4_service.sign_request(method, self.base_url, headers, body)
        
        return signed_headers
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """
        Handle SP-API response and common error cases.
        
        Args:
            response: HTTP response object
            
        Returns:
            Parsed JSON response
            
        Raises:
            Exception: For various error conditions
        """
        if response.status_code == 200:
            try:
                return response.json()
            except ValueError as e:
                logger.error("Invalid JSON response", error=str(e), response_text=response.text)
                raise Exception(f"Invalid JSON response: {e}")
        
        elif response.status_code == 403:
            logger.warning("Access denied (403) - token may be expired")
            # Clear token to force refresh on next request
            lwa_auth_service.clear_token()
            raise Exception("Access denied - authentication failed")
        
        elif response.status_code == 429:
            logger.warning("Rate limit exceeded (429) - throttling")
            raise Exception("Rate limit exceeded - throttling")
        
        elif response.status_code == 500:
            logger.error("Internal server error (500)")
            raise Exception("SP-API internal server error")
        
        elif response.status_code == 503:
            logger.error("Service unavailable (503)")
            raise Exception("SP-API service unavailable")
        
        else:
            logger.error(
                "Unexpected response status",
                status_code=response.status_code,
                response_text=response.text
            )
            raise Exception(f"Unexpected response: {response.status_code}")
    
    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make a GET request to SP-API endpoint.
        
        Args:
            endpoint: API endpoint (e.g., '/finances/2024-06-19/transactions')
            params: Query parameters
            
        Returns:
            Parsed JSON response
            
        Raises:
            Exception: For various error conditions
        """
        try:
            # Rate limiting
            self._rate_limit()
            
            # Build full URL
            url = f"{self.base_url}{endpoint}"
            
            # Get authenticated headers
            headers = self._get_headers("GET")
            
            # Make request
            logger.debug(
                "Making SP-API GET request",
                url=url,
                params=params
            )
            
            response = self.session.get(url, headers=headers, params=params)
            
            # Handle response
            return self._handle_response(response)
            
        except requests.RequestException as e:
            logger.error("Network error during SP-API request", error=str(e))
            raise Exception(f"Network error: {e}")
        except Exception as e:
            logger.error("Error during SP-API request", error=str(e))
            raise
    
    def post(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make a POST request to SP-API endpoint.
        
        Args:
            endpoint: API endpoint
            data: Request body data
            
        Returns:
            Parsed JSON response
            
        Raises:
            Exception: For various error conditions
        """
        try:
            # Rate limiting
            self._rate_limit()
            
            # Build full URL
            url = f"{self.base_url}{endpoint}"
            
            # Prepare body
            body = None
            if data:
                import json
                body = json.dumps(data)
            
            # Get authenticated headers
            headers = self._get_headers("POST", body)
            
            # Make request
            logger.debug(
                "Making SP-API POST request",
                url=url,
                data=data
            )
            
            response = self.session.post(url, headers=headers, data=body)
            
            # Handle response
            return self._handle_response(response)
            
        except requests.RequestException as e:
            logger.error("Network error during SP-API request", error=str(e))
            raise Exception(f"Network error: {e}")
        except Exception as e:
            logger.error("Error during SP-API request", error=str(e))
            raise
    
    def test_connection(self) -> bool:
        """
        Test SP-API connection and authentication.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try to get a simple endpoint to test authentication
            # We'll use the finances endpoint as a test
            test_params = {
                "postedAfter": "2024-01-01T00:00:00Z",
                "postedBefore": "2024-01-02T00:00:00Z",
                "marketplaceId": settings.marketplace_id
            }
            
            response = self.get("/finances/2024-06-19/transactions", test_params)
            
            logger.info("SP-API connection test successful")
            return True
            
        except Exception as e:
            logger.error("SP-API connection test failed", error=str(e))
            return False


sp_api_client = SPAPIClient()
