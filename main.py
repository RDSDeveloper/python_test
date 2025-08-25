#!/usr/bin/env python3
"""
Amazon SP-API ETL Pipeline - Main Entry Point

Orchestrates the complete ETL process including extraction,
transformation, loading, validation, and reporting.

This module provides the main execution flow for the ETL pipeline.
"""

from typing import Dict, Any
from src.etl import DataExtractor, DataTransformer, DataLoader


class ETLPipeline:
    """
    Main ETL pipeline orchestrator.
    
    Coordinates the complete ETL process including extraction,
    transformation, loading, validation, and reporting.
    
    Attributes:
        extractor: Data extraction component
        transformer: Data transformation component
        loader: Data loading component
    """
    
    def __init__(self) -> None:
        """Initialize ETL pipeline with all components."""
        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.loader = DataLoader()
    
    def run(self, days_back: int = 30, 
            marketplace_id: str = None,
            transaction_status: str = None) -> Dict[str, Any]:
        """
        Execute complete ETL pipeline.
        
        Args:
            days_back: Number of days to process
            marketplace_id: Optional marketplace identifier
            transaction_status: Optional transaction status filter
            
        Returns:
            Dict: Pipeline execution results and summary
        """
        print("🚀 Starting ETL Pipeline Process")
        print("=" * 40)
        
        try:
            # Extract
            raw_transactions = self.extractor.extract_transactions(
                days_back, marketplace_id, transaction_status
            )
            if not raw_transactions:
                print("❌ No transactions to process")
                return {}
            
            # Transform
            print("🔄 Transforming transactions...")
            transactions = self.transformer.transform_batch(raw_transactions)
            
            if not transactions:
                print("❌ No valid transactions after transformation")
                return {}
            
            # Load
            loaded_count = self.loader.load_transactions(transactions)
            
            # Validate
            is_valid = self.loader.validate_data_quality()
            
            # Generate Summary
            summary = self.loader.generate_summary_report()
            
            print("\n" + "=" * 40)
            if is_valid:
                print("✅ ETL Process Completed Successfully")
            else:
                print("⚠️ ETL Process Completed with Validation Issues")
            
            print(f"📈 Processed {loaded_count} transactions")
            
            return {
                'transactions_processed': loaded_count,
                'data_quality_valid': is_valid,
                'summary': summary
            }
            
        except Exception as e:
            print(f"❌ ETL Pipeline failed: {e}")
            return {}
        
        finally:
            # Always close database connection
            self.loader.close()


def main() -> int:
    """
    Main execution function.
    
    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    try:
        etl = ETLPipeline()
        result = etl.run(days_back=30)  # Last 30 days
        
        if result:
            print(f"\n🎉 ETL Pipeline completed successfully!")
            print(f"📊 Processed {result.get('transactions_processed', 0)} transactions")
            return 0
        else:
            print("\n❌ ETL Pipeline failed")
            return 1
            
    except Exception as e:
        print(f"\n❌ ETL Pipeline error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
