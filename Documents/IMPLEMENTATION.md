# Implementation Guide - Real-Time Stock Market App

## Quick Start Implementation

### 1. Basic Project Structure

```
stock-market-app/
├── backend/
│   ├── src/
│   │   ├── server/
│   │   │   ├── websocket.py        # WebSocket server
│   │   │   ├── message_broker.py   # Redis Pub/Sub
│   │   │   └── connection_manager.py # Connection management
│   │   ├── services/
│   │   │   ├── stock_service.py    # Stock data service
│   │   │   └── user_service.py     # User management
│   │   ├── models/
│   │   │   ├── stock.py
│   │   │   └── user.py
│   │   ├── config/
│   │   │   ├── database.py
│   │   │   └── redis.py
│   │   └── main.py                 # FastAPI app
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── StockCard.jsx
│   │   │   └── StockChart.jsx
│   │   ├── hooks/
│   │   │   └── useWebSocket.js
│   │   ├── store/
│   │   │   └── stockSlice.js
│   │   └── App.jsx
│   └── package.json
│
└── docker/
    ├── Dockerfile
    └── docker-compose.yml
```

## Key Implementation Details

### Backend: WebSocket Server (Python with FastAPI)

#### 1. FastAPI Application with WebSocket Support

```python
# backend/src/main.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
from src.server.connection_manager import ConnectionManager
from src.server.message_broker import MessageBroker
from src.services.stock_service import StockDataService

app = FastAPI(title="Stock Market API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
connection_manager = ConnectionManager()
message_broker = MessageBroker()
stock_service = StockDataService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    await message_broker.initialize()
    stock_service.start()

    # Start listening to broker messages
    asyncio.create_task(listen_to_broker())

    yield

    # Shutdown
    stock_service.stop()
    await message_broker.close()

app.router.lifespan_context = lifespan

async def listen_to_broker():
    """Listen to message broker and broadcast to clients"""
    async for symbol, data in message_broker.subscribe():
        await connection_manager.broadcast_to_subscribers(symbol, data)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await connection_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await handle_message(websocket, data)
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)

async def handle_message(websocket: WebSocket, data: str):
    """Handle incoming WebSocket messages"""
    import json
    message = json.loads(data)

    message_type = message.get("type")

    if message_type == "subscribe":
        symbol = message.get("symbol")
        await connection_manager.subscribe(websocket, symbol)

    elif message_type == "unsubscribe":
        symbol = message.get("symbol")
        await connection_manager.unsubscribe(websocket, symbol)

    elif message_type == "pong":
        # Respond to heartbeat
        pass

    else:
        await websocket.send_json({
            "type": "error",
            "message": "Unknown message type"
        })

@app.get("/")
def root():
    return {"message": "Stock Market API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

#### 2. Connection Manager

```python
# backend/src/server/connection_manager.py
from fastapi import WebSocket
from typing import Dict, Set
import json

class ConnectionManager:
    """Manages WebSocket connections and subscriptions"""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.subscriptions: Dict[str, Set[str]] = {}  # symbol -> Set[client_id]
        self.latest_prices: Dict[str, dict] = {}  # symbol -> latest price data

    async def connect(self, websocket: WebSocket):
        """Connect a new WebSocket client"""
        await websocket.accept()
        client_id = id(websocket)
        self.active_connections[str(client_id)] = websocket

        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "message": "Welcome to Stock Market Live Feed",
            "client_id": str(client_id)
        })
        websocket.client_id = str(client_id)

    def disconnect(self, websocket: WebSocket):
        """Disconnect a WebSocket client"""
        client_id = getattr(websocket, 'client_id', None)
        if client_id:
            # Remove from all subscriptions
            for symbol, subscribers in self.subscriptions.items():
                subscribers.discard(client_id)
            self.active_connections.pop(client_id, None)

    async def subscribe(self, websocket: WebSocket, symbol: str):
        """Subscribe client to a stock symbol"""
        client_id = getattr(websocket, 'client_id', None)
        if not client_id:
            await websocket.send_json({
                "type": "error",
                "message": "Not connected"
            })
            return

        # Add subscription
        if symbol not in self.subscriptions:
            self.subscriptions[symbol] = set()
        self.subscriptions[symbol].add(client_id)

        # Send confirmation
        await websocket.send_json({
            "type": "subscribed",
            "symbol": symbol
        })

        # Send latest price if available
        if symbol in self.latest_prices:
            await websocket.send_json({
                "type": "price_update",
                "symbol": symbol,
                "data": self.latest_prices[symbol]
            })

    async def unsubscribe(self, websocket: WebSocket, symbol: str):
        """Unsubscribe client from a stock symbol"""
        client_id = getattr(websocket, 'client_id', None)
        if not client_id:
            return

        if symbol in self.subscriptions:
            self.subscriptions[symbol].discard(client_id)

        await websocket.send_json({
            "type": "unsubscribed",
            "symbol": symbol
        })

    async def broadcast_to_subscribers(self, symbol: str, data: dict):
        """Broadcast price update to all subscribed clients"""
        # Store latest price
        self.latest_prices[symbol] = data

        # Get subscribers
        subscribers = self.subscriptions.get(symbol, set())

        # Broadcast message
        message = {
            "type": "price_update",
            "symbol": symbol,
            "data": data
        }
        message_json = json.dumps(message)

        # Send to all subscribers
        for client_id in list(subscribers):
            ws = self.active_connections.get(client_id)
            if ws:
                try:
                    await ws.send_text(message_json)
                except Exception as e:
                    print(f"Error sending to client {client_id}: {e}")
                    # Remove failed connection
                    self.disconnect(ws)
