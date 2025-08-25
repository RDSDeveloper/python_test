"""
AWS SigV4 signing service for Amazon SP-API requests.
Handles request signing and authentication headers.
"""
import hashlib
import hmac
import time
from datetime import datetime
from typing import Dict, Any, Optional
from urllib.parse import urlparse, parse_qs, urlencode
from structlog import get_logger

import boto3
from botocore.auth import SigV4Auth
from botocore.credentials import Credentials
from botocore.awsrequest import AWSRequest

from src.config.settings import settings

logger = get_logger(__name__)


class SigV4Service:
    """Service for AWS SigV4 request signing."""
    
    def __init__(self):
        self.credentials = Credentials(
            access_key=settings.aws_access_key_id,
            secret_key=settings.aws_secret_access_key
        )
        self.region = settings.sp_api_region
        self.service = "execute-api"
        
    def sign_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        body: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Sign an HTTP request using AWS SigV4.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Full URL for the request
            headers: Optional headers to include
            body: Optional request body
            
        Returns:
            Dict containing signed headers
            
        Raises:
            Exception: If signing fails
        """
        try:
            # Parse URL components
            parsed_url = urlparse(url)
            
            # Prepare headers
            if headers is None:
                headers = {}
            
            # Add required headers
            headers.update({
                "Host": parsed_url.netloc,
                "Content-Type": "application/json",
                "Accept": "application/json"
            })
            
            # Create AWS request object
            aws_request = AWSRequest(
                method=method,
                url=url,
                data=body,
                headers=headers
            )
            
            # Sign the request
            SigV4Auth(self.credentials, self.service, self.region).add_auth(aws_request)
            
            # Extract signed headers
            signed_headers = dict(aws_request.headers)
            
            logger.debug(
                "Request signed successfully",
                method=method,
                url=url,
                region=self.region,
                service=self.service
            )
            
            return signed_headers
            
        except Exception as e:
            logger.error("Failed to sign request with SigV4", error=str(e))
            raise Exception(f"SigV4 signing failed: {e}")
    
    def sign_get_request(self, url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
        """
        Sign a GET request with query parameters.
        
        Args:
            url: Base URL
            params: Query parameters to add
            
        Returns:
            Dict containing signed headers
        """
        # Build full URL with parameters
        if params:
            query_string = urlencode(params)
            full_url = f"{url}?{query_string}"
        else:
            full_url = url
            
        return self.sign_request("GET", full_url)
    
    def get_credentials_info(self) -> Dict[str, str]:
        """
        Get information about current credentials (for debugging).
        
        Returns:
            Dict with credential information
        """
        return {
            "access_key_id": self.credentials.access_key,
            "secret_key": self.credentials.secret_key[:8] + "..." if self.credentials.secret_key else None,
            "region": self.region,
            "service": self.service
        }


sigv4_service = SigV4Service()
