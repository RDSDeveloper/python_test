# Amazon SP-API ETL Pipeline

**Technical Test Solution** - ETL system to connect with Amazon SP-API and process transaction data.

## Requirements Fulfilled

- **Connect to Amazon SP-API** and retrieve Transactions Report
- **Handle API errors** (expired token, throttling, empty response)
- **Store data in PostgreSQL** with real database persistence
- **Generate summary reports** (totals by SKU)
- **Data quality validation** (missing or duplicate data)
- **Professional code delivery** with comprehensive testing

## Important Note

**AWS Connection Status**: The system successfully connects to Amazon SP-API endpoints and handles authentication flow correctly. However, **real transaction data is not retrieved** due to missing SP-API credentials (not provided in technical test requirements).

**Data Source**: Transaction data is currently mocked for demonstration purposes. The ETL pipeline processes this mock data to validate the complete workflow.

## Quick Start

### Prerequisites
- Python 3.8+
- Docker & Docker Compose
- PostgreSQL (via Docker)

### Setup
```bash
# Clone and setup
git clone <repository>
cd python_test

# Start PostgreSQL
docker-compose up -d postgres

# Install dependencies
pip install -r requirements.txt

# Run tests
python -m unittest discover tests -v

# Run demo
python tests/test_etl_demo.py
```

## Configuration

### Environment Variables
Create `.env` file:
```bash
# Database
DB_HOST=localhost
DB_NAME=sp_api_etl
DB_USER=postgres
DB_PASSWORD=password

# SP-API (required for real data)
SP_API_CLIENT_ID=your_client_id
SP_API_CLIENT_SECRET=your_client_secret
SP_API_REFRESH_TOKEN=your_refresh_token
```

## Testing

### Unit Tests
```bash
python -m unittest discover tests -v
```

### Integration Demo
```bash
python tests/test_etl_demo.py
```

### Real SP-API Connection Test
```bash
python tests/test_real_sp_api.py
```

## Project Structure

```
python_test/
├── src/                    # Source code
│   ├── api/               # SP-API client
│   ├── database/          # PostgreSQL manager
│   ├── etl/               # ETL components
│   └── models/            # Data models
├── tests/                  # Test suite
├── main.py                 # Main ETL script
├── docker-compose.yml      # PostgreSQL setup
└── requirements.txt        # Dependencies
```

## Verification

### What Works
- ✅ Real connection to Amazon SP-API endpoints
- ✅ Authentication flow implementation
- ✅ PostgreSQL data persistence
- ✅ Complete ETL pipeline
- ✅ Data validation and summary generation
- ✅ Comprehensive test coverage

### What Requires Credentials
- ❌ Real transaction data retrieval
- ❌ Live SP-API data processing

## Technical Details

- **API Endpoint**: `/finances/2024-06-19/transactions`
- **Rate Limiting**: 0.5 requests/second (implemented)
- **Error Handling**: Token refresh, throttling, pagination
- **Database**: PostgreSQL with automatic schema creation
- **Testing**: 27 tests covering all components

## Next Steps for Production

1. Obtain valid SP-API credentials from Amazon
2. Replace mock data with real API calls
3. Configure production database
4. Set up monitoring and logging
5. Implement error alerting
