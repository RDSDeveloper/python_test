# TODO Checklist - Amazon SP-API ETL

## 🎯 **Core Requirements Checklist**

### **1. Authentication & SP-API Client** ✅
- [x] Create LWA token refresh service
- [x] Implement AWS SigV4 signing for SP-API requests
- [x] Create SP-API HTTP client with proper headers
- [x] Handle role assumption if ROLE_ARN is provided
- [x] Test authentication flow end-to-end

### **2. SP-API Finances Integration**
- [ ] Implement `listTransactions` endpoint call
- [ ] Handle required parameters: `postedAfter`, `postedBefore`, `marketplaceId`
- [ ] Implement pagination with `nextToken`
- [ ] Parse SP-API response format
- [ ] Handle empty responses gracefully

### **3. Error Handling & Rate Limiting**
- [ ] Implement 403 (expired token) handling with auto-refresh
- [ ] Implement 429 (throttling) with exponential backoff
- [ ] Add retry logic for 500/503 errors
- [ ] Respect SP-API rate limits (0.5 req/sec, burst 10)
- [ ] Log all errors with context

### **4. Database Models & Schema**
- [ ] Create SQLAlchemy models for `transactions` table
- [ ] Create SQLAlchemy models for `summaries` table
- [ ] Create SQLAlchemy models for `audit_log` table
- [ ] Implement database connection and session management
- [ ] Add proper indexes and constraints

### **5. ETL Services**
- [ ] **Extract Service**: Fetch transactions from SP-API
- [ ] **Transform Service**: Process and validate transaction data
- [ ] **Load Service**: Insert/update transactions in PostgreSQL
- [ ] **Validation Service**: Check for duplicates and missing data
- [ ] **Summary Service**: Calculate totals by SKU

### **6. Data Processing**
- [ ] Parse transaction data from SP-API response
- [ ] Extract essential fields: transaction_id, sku, amount, posted_date
- [ ] Handle different transaction types (orders, refunds, fees)
- [ ] Validate data integrity before storage
- [ ] Implement deduplication logic

### **7. CLI Interface**
- [ ] Create main CLI entry point with Typer
- [ ] Implement `run-etl` command (full pipeline)
- [ ] Implement `extract` command (SP-API only)
- [ ] Implement `load` command (database only)
- [ ] Implement `summarize` command (generate summaries)
- [ ] Add command line arguments for dates and marketplace

### **8. Configuration & Environment**
- [ ] Load environment variables properly
- [ ] Validate required configuration on startup
- [ ] Add configuration validation for API credentials
- [ ] Handle missing or invalid configuration gracefully

### **9. Logging & Monitoring**
- [ ] Set up structured logging with structlog
- [ ] Log ETL progress and statistics
- [ ] Log errors with full context
- [ ] Add basic metrics (transactions processed, errors count)

### **10. Testing (Minimum Required)**
- [ ] 1 performance test for public function (as per rules)
- [ ] Unit tests for core services (without database)
- [ ] Mock SP-API responses for testing
- [ ] Test error handling scenarios

## 🚀 **Implementation Order**

1. **Start with**: Configuration and database models
2. **Then**: Authentication and SP-API client
3. **Next**: Basic ETL services (extract, transform, load)
4. **Finally**: CLI interface and error handling
5. **Last**: Testing and validation

## ✅ **Definition of Done**

Each item is considered **DONE** when:
- [ ] Code is implemented and functional
- [ ] No obvious bugs or errors
- [ ] Follows project coding standards
- [ ] Can be executed via CLI or imported as module
- [ ] Handles basic error cases gracefully

## 🎯 **Success Criteria**

The project is **BASICALLY COMPLETE** when:
- [ ] `python main.py run-etl` executes successfully
- [ ] Connects to real Amazon SP-API and gets transactions
- [ ] Stores data in PostgreSQL without duplicate errors
- [ ] Generates SKU summaries correctly
- [ ] Handles at least one error scenario (token refresh or throttling)

---

**Note**: This TODO will be deleted once all items are completed.
