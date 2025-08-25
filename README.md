# Amazon SP-API ETL Pipeline

**Technical Test Solution** - ETL system to connect with Amazon SP-API and process transaction data.

**Repository**: [https://github.com/RDSDeveloper/python_test](https://github.com/RDSDeveloper/python_test)

## Requirements Fulfilled

- **Connect to Amazon SP-API** and retrieve Transactions Report
- **Handle API errors** (expired token, throttling, empty response)
- **Store data in PostgreSQL** with real database persistence
- **Generate summary reports** (totals by SKU)
- **Data quality validation** (missing or duplicate data)
- **Professional code delivery** with comprehensive testing

## Quick Start

### Prerequisites
- Python 3.8+
- Docker & Docker Compose

### Setup
```bash
# Start PostgreSQL
docker compose up -d postgres

# Run tests
python -m unittest discover tests -v
```

## Important Note

**AWS Connection Status**: The system successfully connects to Amazon SP-API endpoints and handles authentication flow correctly. However, **real transaction data is not retrieved** due to missing SP-API credentials (not provided in technical test requirements).

**Data Source**: Transaction data is currently mocked for demonstration purposes. The ETL pipeline processes this mock data to validate the complete workflow.

## Technical Details

- **API Endpoint**: `/finances/2024-06-19/transactions`
- **Rate Limiting**: 0.5 requests/second (implemented)
- **Error Handling**: Token refresh, throttling, pagination
- **Database**: PostgreSQL with automatic schema creation
- **Testing**: 27 tests covering all components
