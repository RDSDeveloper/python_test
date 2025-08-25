"""
Data loading component for ETL pipeline.

Handles data persistence and database operations.
"""

from typing import Dict, List, Any
from ..models import TransactionData
from ..database import PostgresManager


class DataLoader:
    """
    Data loading component for ETL pipeline.
    
    Handles data persistence and database operations
    for storing transformed transaction data.
    
    Attributes:
        db_manager: PostgreSQL database manager
    """
    
    def __init__(self) -> None:
        """Initialize data loader with database manager."""
        self.db_manager = PostgresManager()
    
    def load_transactions(self, transactions: List[TransactionData]) -> int:
        """
        Load transformed transactions to database.
        
        Args:
            transactions: List of transformed transaction data
            
        Returns:
            int: Number of successfully loaded transactions
        """
        print(f"💾 Loading {len(transactions)} transactions to database...")
        
        loaded_count = 0
        for transaction in transactions:
            try:
                # Convert TransactionData to dictionary for database
                transaction_dict = {
                    'transaction_id': transaction.transaction_id,
                    'sku': transaction.sku,
                    'amount': transaction.amount,
                    'currency': transaction.currency,
                    'posted_date': transaction.posted_date,
                    'transaction_type': transaction.transaction_type,
                    'marketplace_id': transaction.marketplace_id
                }
                
                self.db_manager.save_transaction(transaction_dict)
                loaded_count += 1
                
            except Exception as e:
                print(f"❌ Error loading transaction {transaction.transaction_id}: {e}")
                continue
        
        print(f"✅ Successfully loaded {loaded_count} transactions")
        return loaded_count
    
    def validate_data_quality(self) -> bool:
        """
        Validate data quality and integrity.
        
        Returns:
            bool: True if data quality is acceptable
        """
        print("🔍 Validating data quality...")
        
        duplicates = self.db_manager.get_duplicates()
        missing_data = self.db_manager.get_missing_data()
        
        if duplicates:
            print(f"⚠️ Found {len(duplicates)} duplicate transaction IDs")
            for dup in duplicates:
                print(f"   {dup['transaction_id']}: {dup['count']} occurrences")
        else:
            print("✅ No duplicate transaction IDs found")
        
        if missing_data:
            print(f"⚠️ Found {len(missing_data)} transactions with missing data")
            for missing in missing_data:
                print(f"   {missing['transaction_id']}: missing fields")
        else:
            print("✅ All transactions have complete data")
        
        return len(duplicates) == 0 and len(missing_data) == 0
    
    def generate_summary_report(self) -> List[Dict[str, Any]]:
        """
        Generate comprehensive summary report.
        
        Returns:
            List[Dict]: Summary data for reporting
        """
        print("📊 Generating summary report...")
        
        summary = self.db_manager.generate_summary()
        
        print("\n📊 SUMMARY BY SKU:")
        print("=" * 50)
        print(f"{'SKU':<20} {'Count':<8} {'Total Amount':<15}")
        print("-" * 50)
        
        total_transactions = 0
        total_amount = 0
        
        for row in summary:
            sku = row['sku'][:19] if row['sku'] else 'UNKNOWN'
            count = row['transaction_count']
            amount = row['total_amount']
            
            print(f"{sku:<20} {count:<8} ${amount:<14.2f}")
            
            total_transactions += count
            total_amount += amount
        
        print("-" * 50)
        print(f"{'TOTAL':<20} {total_transactions:<8} ${total_amount:<14.2f}")
        
        return summary
    
    def close(self) -> None:
        """Close database connection."""
        self.db_manager.close()
