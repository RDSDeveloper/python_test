-- Initialize SP-API ETL Database
-- This script runs automatically when PostgreSQL container starts

-- Create database if not exists (handled by environment)
-- CREATE DATABASE sp_api_etl;

-- Connect to the database
\c sp_api_etl;

-- Create transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(255) UNIQUE NOT NULL,
    sku VARCHAR(255) NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    posted_date TIMESTAMP NOT NULL,
    transaction_type VARCHAR(100) NOT NULL,
    marketplace_id VARCHAR(50) NOT NULL DEFAULT 'default',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create summaries table
CREATE TABLE IF NOT EXISTS summaries (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(255) NOT NULL,
    total_amount DECIMAL(15,2) NOT NULL,
    transaction_count INTEGER NOT NULL,
    last_updated TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_transactions_sku ON transactions(sku);
CREATE INDEX IF NOT EXISTS idx_transactions_posted_date ON transactions(posted_date);
CREATE INDEX IF NOT EXISTS idx_transactions_marketplace_id ON transactions(marketplace_id);

-- Insert sample data for testing (optional)
INSERT INTO transactions (transaction_id, sku, amount, currency, posted_date, transaction_type, marketplace_id) 
VALUES 
    ('TEST-001', 'SAMPLE-SKU-1', 100.50, 'USD', NOW() - INTERVAL '1 day', 'Order', 'ATVPDKIKX0DER'),
    ('TEST-002', 'SAMPLE-SKU-2', 75.25, 'USD', NOW() - INTERVAL '2 days', 'Refund', 'ATVPDKIKX0DER'),
    ('TEST-003', 'SAMPLE-SKU-1', 50.00, 'USD', NOW() - INTERVAL '3 days', 'Order', 'ATVPDKIKX0DER')
ON CONFLICT (transaction_id) DO NOTHING;

-- Create a view for easy summary access
CREATE OR REPLACE VIEW transaction_summary AS
SELECT 
    sku,
    COUNT(*) as transaction_count,
    SUM(amount) as total_amount,
    MIN(posted_date) as first_transaction,
    MAX(posted_date) as last_transaction
FROM transactions
GROUP BY sku
ORDER BY total_amount DESC;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
