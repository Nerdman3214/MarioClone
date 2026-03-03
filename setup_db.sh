#!/bin/bash
# Database Setup Script for Grocery Store API

echo "🛒 Grocery Store Database Setup"
echo "================================"
echo ""

# Database configuration
DB_NAME="postgres"
DB_HOST="localhost"
DB_PORT="5432"
DB_USER="${POSTGRES_USER:-postgres}"

echo "Database: $DB_NAME"
echo "Host: $DB_HOST:$DB_PORT"
echo "User: $DB_USER"
echo ""

# Check if PostgreSQL is running
if ! pg_isready -h $DB_HOST -p $DB_PORT > /dev/null 2>&1; then
    echo "❌ Error: PostgreSQL is not running on $DB_HOST:$DB_PORT"
    echo "Please start PostgreSQL and try again."
    exit 1
fi

echo "✓ PostgreSQL is running"
echo ""

# Run schema
echo "📝 Creating database schema..."
if psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f schema.sql; then
    echo "✓ Schema created successfully"
else
    echo "❌ Error creating schema"
    exit 1
fi

echo ""

# Load sample data
echo "📦 Loading sample data..."
if psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f sample_data.sql; then
    echo "✓ Sample data loaded successfully"
else
    echo "❌ Error loading sample data"
    exit 1
fi

echo ""
echo "✅ Database setup complete!"
echo ""
echo "You can now start the API with:"
echo "  uvicorn main:app --reload"
echo ""
