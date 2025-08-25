"""
Database package for ETL pipeline.

Contains PostgreSQL connection and data management logic.
"""

from .postgres_manager import PostgresManager

__all__ = ['PostgresManager']
