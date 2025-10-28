# Database Migration Guide

This guide explains how to run database migrations for the Stock Market Application.

## Prerequisites

1. **Docker and Docker Compose** installed on your system
2. **Python 3.13+** installed
3. **Virtual environment** activated (the `env` folder in the project root)

## Database Setup

### 1. Start PostgreSQL and Redis

Make sure Docker is running and start the containers:

```bash
cd "Stock Market Application"
docker-compose up -d
```

This will start:

- **PostgreSQL** on port `5432`
- **Redis** on port `6379`

Check if containers are running:

```bash
docker-compose ps
```

### 2. Stop Local PostgreSQL (If Installed)

If you have a local PostgreSQL installation running, it may conflict with the Docker container. Stop it:

**For Homebrew-installed PostgreSQL:**

```bash
brew services stop postgresql@15
# or
brew services stop postgresql
```

**Or kill the process directly:**

```bash
pkill -9 postgres
```

### 3. Verify Database Connection

Test the database connection:

```bash
docker exec stock-market-postgres psql -U admin -d stockmarket -c "SELECT current_user, current_database();"
```

Expected output:

```
 current_user | current_database
--------------+------------------
 admin        | stockmarket
```

## Running Migrations

### Initial Setup (First Time)

Navigate to the backend directory:

```bash
cd backend
```

Activate the virtual environment:

```bash
source ../env/bin/activate
```

### Option 1: Using the Migration Script

Run the automated migration script:

```bash
cd "Stock Market Application"
./quick-start.sh
```

### Option 2: Manual Migration Steps

#### Create Initial Migration (First Time Only)

Generate the initial database schema:

```bash
cd backend
source ../env/bin/activate

# Create the initial migration
alembic revision --autogenerate -m "Initial schema"
```

This will create a new migration file in `backend/alembic/versions/`.

#### Apply Migrations

Apply all pending migrations to the database:

```bash
alembic upgrade head
```

Expected output:

```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade -> head, Initial schema
```

#### Verify Tables Were Created

Check that tables were created:

```bash
docker exec stock-market-postgres psql -U admin -d stockmarket -c "\dt"
```

You should see tables like:

- `users`
- `stocks`
- `portfolios`
- `portfolio_positions`
- `stock_prices`
- `watchlists`
- `watchlist_items`

## Troubleshooting

### Error: "role 'admin' does not exist"

This means your local PostgreSQL is intercepting connections. Solution:

1. **Stop local PostgreSQL:**

   ```bash
   brew services stop postgresql@15
   # or
   pkill -9 postgres
   ```

2. **Verify Docker container is accessible:**

   ```bash
   docker ps --filter "name=postgres"
   ```

3. **Test connection:**
   ```bash
   docker exec stock-market-postgres psql -U admin -d stockmarket -c "SELECT current_user;"
   ```

### Error: "No module named 'psycopg2'"

The project uses `psycopg` (version 3) instead of `psycopg2`. Make sure you're using the correct connection string:

- **Database URL:** `postgresql+psycopg://admin:password@localhost:5432/stockmarket`
- **Not:** `postgresql://admin:password@localhost:5432/stockmarket`

The connection string is automatically updated in `database.py` and `alembic/env.py`.

### Error: "connection to server failed"

1. Ensure Docker containers are running:

   ```bash
   docker-compose ps
   ```

2. Restart containers if needed:

   ```bash
   docker-compose restart
   ```

3. Check container logs:
   ```bash
   docker logs stock-market-postgres
   ```

## Common Commands

### Alembic Commands

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply all pending migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# Show migration history
alembic history

# Show current database version
alembic current

# Generate SQL without applying (for review)
alembic upgrade head --sql
```

### Docker Commands

```bash
# Start containers
docker-compose up -d

# Stop containers
docker-compose down

# View logs
docker logs stock-market-postgres
docker logs stock-market-redis

# Access PostgreSQL shell
docker exec -it stock-market-postgres psql -U admin -d stockmarket

# Backup database
docker exec stock-market-postgres pg_dump -U admin stockmarket > backup.sql

# Restore database
docker exec -i stock-market-postgres psql -U admin stockmarket < backup.sql
```

## Database Structure

The application uses the following tables:

- **users** - User accounts and authentication
- **stocks** - Stock symbol metadata
- **portfolios** - User portfolios
- **portfolio_positions** - Stock positions in portfolios
- **stock_prices** - Historical stock price data
- **watchlists** - User watchlists
- **watchlist_items** - Stocks in watchlists

## Next Steps

After running migrations successfully:

1. **Seed initial data** (optional):

   ```bash
   python seed_data.py
   ```

2. **Start the application:**

   ```bash
   cd backend/src
   python main.py
   ```

3. **Access the API** at `http://localhost:8000`

## Additional Resources

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
