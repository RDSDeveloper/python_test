# Amazon SP-API Transactions ETL

This project implements an ETL (Extract, Transform, Load) system to connect with Amazon Selling Partner API and retrieve financial transaction reports.

## 🎯 Features

- **Extract**: Connection with Amazon SP-API to retrieve financial transactions
- **Transform**: Data processing and SKU summary calculations
- **Load**: Storage in PostgreSQL with integrity validations
- **Error handling**: Expired tokens, throttling, empty responses
- **Validations**: Control of missing data and duplicates
- **Summaries**: Totals by SKU and aggregated metrics

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Amazon SP-API │───▶│   ETL Service   │───▶│   PostgreSQL    │
│                 │    │                 │    │                 │
│ • listTransactions│   │ • Extract      │    │ • Transactions  │
│ • Pagination    │    │ • Transform     │    │ • Summaries     │
│ • Rate Limits   │    │ • Load          │    │ • Validations   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Docker and Docker Compose
- Amazon SP-API Credentials:
  - `LWA_CLIENT_ID`
  - `LWA_CLIENT_SECRET` 
  - `LWA_REFRESH_TOKEN`
  - `AWS_ACCESS_KEY_ID`
  - `AWS_SECRET_ACCESS_KEY`
  - `ROLE_ARN` (optional)
  - `SP_API_REGION` (e.g., us-east-1)
  - `MARKETPLACE_ID`

## 🚀 Installation and Configuration

### 1. Clone the repository
```bash
git clone <repository-url>
cd amazon-sp-api-etl
```

### 2. Configure environment variables
```bash
cp env.example .env
```

Edit `.env` with your credentials:
```env
# Amazon SP-API Credentials
LWA_CLIENT_ID=your_lwa_client_id
LWA_CLIENT_SECRET=your_lwa_client_secret
LWA_REFRESH_TOKEN=your_lwa_refresh_token
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
ROLE_ARN=arn:aws:iam::account:role/role-name
SP_API_REGION=us-east-1
MARKETPLACE_ID=your_marketplace_id

# Database Configuration
POSTGRES_DB=sp_api_etl
POSTGRES_USER=etl_user
POSTGRES_PASSWORD=etl_password
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# Application Configuration
LOG_LEVEL=INFO
BATCH_SIZE=1000
MAX_RETRIES=3
```

### 3. Build and run with Docker
```bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# View logs
docker-compose logs -f app
```

## 🎮 Usage

### Run complete ETL
```bash
docker-compose exec app python main.py run-etl
```

### Extract transactions only
```bash
docker-compose exec app python main.py extract --posted-after 2024-01-01
```

### Load to database only
```bash
docker-compose exec app python main.py load
```

### Generate summaries
```bash
docker-compose exec app python main.py summarize
```

### Check status
```bash
docker-compose exec app python main.py status
```

## 📊 Database Structure

### `transactions` table
- `id`: Unique identifier
- `transaction_id`: Amazon transaction ID
- `sku`: Product SKU
- `amount`: Transaction amount
- `currency`: Currency
- `posted_date`: Posted date
- `transaction_type`: Transaction type
- `marketplace_id`: Marketplace ID
- `created_at`: Creation timestamp
- `updated_at`: Update timestamp

### `summaries` table
- `id`: Unique identifier
- `sku`: Product SKU
- `total_amount`: Total amount
- `transaction_count`: Number of transactions
- `last_updated`: Last update
- `period_start`: Period start
- `period_end`: Period end

## 🔧 Advanced Configuration

### Rate Limiting
The system respects Amazon SP-API limits:
- Rate: 0.5 requests/second
- Burst: 10 requests
- Exponential backoff in case of throttling (429)

### Error Handling
- **403 (Expired token)**: Automatic LWA token refresh
- **429 (Throttling)**: Exponential backoff with retries
- **500/503**: Retries with progressive delay
- **Empty responses**: Logging and continue with next page

### Validations
- **Duplicates**: Control by unique `transaction_id`
- **Missing data**: Required fields marked
- **Integrity**: Database constraints

## 🧪 Testing

```bash
# Run unit tests
docker-compose exec app python -m pytest tests/ -v

# Run integration tests
docker-compose exec app python -m pytest tests/integration/ -v

# Performance test
docker-compose exec app python -m pytest tests/test_performance.py -v
```

## 📝 Logs

Logs are stored in:
- **Application**: `logs/app.log`
- **Database**: `logs/postgres.log`
- **Docker**: `docker-compose logs -f`

## 🚨 Troubleshooting

### Authentication error
- Verify credentials in `.env`
- Confirm that the refresh token has not expired
- Verify AWS role permissions

### Database connection error
- Verify that PostgreSQL is running
- Confirm database credentials
- Check PostgreSQL logs

### Excessive rate limiting
- Adjust `BATCH_SIZE` in configuration
- Check throttling logs
- Consider smaller time windows

## 📈 Monitoring

### Available metrics
- Transactions processed per minute
- API response time
- Errors by type
- Memory and CPU usage

### Health checks
```bash
# Application status
curl http://localhost:8000/health

# Database status
docker-compose exec app python main.py db-health
```

## 🤝 Contributing

1. Fork the project
2. Create a branch for your feature (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is under the MIT License. See `LICENSE` for more details.

## 📞 Support

For technical support or questions:
- Create an issue on GitHub
- Contact the development team
- Review Amazon SP-API documentation

## 🔗 Useful Links

- [Amazon SP-API Documentation](https://developer-docs.amazon.com/sp-api/)
- [SP-API Finances API](https://developer-docs.amazon.com/sp-api/docs/finances-api-reference)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
