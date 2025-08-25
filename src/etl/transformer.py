"""
Data transformation component for ETL pipeline.

Handles data transformation and validation logic.
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, List, Optional, Any
from ..models import TransactionData


class DataTransformer:
    """
    Data transformation component for ETL pipeline.
    
    Handles data transformation and validation logic
    for converting raw API data to structured format.
    """
    
    def transform_transaction(self, raw_transaction: Dict[str, Any]) -> Optional[TransactionData]:
        """
        Transform raw transaction data into structured format.
        
        Args:
            raw_transaction: Raw transaction data from API
            
        Returns:
            Optional[TransactionData]: Transformed transaction or None if invalid
        """
        try:
            transaction_id = raw_transaction.get('transactionId', '')
            financial_events = raw_transaction.get('financialEvents', [])
            
            if not financial_events:
                return None
            
            # Extract first financial event
            event = financial_events[0]
            
            # Extract amount from various possible fields
            amount = None
            for field in ['amount', 'baseValue', 'taxValue']:
                if field in event and event[field]:
                    try:
                        amount = Decimal(str(event[field]))
                        break
                    except:
                        continue
            
            if not amount:
                return None
            
            # Extract SKU
            sku = event.get('sku') or event.get('sellerSku') or 'UNKNOWN'
            
            # Parse date
            posted_date = None
            if 'postedDate' in event:
                try:
                    posted_date = datetime.fromisoformat(event['postedDate'].replace('Z', '+00:00'))
                except:
                    posted_date = datetime.now(timezone.utc)
            
            return TransactionData(
                transaction_id=transaction_id,
                sku=sku,
                amount=amount,
                currency=event.get('currency', 'USD'),
                posted_date=posted_date,
                transaction_type=event.get('transactionType', 'unknown'),
                marketplace_id='default'
            )
            
        except Exception as e:
            print(f"❌ Error transforming transaction {raw_transaction.get('transactionId', 'unknown')}: {e}")
            return None
    
    def transform_batch(self, raw_transactions: List[Dict[str, Any]]) -> List[TransactionData]:
        """
        Transform a batch of raw transactions.
        
        Args:
            raw_transactions: List of raw transaction data
            
        Returns:
            List[TransactionData]: List of transformed transactions
        """
        transformed = []
        for raw in raw_transactions:
            result = self.transform_transaction(raw)
            if result:
                transformed.append(result)
        
        print(f"✅ Transformed {len(transformed)} transactions")
        return transformed
