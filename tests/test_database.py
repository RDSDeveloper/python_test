"""
Unit tests for database operations.

Tests actual database connections and data persistence.
"""

import unittest
import os
from decimal import Decimal
from datetime import datetime, timezone
from src.database import PostgresManager


class TestPostgresManager(unittest.TestCase):
    """Test cases for PostgreSQL database manager."""
    
    def setUp(self):
        """Set up test environment with database connection."""
        # Set test environment variables
        os.environ['DB_HOST'] = 'localhost'
        os.environ['DB_NAME'] = 'sp_api_etl'
        os.environ['DB_USER'] = 'postgres'
        os.environ['DB_PASSWORD'] = 'password'
        
        try:
            self.db_manager = PostgresManager()
            # Clear test data
            self._clear_test_data()
        except Exception as e:
            self.skipTest(f"Database connection failed: {e}. Make sure PostgreSQL is running.")
    
    def tearDown(self):
        """Clean up test data and close connections."""
        if hasattr(self, 'db_manager'):
            self._clear_test_data()
            self.db_manager.close()
    
    def _clear_test_data(self):
        """Clear test data from database."""
        with self.db_manager.conn.cursor() as cursor:
            cursor.execute("DELETE FROM transactions WHERE transaction_id LIKE 'TEST-%'")
            self.db_manager.conn.commit()
    
    def test_database_connection(self):
        """Test that database connection is established."""
        self.assertIsNotNone(self.db_manager.conn)
        self.assertFalse(self.db_manager.conn.closed)
    
    def test_tables_exist(self):
        """Test that required tables are created."""
        with self.db_manager.conn.cursor() as cursor:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('transactions', 'summaries')
            """)
            tables = [row[0] for row in cursor.fetchall()]
            
            self.assertIn('transactions', tables)
            self.assertIn('summaries', tables)
    
    def test_save_transaction_success(self):
        """Test that transaction data is actually saved to database."""
        # Test data
        test_transaction = {
            'transaction_id': 'TEST-SAVE-001',
            'sku': 'TEST-SKU-001',
            'amount': Decimal('150.75'),
            'currency': 'USD',
            'posted_date': datetime.now(timezone.utc),
            'transaction_type': 'Order',
            'marketplace_id': 'TEST-MARKET'
        }
        
        # Save transaction
        self.db_manager.save_transaction(test_transaction)
        
        # Verify it was actually saved
        with self.db_manager.conn.cursor() as cursor:
            cursor.execute("""
                SELECT transaction_id, sku, amount, currency, transaction_type, marketplace_id
                FROM transactions 
                WHERE transaction_id = %s
            """, (test_transaction['transaction_id'],))
            
            result = cursor.fetchone()
            self.assertIsNotNone(result)
            
            # Verify all fields
            self.assertEqual(result[0], test_transaction['transaction_id'])
            self.assertEqual(result[1], test_transaction['sku'])
            self.assertEqual(result[2], test_transaction['amount'])
            self.assertEqual(result[3], test_transaction['currency'])
            self.assertEqual(result[4], test_transaction['transaction_type'])
            self.assertEqual(result[5], test_transaction['marketplace_id'])
    
    def test_duplicate_transaction_handling(self):
        """Test that duplicate transactions are handled correctly."""
        test_transaction = {
            'transaction_id': 'TEST-DUP-001',
            'sku': 'TEST-SKU-DUP',
            'amount': Decimal('100.00'),
            'currency': 'USD',
            'posted_date': datetime.now(timezone.utc),
            'transaction_type': 'Order',
            'marketplace_id': 'TEST-MARKET'
        }
        
        # Save first time
        self.db_manager.save_transaction(test_transaction)
        
        # Try to save again (should not fail due to ON CONFLICT DO NOTHING)
        self.db_manager.save_transaction(test_transaction)
        
        # Verify only one record exists
        with self.db_manager.conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) FROM transactions 
                WHERE transaction_id = %s
            """, (test_transaction['transaction_id'],))
            
            count = cursor.fetchone()[0]
            self.assertEqual(count, 1)
    
    def test_get_duplicates(self):
        """Test duplicate detection functionality."""
        # Insert test data with potential duplicates
        test_data = [
            {
                'transaction_id': 'TEST-DUP-A',
                'sku': 'TEST-SKU-A',
                'amount': Decimal('50.00'),
                'currency': 'USD',
                'posted_date': datetime.now(timezone.utc),
                'transaction_type': 'Order',
                'marketplace_id': 'TEST-MARKET'
            },
            {
                'transaction_id': 'TEST-DUP-B',
                'sku': 'TEST-SKU-B',
                'amount': Decimal('75.00'),
                'currency': 'USD',
                'posted_date': datetime.now(timezone.utc),
                'transaction_type': 'Order',
                'marketplace_id': 'TEST-MARKET'
            }
        ]
        
        # Save test data
        for data in test_data:
            self.db_manager.save_transaction(data)
        
        # Check for duplicates (should be none in clean test)
        duplicates = self.db_manager.get_duplicates()
        self.assertEqual(len(duplicates), 0)
    
    def test_get_missing_data(self):
        """Test missing data detection."""
        # Insert transaction with complete data
        complete_transaction = {
            'transaction_id': 'TEST-COMPLETE-001',
            'sku': 'TEST-SKU-COMPLETE',
            'amount': Decimal('200.00'),
            'currency': 'USD',
            'posted_date': datetime.now(timezone.utc),
            'transaction_type': 'Order',
            'marketplace_id': 'TEST-MARKET'
        }
        
        self.db_manager.save_transaction(complete_transaction)
        
        # Check for missing data (should be none)
        missing_data = self.db_manager.get_missing_data()
        self.assertEqual(len(missing_data), 0)
    
    def test_generate_summary(self):
        """Test summary generation functionality."""
        # Insert multiple transactions for same SKU
        test_transactions = [
            {
                'transaction_id': 'TEST-SUMMARY-001',
                'sku': 'TEST-SKU-SUMMARY',
                'amount': Decimal('100.00'),
                'currency': 'USD',
                'posted_date': datetime.now(timezone.utc),
                'transaction_type': 'Order',
                'marketplace_id': 'TEST-MARKET'
            },
            {
                'transaction_id': 'TEST-SUMMARY-002',
                'sku': 'TEST-SKU-SUMMARY',
                'amount': Decimal('150.00'),
                'currency': 'USD',
                'posted_date': datetime.now(timezone.utc),
                'transaction_type': 'Order',
                'marketplace_id': 'TEST-MARKET'
            },
            {
                'transaction_id': 'TEST-SUMMARY-003',
                'sku': 'TEST-SKU-OTHER',
                'amount': Decimal('75.00'),
                'currency': 'USD',
                'posted_date': datetime.now(timezone.utc),
                'transaction_type': 'Refund',
                'marketplace_id': 'TEST-MARKET'
            }
        ]
        
        # Save all transactions
        for transaction in test_transactions:
            self.db_manager.save_transaction(transaction)
        
        # Generate summary
        summary = self.db_manager.generate_summary()
        
        # Verify summary data
        self.assertGreaterEqual(len(summary), 2)
        
        # Find TEST-SKU-SUMMARY in summary
        summary_sku = next((item for item in summary if item['sku'] == 'TEST-SKU-SUMMARY'), None)
        self.assertIsNotNone(summary_sku)
        self.assertEqual(summary_sku['transaction_count'], 2)
        self.assertEqual(summary_sku['total_amount'], Decimal('250.00'))
    
    def test_transaction_data_integrity(self):
        """Test that all transaction data is preserved correctly."""
        test_transaction = {
            'transaction_id': 'TEST-INTEGRITY-001',
            'sku': 'TEST-SKU-INTEGRITY',
            'amount': Decimal('123.45'),
            'currency': 'EUR',
            'posted_date': datetime(2024, 1, 15, 10, 30, 0, tzinfo=timezone.utc),
            'transaction_type': 'Commission',
            'marketplace_id': 'EU-MARKET'
        }
        
        # Save transaction
        self.db_manager.save_transaction(test_transaction)
        
        # Retrieve and verify exact data
        with self.db_manager.conn.cursor() as cursor:
            cursor.execute("""
                SELECT transaction_id, sku, amount, currency, posted_date, transaction_type, marketplace_id
                FROM transactions 
                WHERE transaction_id = %s
            """, (test_transaction['transaction_id'],))
            
            result = cursor.fetchone()
            self.assertIsNotNone(result)
            
            # Verify exact data preservation
            self.assertEqual(result[0], test_transaction['transaction_id'])
            self.assertEqual(result[1], test_transaction['sku'])
            self.assertEqual(result[2], test_transaction['amount'])
            self.assertEqual(result[3], test_transaction['currency'])
            # Compare dates without timezone info (PostgreSQL stores as UTC)
            self.assertEqual(result[4].replace(tzinfo=timezone.utc), test_transaction['posted_date'])
            self.assertEqual(result[5], test_transaction['transaction_type'])
            self.assertEqual(result[6], test_transaction['marketplace_id'])
    
    def test_real_data_persistence_demo(self):
        """Test that demonstrates real data persistence without cleanup."""
        print("\n=== REAL DATA PERSISTENCE DEMONSTRATION ===")
        
        # Test data that will be saved and NOT cleaned up
        test_transaction = {
            'transaction_id': 'DEMO-PERSISTENCE-001',
            'sku': 'DEMO-SKU-PERSISTENCE',
            'amount': Decimal('999.99'),
            'currency': 'USD',
            'posted_date': datetime.now(timezone.utc),
            'transaction_type': 'Demo',
            'marketplace_id': 'DEMO-MARKET'
        }
        
        print(f"Saving transaction: {test_transaction['transaction_id']}")
        
        # Save transaction
        self.db_manager.save_transaction(test_transaction)
        
        # Verify it was actually saved by querying the database
        with self.db_manager.conn.cursor() as cursor:
            cursor.execute("""
                SELECT transaction_id, sku, amount, currency, transaction_type, marketplace_id
                FROM transactions 
                WHERE transaction_id = %s
            """, (test_transaction['transaction_id'],))
            
            result = cursor.fetchone()
            
            if result:
                print(f"SUCCESS: DATA ACTUALLY SAVED TO DATABASE:")
                print(f"   Transaction ID: {result[0]}")
                print(f"   SKU: {result[1]}")
                print(f"   Amount: {result[2]}")
                print(f"   Currency: {result[3]}")
                print(f"   Type: {result[4]}")
                print(f"   Market: {result[5]}")
                
                # Verify the data matches exactly
                self.assertEqual(result[0], test_transaction['transaction_id'])
                self.assertEqual(result[1], test_transaction['sku'])
                self.assertEqual(result[2], test_transaction['amount'])
                self.assertEqual(result[3], test_transaction['currency'])
                self.assertEqual(result[4], test_transaction['transaction_type'])
                self.assertEqual(result[5], test_transaction['marketplace_id'])
                
                print("SUCCESS: VERIFICATION COMPLETE - Data is REALLY in the database")
            else:
                print("ERROR: Data was NOT saved to database")
                self.fail("Data was not persisted to database")
        
        print("=== END OF DEMONSTRATION ===\n")
        
        # IMPORTANT: We do NOT clean up this data so you can verify manually


if __name__ == '__main__':
    unittest.main()
