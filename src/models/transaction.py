"""
Transaction data model for ETL pipeline.

Defines the structure for financial transaction records.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class TransactionData:
    """Data structure for transformed transaction records."""
    
    transaction_id: str
    sku: str
    amount: Decimal
    currency: str
    posted_date: datetime
    transaction_type: str
    marketplace_id: str
    
    def __post_init__(self):
        """Validate transaction data after initialization."""
        if not self.transaction_id:
            raise ValueError("Transaction ID cannot be empty")
        if not self.sku:
            raise ValueError("SKU cannot be empty")
        if self.amount is None:
            raise ValueError("Amount cannot be None")
        if not self.currency:
            raise ValueError("Currency cannot be empty")
        if not self.posted_date:
            raise ValueError("Posted date cannot be None")
