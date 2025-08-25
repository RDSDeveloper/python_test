"""
LWA (Login with Amazon) authentication service for Amazon SP-API.
Handles token refresh and access token management.
"""
import time
import requests
from typing import Optional, Dict, Any
from structlog import get_logger

from src.config.settings import settings

logger = get_logger(__name__)


class LWAAuthService:
    """Service for handling LWA authentication with Amazon SP-API."""
    
    def __init__(self):
        self.access_token: Optional[str] = None
        self.token_expires_at: Optional[float] = None
        self.lwa_token_url = "https://api.amazon.com/auth/o2/token"
        
    def get_access_token(self) -> str:
        """
        Get a valid access token, refreshing if necessary.
        
        Returns:
            str: Valid access token for SP-API requests
            
        Raises:
            Exception: If unable to obtain access token
        """
        # Check if current token is still valid (with 5 minute buffer)
        if (self.access_token and self.token_expires_at and 
            time.time() < self.token_expires_at - 300):
            return self.access_token
            
        logger.info("Access token expired or missing, refreshing...")
        return self._refresh_access_token()
    
    def _refresh_access_token(self) -> str:
        """
        Refresh the LWA access token using refresh token.
        
        Returns:
            str: New access token
            
        Raises:
            Exception: If refresh fails
        """
        try:
            payload = {
                "grant_type": "refresh_token",
                "refresh_token": settings.lwa_refresh_token,
                "client_id": settings.lwa_client_id,
                "client_secret": settings.lwa_client_secret
            }
            
            response = requests.post(
                self.lwa_token_url,
                data=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                logger.error(
                    "Failed to refresh LWA token",
                    status_code=response.status_code,
                    response_text=response.text
                )
                raise Exception(f"LWA token refresh failed: {response.status_code}")
            
            token_data = response.json()
            
            # Extract token information
            self.access_token = token_data["access_token"]
            expires_in = token_data.get("expires_in", 3600)  # Default 1 hour
            self.token_expires_at = time.time() + expires_in
            
            logger.info(
                "LWA access token refreshed successfully",
                expires_in=expires_in,
                expires_at=self.token_expires_at
            )
            
            return self.access_token
            
        except requests.RequestException as e:
            logger.error("Network error during LWA token refresh", error=str(e))
            raise Exception(f"Network error during LWA token refresh: {e}")
        except KeyError as e:
            logger.error("Invalid response format from LWA", missing_field=str(e))
            raise Exception(f"Invalid LWA response format: {e}")
        except Exception as e:
            logger.error("Unexpected error during LWA token refresh", error=str(e))
            raise Exception(f"LWA token refresh failed: {e}")
    
    def is_token_valid(self) -> bool:
        """
        Check if current access token is still valid.
        
        Returns:
            bool: True if token is valid, False otherwise
        """
        return (self.access_token is not None and 
                self.token_expires_at is not None and 
                time.time() < self.token_expires_at - 300)
    
    def clear_token(self) -> None:
        """Clear the current access token, forcing a refresh on next request."""
        self.access_token = None
        self.token_expires_at = None
        logger.info("LWA access token cleared")


lwa_auth_service = LWAAuthService()
