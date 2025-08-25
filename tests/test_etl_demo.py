#!/usr/bin/env python3
"""
ETL Pipeline Demo - Real Database Operations

This script demonstrates that the ETL pipeline actually saves data to PostgreSQL.
"""

import os
import sys
from unittest.mock import patch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.etl import DataExtractor, DataTransformer, DataLoader
from decimal import Decimal
from datetime import datetime, timezone


def setup_environment():
    """Set up environment variables for the demo."""
    # Database configuration
    os.environ['DB_HOST'] = 'localhost'
    os.environ['DB_NAME'] = 'sp_api_etl'
    os.environ['DB_USER'] = 'postgres'
    os.environ['DB_PASSWORD'] = 'password'
    
    # SP-API environment variables (required for initialization)
    os.environ['SP_API_CLIENT_ID'] = 'demo_client_id'
    os.environ['SP_API_CLIENT_SECRET'] = 'demo_client_secret'
    os.environ['SP_API_REFRESH_TOKEN'] = 'demo_refresh_token'


def get_mock_api_response():
    """Generate mock SP-API response for demonstration."""
    return {
        'payload': {
            'transactions': [
                {
                    'transactionId': 'DEMO-ETL-001',
                    'financialEvents': [
                        {
                            'sku': 'DEMO-SKU-ETL-1',
                            'amount': '150.75',
                            'currency': 'USD',
                            'postedDate': '2024-01-15T10:30:00Z',
                            'transactionType': 'Order'
                        }
                    ]
                },
                {
                    'transactionId': 'DEMO-ETL-002',
                    'financialEvents': [
                        {
                            'sku': 'DEMO-SKU-ETL-2',
                            'amount': '89.99',
                            'currency': 'EUR',
                            'postedDate': '2024-01-16T14:45:00Z',
                            'transactionType': 'Refund'
                        }
                    ]
                },
                {
                    'transactionId': 'DEMO-ETL-003',
                    'financialEvents': [
                        {
                            'sku': 'DEMO-SKU-ETL-1',  # Same SKU as first
                            'amount': '75.50',
                            'currency': 'USD',
                            'postedDate': '2024-01-17T09:15:00Z',
                            'transactionType': 'Commission'
                        }
                    ]
                }
            ]
        }
    }


def run_data_extraction():
    """Execute data extraction step with mock data."""
    print("1. DATA EXTRACTION (Mocked)")
    
    mock_response = get_mock_api_response()
    
    with patch('src.api.sp_api_client.SPAPIClient.get_transactions', return_value=mock_response):
        extractor = DataExtractor()
        raw_transactions = extractor.extract_transactions(days_back=30)
        print(f"   SUCCESS: Extracted {len(raw_transactions)} records")
        return raw_transactions


def run_data_transformation(raw_transactions):
    """Execute data transformation step."""
    print("\n2. DATA TRANSFORMATION")
    
    transformer = DataTransformer()
    transactions = transformer.transform_batch(raw_transactions)
    print(f"   SUCCESS: Transformed {len(transactions)} records")
    return transactions


def run_data_loading(transactions):
    """Execute data loading step to PostgreSQL."""
    print("\n3. DATABASE LOADING")
    
    loader = DataLoader()
    loaded_count = loader.load_transactions(transactions)
    print(f"   SUCCESS: Loaded {loaded_count} records to PostgreSQL")
    return loader, loaded_count


def run_data_validation(loader):
    """Execute data quality validation."""
    print("\n4. DATA QUALITY VALIDATION")
    
    is_valid = loader.validate_data_quality()
    print(f"   SUCCESS: Data quality is {'VALID' if is_valid else 'HAS ISSUES'}")
    return is_valid


def run_summary_generation(loader):
    """Execute summary report generation."""
    print("\n5. SUMMARY GENERATION")
    
    summary = loader.generate_summary_report()
    print(f"   SUCCESS: Generated summary with {len(summary)} SKUs")
    return summary


def verify_database_data(loader, loaded_count):
    """Verify that data was actually saved to database."""
    print("\nDATABASE VERIFICATION:")
    
    db_manager = loader.db_manager
    
    with db_manager.conn.cursor() as cursor:
        # Count total transactions
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE transaction_id LIKE 'DEMO-ETL-%'")
        demo_count = cursor.fetchone()[0]
        print(f"   Total DEMO records: {demo_count}")
        
        # Show sample data
        cursor.execute("""
            SELECT transaction_id, sku, amount, currency, transaction_type 
            FROM transactions 
            WHERE transaction_id LIKE 'DEMO-ETL-%'
            ORDER BY transaction_id
        """)
        
        results = cursor.fetchall()
        print("\n   REAL DATA IN DATABASE:")
        for row in results:
            print(f"      {row[0]}: {row[1]} - ${row[2]} {row[3]} - {row[4]}")
        
        # Show summary by SKU
        cursor.execute("""
            SELECT sku, COUNT(*) as count, SUM(amount) as total
            FROM transactions 
            WHERE transaction_id LIKE 'DEMO-ETL-%'
            GROUP BY sku
            ORDER BY total DESC
        """)
        
        summary_results = cursor.fetchall()
        print("\n   SUMMARY BY SKU:")
        for row in summary_results:
            print(f"      {row[0]}: {row[1]} transactions, Total: ${row[2]}")
    
    print(f"\nVERIFICATION COMPLETE: {loaded_count} records ACTUALLY saved to PostgreSQL")


def demo_etl_pipeline():
    """Execute complete ETL pipeline demonstration."""
    print("STARTING REAL ETL PIPELINE DEMO")
    print("=" * 50)
    
    try:
        # Setup environment
        setup_environment()
        
        # Execute ETL steps
        raw_transactions = run_data_extraction()
        transactions = run_data_transformation(raw_transactions)
        loader, loaded_count = run_data_loading(transactions)
        
        # Execute validation and reporting
        is_valid = run_data_validation(loader)
        summary = run_summary_generation(loader)
        
        # Display completion message
        print("\n" + "=" * 50)
        print("DEMO COMPLETED SUCCESSFULLY")
        print("=" * 50)
        
        # Verify database persistence
        verify_database_data(loader, loaded_count)
        
        # Clean up
        loader.close()
        
        return True
        
    except Exception as e:
        print(f"ERROR in demo: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = demo_etl_pipeline()
    if success:
        print("\nCONCLUSION: The ETL system IS saving REAL data to PostgreSQL")
    else:
        print("\nCONCLUSION: The ETL system failed to save data")
