"""
Data extraction component for ETL pipeline.

Handles data retrieval from SP-API with pagination support.
"""

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Any
from ..api import SPAPIClient


class DataExtractor:
    """
    Data extraction component for ETL pipeline.
    
    Handles data retrieval from SP-API with pagination support
    and error handling.
    
    Attributes:
        api_client: SP-API client instance
    """
    
    def __init__(self) -> None:
        """Initialize data extractor with SP-API client."""
        self.api_client = SPAPIClient()
    
    def extract_transactions(self, days_back: int = 30, 
                           marketplace_id: Optional[str] = None,
                           transaction_status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Extract transaction data from SP-API with pagination support.
        
        Args:
            days_back: Number of days to look back for transactions
            marketplace_id: Optional marketplace identifier for filtering
            transaction_status: Optional transaction status filter
            
        Returns:
            List[Dict]: Raw transaction data from API
        """
        print(f"📥 Extracting transactions from last {days_back} days...")
        
        posted_after = (datetime.now(timezone.utc) - timedelta(days=days_back)).isoformat() + "Z"
        posted_before = datetime.now(timezone.utc).isoformat() + "Z"
        
        all_transactions = []
        next_token = None
        
        try:
            while True:
                response = self.api_client.get_transactions(
                    posted_after, 
                    posted_before, 
                    marketplace_id, 
                    transaction_status,
                    next_token
                )
                
                if not response or 'payload' not in response:
                    break
                
                transactions = response['payload'].get('transactions', [])
                all_transactions.extend(transactions)
                
                # Check for pagination
                next_token = response.get('pagination', {}).get('nextToken')
                if not next_token:
                    break
                
                print(f"📄 Fetched page with {len(transactions)} transactions, continuing...")
            
            print(f"✅ Found {len(all_transactions)} total transactions")
            return all_transactions
            
        except Exception as e:
            print(f"❌ Error extracting transactions: {e}")
            return all_transactions
