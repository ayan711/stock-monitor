# Database Entity Relationship Diagram

## ER Diagram

```mermaid
erDiagram
    USERS ||--o{ WATCHLISTS : "owns"
    USERS ||--o{ PORTFOLIOS : "owns"

    STOCKS ||--o{ STOCK_PRICES : "has"
    STOCKS ||--o{ WATCHLIST_ITEMS : "included_in"
    STOCKS ||--o{ PORTFOLIO_POSITIONS : "held_in"

    WATCHLISTS ||--o{ WATCHLIST_ITEMS : "contains"
    PORTFOLIOS ||--o{ PORTFOLIO_POSITIONS : "contains"

    USERS {
        int id PK
        string email UK "unique, indexed"
        string username UK "unique, indexed"
        string password_hash
        boolean is_active
        boolean is_admin
        datetime created_at
        datetime updated_at
    }

    STOCKS {
        string symbol PK "10 chars, indexed"
        string name "255 chars"
        string sector "100 chars"
        string industry "100 chars"
        string exchange "50 chars"
        string currency "10 chars, default USD"
        datetime created_at
    }

    STOCK_PRICES {
        int id PK
        string symbol FK "references stocks.symbol, indexed"
        decimal price "10,2 precision"
        bigint volume
        decimal high "10,2 precision"
        decimal low "10,2 precision"
        decimal open "10,2 precision"
        decimal close "10,2 precision"
        decimal change "10,2 precision, default 0"
        decimal change_percent "5,2 precision, default 0"
        datetime timestamp "indexed"
    }

    WATCHLISTS {
        int id PK
        int user_id FK "references users.id, indexed"
        string name "100 chars, default 'My Watchlist'"
        datetime created_at
        datetime updated_at
    }

    WATCHLIST_ITEMS {
        int id PK
        int watchlist_id FK "references watchlists.id, indexed"
        string symbol FK "references stocks.symbol, indexed"
        datetime added_at
    }

    PORTFOLIOS {
        int id PK
        int user_id FK "references users.id, indexed"
        string name "100 chars, default 'My Portfolio'"
        datetime created_at
        datetime updated_at
    }

    PORTFOLIO_POSITIONS {
        int id PK
        int portfolio_id FK "references portfolios.id, indexed"
        string symbol FK "references stocks.symbol, indexed"
        decimal quantity "10,2 precision, default 0"
        decimal average_cost "10,2 precision"
        datetime purchase_date
        string notes "500 chars"
    }
```

## Entity Descriptions

### USERS

**Purpose**: Store user accounts and authentication

- Primary Key: `id` (auto-increment)
- Unique Fields: `email`, `username`
- Indexes: `email`, `username`
- Contains user profile information and authentication credentials

**Relationships**:

- One-to-Many with WATCHLISTS
- One-to-Many with PORTFOLIOS

---

### STOCKS

**Purpose**: Store stock symbol information

- Primary Key: `symbol` (string, max 10 characters)
- Contains basic stock information (name, sector, industry, exchange)
- Reference data for the application

**Relationships**:

- One-to-Many with STOCK_PRICES
- One-to-Many with WATCHLIST_ITEMS
- One-to-Many with PORTFOLIO_POSITIONS

---

### STOCK_PRICES

**Purpose**: Historical and current stock price data

- Primary Key: `id` (auto-increment)
- Foreign Key: `symbol` → STOCKS.symbol
- Contains OHLC (Open, High, Low, Close) data
- Tracks price changes over time
- Indexed on `symbol` and `timestamp` for fast queries

**Key Fields**:

- `price`: Current/last known price
- `volume`: Trading volume
- `change`: Price change amount
- `change_percent`: Percentage change
- `timestamp`: When the price was recorded

---

### WATCHLISTS

**Purpose**: User's curated list of stocks to monitor

- Primary Key: `id` (auto-increment)
- Foreign Key: `user_id` → USERS.id
- Can have multiple watchlists per user
- Default name: "My Watchlist"

**Relationships**:

- Many-to-One with USERS
- One-to-Many with WATCHLIST_ITEMS

---

### WATCHLIST_ITEMS

**Purpose**: Junction table linking stocks to watchlists

- Primary Key: `id` (auto-increment)
- Foreign Keys: `watchlist_id` → WATCHLISTS.id, `symbol` → STOCKS.symbol
- Tracks when stock was added to watchlist

**Cardinality**: Many-to-Many relationship between WATCHLISTS and STOCKS

---

### PORTFOLIOS

**Purpose**: User's investment portfolios

- Primary Key: `id` (auto-increment)
- Foreign Key: `user_id` → USERS.id
- Can have multiple portfolios per user
- Default name: "My Portfolio"

**Relationships**:

- Many-to-One with USERS
- One-to-Many with PORTFOLIO_POSITIONS

---

### PORTFOLIO_POSITIONS

**Purpose**: Individual stock holdings in a portfolio