```

#### 3. Message Broker (Redis Pub/Sub)

```python
# backend/src/server/message_broker.py
import redis.asyncio as aioredis
import json
from typing import AsyncIterator

class MessageBroker:
    """Redis Pub/Sub message broker"""

    def __init__(self):
        self.publisher = None
        self.subscriber = None
        self.cache = None

    async def initialize(self):
        """Initialize Redis connections"""
        self.publisher = aioredis.from_url("redis://localhost:6379")
        self.subscriber = aioredis.from_url("redis://localhost:6379")
        self.cache = aioredis.from_url("redis://localhost:6379")

        # Subscribe to stock channels
        pubsub = self.subscriber.pubsub()
        await pubsub.psubscribe("stock:*")
        print("Message broker initialized")

    async def publish(self, symbol: str, data: dict):
        """Publish data to a channel"""
        channel = f"stock:{symbol}"
        await self.publisher.publish(channel, json.dumps(data))

        # Cache the latest price
        await self.cache.setex(
            f"{symbol}:latest",
            60,  # 1 minute TTL
            json.dumps(data)
        )

    async def subscribe(self) -> AsyncIterator[tuple]:
        """Subscribe to all stock channels and yield messages"""
        pubsub = self.subscriber.pubsub()
        await pubsub.psubscribe("stock:*")

        async for message in pubsub.listen():
            if message["type"] == "pmessage":
                channel = message["channel"].decode()
                symbol = channel.split(":")[1]
                data = json.loads(message["data"])
                yield symbol, data

    async def get_cached_price(self, symbol: str) -> dict:
        """Get cached price for a symbol"""
        data = await self.cache.get(f"{symbol}:latest")
        if data:
            return json.loads(data)
        return None

    async def close(self):
        """Close Redis connections"""
        if self.publisher:
            await self.publisher.aclose()
        if self.subscriber:
            await self.subscriber.aclose()
        if self.cache:
            await self.cache.aclose()
```

#### 4. Stock Data Service

```python
# backend/src/services/stock_service.py
import asyncio
import random
from datetime import datetime
from typing import Set
from src.server.message_broker import MessageBroker

