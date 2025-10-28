#!/bin/bash

# Run database migrations
# This script creates and applies the initial database schema

set -e

echo "🔄 Running database migrations..."
echo ""

# Create the initial revision
echo "📝 Creating initial migration..."
alembic revision --autogenerate -m "Initial schema: users, stocks, portfolios"

# Apply migrations
echo "🚀 Applying migrations to database..."
alembic upgrade head

echo ""
echo "✅ Database migrations complete!"
echo ""
echo "You can now:"
echo "  - Check the database: psql -U admin -d stockmarket"
echo "  - View tables: \dt"
echo "  - See your data: SELECT * FROM stocks LIMIT 5;"


