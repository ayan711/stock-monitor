# Day 1: Environment Setup - Complete Guide

## ✅ Objectives

- Set up complete development environment
- Both backend and frontend running
- Docker services operational
- Git repository initialized

---

## Step 1: Initialize Git Repository

```bash
git init
git add .
git commit -m "Day 1: Initial project setup - FastAPI backend and React frontend structure"
```

---

## Step 2: Start Docker Services

```bash
# Start Redis and PostgreSQL
docker-compose up -d

# Verify containers are running
docker ps

# Should see:
# - stock-market-redis
# - stock-market-postgres
```

### Test Docker Services

```bash
# Test Redis
docker exec stock-market-redis redis-cli ping
# Expected output: PONG

# Test PostgreSQL
docker exec stock-market-postgres psql -U admin -d stockmarket -c "SELECT version();"
# Should display PostgreSQL version
```

---

## Step 3: Backend Setup

```bash
cd backend

# Create Python virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Start the server
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Verify Backend

```bash
# In another terminal, test the API
curl http://localhost:8000
curl http://localhost:8000/health
curl http://localhost:8000/api/status

# Open browser to see interactive API docs
open http://localhost:8000/docs
```

Expected responses:

```json
// GET /
{
  "message": "Stock Market API",
  "status": "running",
  "version": "1.0.0"
}

// GET /health
{
  "status": "healthy",
  "service": "stock-market-api"
}
```

---

## Step 4: Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### Verify Frontend

- Browser should automatically open to http://localhost:3001
- Should see a basic React app running

---

## Step 5: Project Structure Verification

Verify the project structure is complete:

```bash
tree -L 3
```

Should show:

```
.
├── backend/
│   ├── src/
│   │   ├── main.py
│   │   ├── server/
│   │   ├── services/
│   │   ├── models/
│   │   └── config/
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── docker-compose.yml
└── README.md
```

---

## Step 6: Day 1 Testing Checklist

### ✅ Backend Tests

```bash
# Test 1: API is responding
curl http://localhost:8000
# Should return JSON

# Test 2: Health check
curl http://localhost:8000/health
# Should return {"status": "healthy"}

# Test 3: API documentation
curl http://localhost:8000/docs
# Should return HTML

# Test 4: FastAPI auto-reload works
# Edit src/main.py, save
# Server should automatically reload
# See "Reloading..." in terminal
```

### ✅ Docker Tests

```bash
# Test 1: Redis connection
redis-cli -h localhost -p 6379 ping
# Should return: PONG

# Test 2: PostgreSQL connection
psql -h localhost -U admin -d stockmarket -c "SELECT 1;"
# Should return: 1

# Test 3: Containers health
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
# All containers should show as "healthy"
```

### ✅ Frontend Tests

```bash
# Browser should show React app
# No console errors
# Hot reload works (edit App.tsx, see changes)
```

### ✅ Git Tests

```bash
# Check git status
git status

# View commit history
git log

# Check .gitignore is working
git status
# Should NOT show __pycache__, node_modules, etc.
```

---

## Troubleshooting

### Issue: Docker containers won't start

```bash
# Check Docker is running
docker info

# Remove old containers
docker-compose down

# Rebuild and start
docker-compose up -d --build

# Check logs
docker-compose logs
```

### Issue: Backend won't start

```bash
# Check Python version
python --version
# Should be 3.11+

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check for port conflicts
lsof -i :8000
# Kill process if needed
kill -9 <PID>
```

### Issue: Frontend won't start

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version
# Should be 18+
```

### Issue: Port already in use

```bash
# Find process using port
lsof -i :8000  # Backend
lsof -i :3001  # Frontend
lsof -i :6379  # Redis
lsof -i :5432  # PostgreSQL

# Kill process
kill -9 <PID>
```

---

## Day 1 Success Criteria

- ✅ Docker containers running (Redis, PostgreSQL)
- ✅ Backend responding at http://localhost:8000
- ✅ API documentation accessible at http://localhost:8000/docs
- ✅ Frontend loading at http://localhost:3001
- ✅ No errors in terminal or browser console
- ✅ Git repository initialized
- ✅ Project structure complete

---

## Next Steps: Day 2

Tomorrow you'll:

- Design database schema
- Create SQLAlchemy models
- Set up database migrations
- Seed initial data

Prepare by reading:

- SQLAlchemy documentation: https://docs.sqlalchemy.org/
- Alembic documentation: https://alembic.sqlalchemy.org/

---

## Daily Commit

```bash
git add .
git commit -m "Day 1 Complete: Environment setup successful

- Backend FastAPI server running
- Frontend React app running
- Docker services (Redis, PostgreSQL) operational
- All health checks passing
- Ready for Day 2: Database Schema"
```
