"""
PostgreSQL database manager for ETL operations.

Handles database connections, table creation, and data operations
for storing and querying transaction data.
"""

import os
import psycopg2
from typing import Dict, List, Optional, Any
from decimal import Decimal


class PostgresManager:
    """
    PostgreSQL database manager for ETL operations.
    
    Handles database connections, table creation, and data operations
    for storing and querying transaction data.
    
    Attributes:
        conn: PostgreSQL connection object
        host: Database host address
        database: Database name
        user: Database username
        password: Database password
    """
    
    def __init__(self) -> None:
        """Initialize database connection using environment variables."""
        self.conn = None
        self.host = os.getenv('DB_HOST', 'localhost')
        self.database = os.getenv('DB_NAME', 'sp_api_etl')
        self.user = os.getenv('DB_USER', 'postgres')
        self.password = os.getenv('DB_PASSWORD', 'password')
        
        try:
            self.conn = psycopg2.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            self.create_tables()
        except Exception as e:
            print(f"⚠️ Database connection failed: {e}")
            raise
    
    def create_tables(self) -> None:
        """Create required database tables if they don't exist."""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id SERIAL PRIMARY KEY,
                    transaction_id VARCHAR(255) UNIQUE,
                    sku VARCHAR(255),
                    amount DECIMAL(15,2),
                    currency VARCHAR(3),
                    posted_date TIMESTAMP,
                    transaction_type VARCHAR(100),
                    marketplace_id VARCHAR(50),
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS summaries (
                    id SERIAL PRIMARY KEY,
                    sku VARCHAR(255),
                    total_amount DECIMAL(15,2),
                    transaction_count INTEGER,
                    last_updated TIMESTAMP DEFAULT NOW()
                )
            """)
            
            self.conn.commit()
    
    def save_transaction(self, transaction_data: Dict[str, Any]) -> None:
        """
        Save transaction data to database.
        
        Args:
            transaction_data: Transaction data dictionary
        """
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO transactions 
                (transaction_id, sku, amount, currency, posted_date, transaction_type, marketplace_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (transaction_id) DO NOTHING
            """, (
                transaction_data['transaction_id'],
                transaction_data['sku'],
                transaction_data['amount'],
                transaction_data['currency'],
                transaction_data['posted_date'],
                transaction_data['transaction_type'],
                transaction_data['marketplace_id']
            ))
            self.conn.commit()
    
    def get_duplicates(self) -> List[Dict[str, Any]]:
        """
        Identify duplicate transaction IDs in database.
        
        Returns:
            List[Dict]: List of duplicate records with counts
        """
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT transaction_id, COUNT(*) as count
                FROM transactions
                GROUP BY transaction_id
                HAVING COUNT(*) > 1
            """)
            return [{"transaction_id": row[0], "count": row[1]} for row in cursor.fetchall()]
    
    def get_missing_data(self) -> List[Dict[str, Any]]:
        """
        Identify transactions with missing required data.
        
        Returns:
            List[Dict]: List of transactions with missing fields
        """
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT transaction_id
                FROM transactions
                WHERE sku IS NULL OR amount IS NULL OR posted_date IS NULL
            """)
            return [{"transaction_id": row[0]} for row in cursor.fetchall()]
    
    def generate_summary(self) -> List[Dict[str, Any]]:
        """
        Generate summary report by SKU.
        
        Returns:
            List[Dict]: Summary data with SKU, counts, and totals
        """
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    sku,
                    COUNT(*) as transaction_count,
                    SUM(amount) as total_amount
                FROM transactions
                GROUP BY sku
                ORDER BY total_amount DESC
            """)
            return [
                {
                    "sku": row[0],
                    "transaction_count": row[1],
                    "total_amount": row[2]
                }
                for row in cursor.fetchall()
            ]
    
    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