- Primary Key: `id` (auto-increment)
- Foreign Keys: `portfolio_id` → PORTFOLIOS.id, `symbol` → STOCKS.symbol
- Tracks ownership details (quantity, purchase price, etc.)

**Key Fields**:

- `quantity`: Number of shares
- `average_cost`: Average purchase price per share
- `purchase_date`: When the position was added
- `notes`: Optional notes about the position

**Cardinality**: Many-to-Many relationship between PORTFOLIOS and STOCKS

---

## Relationship Summary

```
USERS
 ├── (1:N) WATCHLISTS
 │       └── (1:N) WATCHLIST_ITEMS
 │                └── (N:1) STOCKS
 │
 ├── (1:N) PORTFOLIOS
 │       └── (1:N) PORTFOLIO_POSITIONS
 │                └── (N:1) STOCKS
 │
STOCKS
 └── (1:N) STOCK_PRICES
```

## Table Statistics

### Estimated Row Counts

- **USERS**: 100 - 10,000 users (initial)
- **STOCKS**: 50 - 5,000 listed stocks
- **STOCK_PRICES**: Millions (1-minute intervals for active stocks)
- **WATCHLISTS**: 100 - 1,000 watchlists
- **WATCHLIST_ITEMS**: 500 - 10,000 items
- **PORTFOLIOS**: 50 - 500 portfolios
- **PORTFOLIO_POSITIONS**: 1,000 - 20,000 positions

### Indexes

**Primary Indexes**:

- USERS: `id`, `email`, `username`
- STOCKS: `symbol`
- STOCK_PRICES: `id`, `symbol`, `timestamp`
- WATCHLISTS: `id`, `user_id`
- WATCHLIST_ITEMS: `id`, `watchlist_id`, `symbol`
- PORTFOLIOS: `id`, `user_id`
- PORTFOLIO_POSITIONS: `id`, `portfolio_id`, `symbol`

## Common Queries

### 1. Get user's watchlist

```sql
SELECT s.symbol, s.name, wi.added_at
FROM watchlist_items wi
JOIN stocks s ON wi.symbol = s.symbol
WHERE wi.watchlist_id = :watchlist_id;
```

### 2. Get user's portfolio value

```sql
SELECT
    pp.symbol,
    s.name,
    pp.quantity,
    pp.average_cost,
    (SELECT price FROM stock_prices WHERE symbol = pp.symbol ORDER BY timestamp DESC LIMIT 1) as current_price
FROM portfolio_positions pp
JOIN stocks s ON pp.symbol = s.symbol
WHERE pp.portfolio_id = :portfolio_id;
```

### 3. Get latest prices for user's watchlist

```sql
SELECT
    w.symbol,
    sp.price,
    sp.change,
    sp.timestamp
FROM watchlist_items w
JOIN (
    SELECT DISTINCT ON (symbol) *
    FROM stock_prices
    WHERE symbol IN (
        SELECT symbol FROM watchlist_items WHERE watchlist_id = :watchlist_id
    )
    ORDER BY symbol, timestamp DESC
) sp ON w.symbol = sp.symbol
WHERE w.watchlist_id = :watchlist_id;
```

### 4. Get stock price history

```sql
SELECT symbol, price, volume, timestamp
FROM stock_prices
WHERE symbol = :symbol
ORDER BY timestamp DESC
LIMIT 100;
```

## Data Types

### Numeric Types

- `DECIMAL(10, 2)`: Prices (e.g., 150.50)
- `DECIMAL(5, 2)`: Percentages (e.g., 5.75%)
- `BIGINT`: Large numbers like trading volume

### String Types

- `VARCHAR(10)`: Stock symbols (e.g., AAPL, MSFT)
- `VARCHAR(100)`: Names, sectors
- `VARCHAR(255)`: Full names, emails
- `VARCHAR(500)`: Notes, descriptions

### DateTime Types

- `TIMESTAMP WITH TIME ZONE`: All timestamps
- Auto-managed: `created_at`, `updated_at`, `purchase_date`, `added_at`

## Constraints and Business Rules

1. **Symbol Uniqueness**: Each stock symbol must be unique
2. **Email Uniqueness**: Each user email must be unique
3. **Username Uniqueness**: Each username must be unique
4. **Cascade Deletes**: Deleting a stock removes all related prices, watchlist items, and portfolio positions
5. **Price Integrity**: Stock prices must reference valid stock symbols
6. **User Ownership**: Watchlists and portfolios must belong to a valid user

## Optimization Considerations

### Indexes

- All foreign keys are indexed
- Frequently queried columns are indexed
- Composite indexes may be added later if needed

### Partitioning (Future)

- STOCK_PRICES table can be partitioned by timestamp or symbol
- Helps with query performance for large datasets

### Archiving (Future)

- Old STOCK_PRICES data can be archived to separate tables
- Keeps the main table fast while preserving history