class StockDataService:
    """Fetches and publishes stock market data"""

    def __init__(self):
        self.api_key = None
        self.base_url = None
        self.update_interval = 1.0  # 1 second
        self.symbols: Set[str] = set()
        self.last_prices = {}
        self._running = False
        self._task = None
        self.broker = MessageBroker()

    def add_symbol(self, symbol: str):
        """Add a symbol to track"""
        self.symbols.add(symbol)

    def remove_symbol(self, symbol: str):
        """Remove a symbol from tracking"""
        self.symbols.discard(symbol)

    def start(self):
        """Start the data service"""
        self._running = True
        self._task = asyncio.create_task(self._update_loop())
        print("Stock data service started")

    def stop(self):
        """Stop the data service"""
        self._running = False
        if self._task:
            self._task.cancel()

    async def _update_loop(self):
        """Main update loop"""
        while self._running:
            await self.update_prices()
            await asyncio.sleep(self.update_interval)

    async def update_prices(self):
        """Update all tracked symbols"""
        tasks = [self.fetch_price(symbol) for symbol in self.symbols]
        await asyncio.gather(*tasks, return_exceptions=True)

    async def fetch_price(self, symbol: str):
        """Fetch price for a symbol and publish"""
        try:
            # In production, call real API here
            # async with httpx.AsyncClient() as client:
            #     response = await client.get(
            #         f"{self.base_url}?symbol={symbol}&apikey={self.api_key}"
            #     )
            #     return response.json()

            # For demo: simulate price data
            price_data = self.simulate_price(symbol)

            # Publish to message broker
            from src.server import message_broker
            await message_broker.publish(symbol, price_data)

            return price_data
        except Exception as error:
            print(f"Error fetching price for {symbol}: {error}")
            return None

    def simulate_price(self, symbol: str) -> dict:
        """Simulate realistic stock price movement"""
        base_prices = {
            "AAPL": 150,
            "MSFT": 380,
            "GOOGL": 140,
            "AMZN": 180,
            "META": 320,
        }

        base_price = base_prices.get(symbol, 100)
        change = (random.random() - 0.5) * 2  # -1 to +1
        current_price = base_price + change

        previous_price = self.last_prices.get(symbol, base_price)
        price_change = current_price - previous_price
        percent_change = (price_change / previous_price) * 100

        data = {
            "symbol": symbol,
            "price": round(current_price, 2),
            "change": round(price_change, 2),
            "percentChange": round(percent_change, 2),
            "timestamp": datetime.utcnow().isoformat(),
            "volume": random.randint(100000, 1000000),
        }

        self.last_prices[symbol] = current_price
        return data
```

### Frontend: React WebSocket Client

#### 1. WebSocket Hook

```javascript
// frontend/src/hooks/useWebSocket.js
import { useEffect, useRef, useState, useCallback } from "react";

export function useWebSocket(url) {
  const [isConnected, setIsConnected] = useState(false);
  const [stocks, setStocks] = useState({});
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const subscriptionsRef = useRef(new Set());

  const connect = useCallback(() => {
    wsRef.current = new WebSocket(url);

    wsRef.current.onopen = () => {
      console.log("WebSocket connected");
      setIsConnected(true);

      // Resubscribe to all previous subscriptions
      subscriptionsRef.current.forEach((symbol) => {
        subscribe(symbol);
      });
    };

    wsRef.current.onmessage = (event) => {
      const data = JSON.parse(event.data);

      switch (data.type) {
        case "price_update":
          setStocks((prev) => ({
            ...prev,
            [data.symbol]: data.data,
          }));
          break;

        case "ping":
          wsRef.current.send(JSON.stringify({ type: "pong" }));
          break;

        case "error":
          console.error("WebSocket error:", data.message);
          break;

        default:
          console.log("Unknown message type:", data.type);
      }
    };

    wsRef.current.onclose = () => {
      console.log("WebSocket disconnected");
      setIsConnected(false);

      // Attempt to reconnect after 1 second
      reconnectTimeoutRef.current = setTimeout(() => {
        connect();
      }, 1000);
    };

    wsRef.current.onerror = (error) => {
      console.error("WebSocket error:", error);
    };
  }, [url]);

  const subscribe = useCallback((symbol) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({
          type: "subscribe",
          symbol: symbol,
        })
      );

      subscriptionsRef.current.add(symbol);
    }
  }, []);

  const unsubscribe = useCallback((symbol) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({
          type: "unsubscribe",
          symbol: symbol,
        })
      );

      subscriptionsRef.current.delete(symbol);
    }
  }, []);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connect]);

  return {
    isConnected,
    stocks,
    subscribe,
    unsubscribe,
  };
}
```

#### 2. Stock Card Component

```jsx
// frontend/src/components/StockCard.jsx
import React from "react";

