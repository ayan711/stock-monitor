# Stock Market Application

Real-time stock market data application with live price updates.

## Project Structure

```
stock-market-app/
├── backend/              # Python FastAPI backend
│   ├── src/
│   │   ├── main.py      # FastAPI application
│   │   ├── server/      # WebSocket server
│   │   ├── services/    # Business logic
│   │   ├── models/      # Database models
│   │   └── config/      # Configuration
│   └── requirements.txt
├── frontend/            # React TypeScript frontend
│   ├── src/
│   ├── package.json
│   └── tsconfig.json
├── docker-compose.yml   # Docker services
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose

### Day 1: Setup

#### 1. Start Docker Services

```bash
docker-compose up -d
```

This starts:

- Redis on port 6379
- PostgreSQL on port 5432

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run server
uvicorn src.main:app --reload
```

Backend will run on: http://localhost:8000
API Documentation: http://localhost:8000/docs

#### 3. Frontend Setup

```bash
cd frontend
npm install
npm start
```

Frontend will run on: http://localhost:3001

## API Endpoints

- `GET /` - API info
- `GET /health` - Health check
- `GET /api/status` - API status
- `GET /docs` - API documentation (Swagger)

## Development Progress

- [x] Day 1: Project Setup & Environment
- [ ] Day 2: Database Schema & Models
- [ ] Day 3: Basic API Endpoints
- [ ] Day 4: Redis Cache Integration
- [ ] Day 5: WebSocket Server Basics
- [ ] Day 6: Redis Pub/Sub Setup
- [ ] Day 7: Stock Data Service (Simulation)

## Testing Day 1 Setup

```bash
# Test Redis
redis-cli ping
# Should return: PONG

# Test PostgreSQL
psql -U admin -d stockmarket -h localhost
# Then type: \q to exit

# Test Backend
curl http://localhost:8000
curl http://localhost:8000/health
curl http://localhost:8000/api/status

# Test Frontend
open http://localhost:3001
```

## Next Steps

Continue with Day 2: Database Schema & Models
