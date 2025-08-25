"""
Amazon SP-API client for financial transactions.

Handles authentication, API calls, and error management for
the SP-API Finances endpoint.
"""

import os
import time
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta, timezone


class SPAPIClient:
    """
    Amazon SP-API client for financial transactions.
    
    Handles authentication, API calls, and error management for
    the SP-API Finances endpoint.
    
    Attributes:
        client_id: SP-API client identifier
        client_secret: SP-API client secret key
        refresh_token: LWA refresh token for authentication
        access_token: Current access token (auto-refreshed)
        base_url: SP-API base endpoint URL
    """
    
    def __init__(self) -> None:
        """Initialize SP-API client with credentials from environment."""
        self.client_id = os.getenv('SP_API_CLIENT_ID')
        self.client_secret = os.getenv('SP_API_CLIENT_SECRET')
        self.refresh_token = os.getenv('SP_API_REFRESH_TOKEN')
        self.access_token = None
        self.base_url = "https://sellingpartnerapi-na.amazon.com"
        
        if not all([self.client_id, self.client_secret, self.refresh_token]):
            raise ValueError("Missing required SP-API environment variables")
    
    def get_access_token(self) -> str:
        """
        Retrieve access token using LWA refresh token.
        
        Returns:
            str: Valid access token for SP-API requests
            
        Raises:
            Exception: If token retrieval fails
        """
        if self.access_token:
            return self.access_token
        
        url = "https://api.amazon.com/auth/o2/token"
        data = {
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        response = requests.post(url, data=data)
        if response.status_code == 200:
            self.access_token = response.json()["access_token"]
            return self.access_token
        else:
            raise Exception(f"Failed to get access token: {response.status_code}")
    
    def get_transactions(self, posted_after: str, posted_before: str, 
                        marketplace_id: Optional[str] = None, 
                        transaction_status: Optional[str] = None,
                        next_token: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Retrieve financial transactions from SP-API.
        
        Args:
            posted_after: ISO 8601 datetime string for start date
            posted_before: ISO 8601 datetime string for end date
            marketplace_id: Optional marketplace identifier for filtering
            transaction_status: Optional transaction status filter
            next_token: Optional token for pagination
            
        Returns:
            Optional[Dict]: SP-API response with transactions or None if failed
            
        Raises:
            Exception: If API request fails after retries
        """
        endpoint = "/finances/2024-06-19/transactions"
        params = {
            "postedAfter": posted_after,
            "postedBefore": posted_before
        }
        
        # Add optional parameters if provided
        if marketplace_id:
            params["marketplaceId"] = marketplace_id
        if transaction_status:
            params["transactionStatus"] = transaction_status
        if next_token:
            params["nextToken"] = next_token
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                headers = {
                    "Authorization": f"Bearer {self.get_access_token()}",
                    "Content-Type": "application/json"
                }
                
                response = requests.get(
                    f"{self.base_url}{endpoint}",
                    headers=headers,
                    params=params
                )
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 403:
                    print("🔄 Token expired, refreshing...")
                    self.access_token = None
                    continue
                elif response.status_code == 429:
                    # Rate limiting: 0.5 requests/second, burst 10
                    wait_time = max(2, 2 ** attempt)
                    print(f"⏳ Rate limited (0.5 req/sec), waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"⚠️ API error {response.status_code}: {response.text}")
                    return None
                    
            except Exception as e:
                print(f"❌ Request failed: {e}")
                if attempt == max_retries - 1:
                    raise Exception(f"Failed to retrieve transactions after {max_retries} attempts")
                time.sleep(1)
        
        return None