export function StockCard({ symbol, data }) {
  if (!data) {
    return (
      <div className="stock-card loading">
        <h3>{symbol}</h3>
        <div>Loading...</div>
      </div>
    );
  }

  const { price, change, percentChange } = data;
  const isPositive = change >= 0;

  return (
    <div className="stock-card">
      <div className="stock-header">
        <h3>{symbol}</h3>
        <span className="timestamp">{formatTime(data.timestamp)}</span>
      </div>

      <div className="stock-price">
        <span className="price">${price.toFixed(2)}</span>
      </div>

      <div className={`stock-change ${isPositive ? "positive" : "negative"}`}>
        <span className="change">
          {isPositive ? "+" : ""}
          {change.toFixed(2)}
        </span>
        <span className="percent-change">
          ({isPositive ? "+" : ""}
          {percentChange.toFixed(2)}%)
        </span>
      </div>

      <div className="stock-volume">
        <span>Volume: {formatVolume(data.volume)}</span>
      </div>
    </div>
  );
}

function formatTime(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleTimeString();
}

function formatVolume(volume) {
  if (volume >= 1000000) {
    return `${(volume / 1000000).toFixed(2)}M`;
  }
  if (volume >= 1000) {
    return `${(volume / 1000).toFixed(2)}K`;
  }
  return volume.toString();
}
```

#### 3. Dashboard Component

```jsx
// frontend/src/components/Dashboard.jsx
import React, { useState } from "react";
import { useWebSocket } from "../hooks/useWebSocket";
import { StockCard } from "./StockCard";

export function Dashboard() {
  const [watchlist, setWatchlist] = useState(["AAPL", "MSFT", "GOOGL"]);
  const { isConnected, stocks, subscribe, unsubscribe } = useWebSocket(
    "ws://localhost:3000/ws"
  );

  React.useEffect(() => {
    watchlist.forEach((symbol) => {
      subscribe(symbol);
    });

    return () => {
      watchlist.forEach((symbol) => {
        unsubscribe(symbol);
      });
    };
  }, [watchlist, subscribe, unsubscribe]);

  const addStock = (symbol) => {
    if (!watchlist.includes(symbol)) {
      setWatchlist([...watchlist, symbol.toUpperCase()]);
      subscribe(symbol.toUpperCase());
    }
  };

  const removeStock = (symbol) => {
    setWatchlist(watchlist.filter((s) => s !== symbol));
    unsubscribe(symbol);
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Stock Market Live</h1>
        <div
          className={`connection-status ${
            isConnected ? "connected" : "disconnected"
          }`}
        >
          {isConnected ? "● Connected" : "○ Disconnected"}
        </div>
      </header>

      <div className="stock-grid">
        {watchlist.map((symbol) => (
          <div key={symbol} className="stock-card-wrapper">
            <StockCard symbol={symbol} data={stocks[symbol]} />
            <button className="remove-btn" onClick={() => removeStock(symbol)}>
              Remove
            </button>
          </div>
        ))}
      </div>

      <div className="add-stock">
        <input
          type="text"
          placeholder="Enter stock symbol"
          onKeyPress={(e) => {
            if (e.key === "Enter") {
              addStock(e.target.value);
              e.target.value = "";
            }
          }}
        />
      </div>
    </div>
  );
}
```

## Docker Setup

```yaml
# docker-compose.yml
version: "3.8"

services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: stockmarket
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      REDIS_URL: redis://redis:6379
      DATABASE_URL: postgresql://admin:password@postgres:5432/stockmarket
    depends_on:
      - redis
      - postgres
    volumes:
      - ./backend:/app
    command: uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ./frontend
    ports:
      - "3001:3001"
    environment:
      REACT_APP_WS_URL: ws://localhost:8000
    depends_on:
      - backend

volumes:
  redis_data:
  postgres_data:
```

## Quick Start Commands

```bash
# Python Backend Setup
# Install Python dependencies
cd backend && pip install -r requirements.txt

# Start Redis and PostgreSQL with Docker
docker-compose up -d redis postgres

# Start backend server
cd backend && uvicorn src.main:app --reload

# Frontend Setup (new terminal)
cd frontend && npm install
npm start

# Access application at http://localhost:3001
```

## Python Requirements

Create `backend/requirements.txt`:

```txt
fastapi==0.104.0
uvicorn[standard]==0.24.0
websockets==12.0
redis==5.0.1
aioredis==2.0.1
pydantic==2.5.0
sqlalchemy==2.0.23
asyncpg==0.29.0
httpx==0.25.2
pandas==2.1.3
numpy==1.26.2
APScheduler==3.10.4
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
```

This implementation provides a solid foundation for a real-time stock market application with scalable architecture and modern web technologies.
