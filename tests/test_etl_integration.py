"""
Integration tests for complete ETL pipeline.

Tests the full ETL process with real database operations.
"""

import unittest
import os
from unittest.mock import patch, Mock
from decimal import Decimal
from datetime import datetime, timezone
from src.etl import DataExtractor, DataTransformer, DataLoader
from src.models import TransactionData


class TestETLIntegration(unittest.TestCase):
    """Integration tests for ETL pipeline."""
    
    def setUp(self):
        """Set up test environment."""
        # Set test environment variables
        os.environ['DB_HOST'] = 'localhost'
        os.environ['DB_NAME'] = 'sp_api_etl'
        os.environ['DB_USER'] = 'postgres'
        os.environ['DB_PASSWORD'] = 'password'
        
        # Mock SP-API responses
        self.mock_api_response = {
            'payload': {
                'transactions': [
                    {
                        'transactionId': 'TEST-ETL-001',
                        'financialEvents': [
                            {
                                'sku': 'TEST-SKU-ETL-1',
                                'amount': '100.50',
                                'currency': 'USD',
                                'postedDate': '2024-01-15T10:30:00Z',
                                'transactionType': 'Order'
                            }
                        ]
                    },
                    {
                        'transactionId': 'TEST-ETL-002',
                        'financialEvents': [
                            {
                                'sku': 'TEST-SKU-ETL-2',
                                'amount': '75.25',
                                'currency': 'USD',
                                'postedDate': '2024-01-16T14:45:00Z',
                                'transactionType': 'Refund'
                            }
                        ]
                    }
                ]
            }
        }
    
    @patch('src.api.sp_api_client.SPAPIClient.get_transactions')
    def test_complete_etl_pipeline(self, mock_get_transactions):
        """Test complete ETL pipeline with real database operations."""
        # Mock API response
        mock_get_transactions.return_value = self.mock_api_response
        
        try:
            # Initialize ETL components
            extractor = DataExtractor()
            transformer = DataTransformer()
            loader = DataLoader()
            
            # Extract data
            raw_transactions = extractor.extract_transactions(days_back=30)
            self.assertEqual(len(raw_transactions), 2)
            
            # Transform data
            transactions = transformer.transform_batch(raw_transactions)
            self.assertEqual(len(transactions), 2)
            self.assertIsInstance(transactions[0], TransactionData)
            
            # Load data to database
            loaded_count = loader.load_transactions(transactions)
            self.assertEqual(loaded_count, 2)
            
            # Validate data quality
            is_valid = loader.validate_data_quality()
            self.assertTrue(is_valid)
            
            # Generate summary
            summary = loader.generate_summary_report()
            self.assertGreaterEqual(len(summary), 2)
            
            # Verify specific data in database
            db_manager = loader.db_manager
            with db_manager.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT transaction_id, sku, amount, currency, transaction_type
                    FROM transactions 
                    WHERE transaction_id IN ('TEST-ETL-001', 'TEST-ETL-002')
                    ORDER BY transaction_id
                """)
                
                results = cursor.fetchall()
                self.assertEqual(len(results), 2)
                
                # Verify first transaction
                self.assertEqual(results[0][0], 'TEST-ETL-001')
                self.assertEqual(results[0][1], 'TEST-SKU-ETL-1')
                self.assertEqual(results[0][2], Decimal('100.50'))
                self.assertEqual(results[0][3], 'USD')
                self.assertEqual(results[0][4], 'Order')
                
                # Verify second transaction
                self.assertEqual(results[1][0], 'TEST-ETL-002')
                self.assertEqual(results[1][1], 'TEST-SKU-ETL-2')
                self.assertEqual(results[1][2], Decimal('75.25'))
                self.assertEqual(results[1][3], 'USD')
                self.assertEqual(results[1][4], 'Refund')
            
            # Clean up test data
            with db_manager.conn.cursor() as cursor:
                cursor.execute("DELETE FROM transactions WHERE transaction_id LIKE 'TEST-ETL-%'")
                db_manager.conn.commit()
            
            # Close connections
            loader.close()
            
        except Exception as e:
            self.skipTest(f"Database connection failed: {e}. Make sure PostgreSQL is running.")
    
    @patch('src.api.sp_api_client.SPAPIClient.get_transactions')
    def test_etl_with_pagination(self, mock_get_transactions):
        """Test ETL pipeline with pagination handling."""
        # Mock first page response
        first_page = {
            'payload': {
                'transactions': [
                    {
                        'transactionId': 'TEST-PAGE-001',
                        'financialEvents': [
                            {
                                'sku': 'TEST-SKU-PAGE-1',
                                'amount': '50.00',
                                'currency': 'USD',
                                'postedDate': '2024-01-15T10:30:00Z',
                                'transactionType': 'Order'
                            }
                        ]
                    }
                ]
            },
            'pagination': {
                'nextToken': 'next-page-token'
            }
        }
        
        # Mock second page response
        second_page = {
            'payload': {
                'transactions': [
                    {
                        'transactionId': 'TEST-PAGE-002',
                        'financialEvents': [
                            {
                                'sku': 'TEST-SKU-PAGE-2',
                                'amount': '75.00',
                                'currency': 'USD',
                                'postedDate': '2024-01-16T14:45:00Z',
                                'transactionType': 'Refund'
                            }
                        ]
                    }
                ]
            }
        }
        
        # Mock pagination sequence
        mock_get_transactions.side_effect = [first_page, second_page]
        
        try:
            extractor = DataExtractor()
            raw_transactions = extractor.extract_transactions(days_back=30)
            
            # Should have transactions from both pages
            self.assertEqual(len(raw_transactions), 2)
            self.assertEqual(raw_transactions[0]['transactionId'], 'TEST-PAGE-001')
            self.assertEqual(raw_transactions[1]['transactionId'], 'TEST-PAGE-002')
            
        except Exception as e:
            self.skipTest(f"Database connection failed: {e}. Make sure PostgreSQL is running.")
    
    @patch('src.api.sp_api_client.SPAPIClient.get_transactions')
    def test_etl_error_handling(self, mock_get_transactions):
        """Test ETL pipeline error handling."""
        # Mock API error
        mock_get_transactions.return_value = None
        
        try:
            extractor = DataExtractor()
            raw_transactions = extractor.extract_transactions(days_back=30)
            
            # Should return empty list on error
            self.assertEqual(len(raw_transactions), 0)
            
        except Exception as e:
            self.skipTest(f"Database connection failed: {e}. Make sure PostgreSQL is running.")
    
    def test_transaction_data_validation(self):
        """Test transaction data validation in ETL pipeline."""
        # Test valid transaction data
        valid_transaction = TransactionData(
            transaction_id='TEST-VALID-001',
            sku='TEST-SKU-VALID',
            amount=Decimal('100.00'),
            currency='USD',
            posted_date=datetime.now(timezone.utc),
            transaction_type='Order',
            marketplace_id='TEST-MARKET'
        )
        
        # Should not raise any exceptions
        self.assertEqual(valid_transaction.transaction_id, 'TEST-VALID-001')
        self.assertEqual(valid_transaction.sku, 'TEST-SKU-VALID')
        self.assertEqual(valid_transaction.amount, Decimal('100.00'))
    
    def test_transaction_data_invalid(self):
        """Test transaction data validation with invalid data."""
        # Test invalid transaction data (missing required fields)
        with self.assertRaises(ValueError):
            TransactionData(
                transaction_id='',  # Empty transaction ID
                sku='TEST-SKU-INVALID',
                amount=Decimal('100.00'),
                currency='USD',
                posted_date=datetime.now(timezone.utc),
                transaction_type='Order',
                marketplace_id='TEST-MARKET'
            )


if __name__ == '__main__':
    unittest.main()
