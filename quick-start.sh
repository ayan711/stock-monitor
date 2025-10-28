#!/bin/bash

# Day 1 Quick Start Script
# This script helps you set up and test the project

set -e  # Exit on error

echo "🚀 Stock Market App - Day 1 Setup"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_step() {
    echo -e "${BLUE}▶ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if Docker is running
print_step "Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi
print_success "Docker is installed"

if ! docker info &> /dev/null; then
    print_error "Docker is not running. Please start Docker."
    exit 1
fi
print_success "Docker is running"
echo ""

# Start Docker services
print_step "Starting Docker services (Redis, PostgreSQL)..."
docker-compose up -d
sleep 5
print_success "Docker services started"
echo ""

# Test Docker services
print_step "Testing Docker services..."

# Test Redis
if docker exec stock-market-redis redis-cli ping | grep -q "PONG"; then
    print_success "Redis is running and responding"
else
    print_error "Redis is not responding"
fi

# Test PostgreSQL
if docker exec stock-market-postgres pg_isready -U admin &> /dev/null; then
    print_success "PostgreSQL is running and ready"
else
    print_error "PostgreSQL is not ready"
fi
echo ""

# Backend setup
print_step "Setting up backend..."
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_step "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

print_step "Activating virtual environment..."
source venv/bin/activate

print_step "Installing backend dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
print_success "Backend dependencies installed"

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    print_step "Creating .env file..."
    cp .env.example .env
    print_success ".env file created"
fi

cd ..
echo ""

# Frontend setup
print_step "Setting up frontend..."
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    print_step "Installing frontend dependencies..."
    npm install --silent
    print_success "Frontend dependencies installed"
else
    print_success "Frontend dependencies already installed"
fi

cd ..
echo ""

# Final summary
echo "=================================="
echo "📋 Setup Summary"
echo "=================================="
echo ""
echo "✅ Docker services are running:"
echo "   - Redis: localhost:6379"
echo "   - PostgreSQL: localhost:5432"
echo ""
echo "✅ Backend is ready:"
echo "   Run: cd backend && source venv/bin/activate && uvicorn src.main:app --reload"
echo "   URL: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""
echo "✅ Frontend is ready:"
echo "   Run: cd frontend && npm start"
echo "   URL: http://localhost:3001"
echo ""
echo "🧪 Test the setup:"
echo "   curl http://localhost:8000"
echo "   curl http://localhost:8000/health"
echo ""
echo "📚 Next steps:"
echo "   1. Start backend: cd backend && source venv/bin/activate && uvicorn src.main:app --reload"
echo "   2. Start frontend: cd frontend && npm start"
echo "   3. Open http://localhost:8000/docs to see API documentation"
echo ""
echo "🎉 Day 1 setup complete!"
echo ""

