# System Architecture - Real-Time Stock Market Application

## System Architecture Diagram

```mermaid
graph TB
    subgraph "External Data Sources"
        FX[Forex APIs]
        Crypto[Crypto APIs]
        Stock[Stock Market APIs]
        News[News APIs]
    end

    subgraph "Data Ingestion Layer"
        Ingestion[Data Ingestion Service]
        Normalizer[Data Normalizer]
        Validator[Data Validator]
        Queue_Ingest[Ingestion Queue]
    end

    subgraph "Message Broker - Pub/Sub System"
        Broker[Message Broker<br/>Redis Pub/Sub]
        Channel_AAPL[(AAPL Channel)]
        Channel_MSFT[(MSFT Channel)]
        Channel_GOOGL[(GOOGL Channel)]
        Channel_All[(All Stocks Channel)]
    end

    subgraph "Application Server Layer"
        WS_Server1[WebSocket Server 1]
        WS_Server2[WebSocket Server 2]
        WS_Server3[WebSocket Server 3]
        LB[Load Balancer<br/>with Sticky Sessions]
        Auth_Service[Authentication Service]
    end

    subgraph "Database & Cache Layer"
        Cache[(Redis Cache<br/>Latest Prices)]
        DB_Primary[(PostgreSQL Primary<br/>Writes)]
        DB_Replica1[(PostgreSQL Replica 1<br/>Reads)]
        DB_Replica2[(PostgreSQL Replica 2<br/>Reads)]
    end

    subgraph "Client Layer"
        Web_Browser1[Web Browser 1<br/>Safari/Chrome]
        Web_Browser2[Web Browser 2<br/>Chrome/Firefox]
        Mobile_App[Mobile App<br/>iOS/Android]
        Desktop_App[Desktop App<br/>Electron]
    end

    %% Data Flow
    FX --> Ingestion
    Crypto --> Ingestion
    Stock --> Ingestion
    News --> Ingestion

    Ingestion --> Normalizer
    Normalizer --> Validator
    Validator --> Queue_Ingest
    Queue_Ingest --> Broker

    Broker --> Channel_AAPL
    Broker --> Channel_MSFT
    Broker --> Channel_GOOGL
    Broker --> Channel_All

    Channel_AAPL --> WS_Server1
    Channel_MSFT --> WS_Server2
    Channel_GOOGL --> WS_Server3
    Channel_All --> WS_Server1
    Channel_All --> WS_Server2
    Channel_All --> WS_Server3

    LB --> WS_Server1
    LB --> WS_Server2
    LB --> WS_Server3

    WS_Server1 --> Auth_Service
    WS_Server2 --> Auth_Service
    WS_Server3 --> Auth_Service

    WS_Server1 --> Cache
    WS_Server2 --> Cache
    WS_Server3 --> Cache

    WS_Server1 --> DB_Primary
    WS_Server2 --> DB_Primary
    WS_Server3 --> DB_Primary

    DB_Primary --> DB_Replica1
    DB_Primary --> DB_Replica2

    WS_Server1 --> Web_Browser1
    WS_Server2 --> Web_Browser2
    WS_Server3 --> Mobile_App
    WS_Server3 --> Desktop_App

    style Ingestion fill:#e1f5e1
    style Broker fill:#e1e8f5
    style Cache fill:#f5e1f5
    style DB_Primary fill:#f5f5e1
    style LB fill:#f5e1e1
```

## Detailed Component Diagram

### Frontend Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        Dashboard[Dashboard View]
        Portfolio[Portfolio View]
        Details[Stock Details View]
        Search[Search & Filter]
    end

    subgraph "State Management Layer"
        Redux[Redux Store]
        StockState[(Stock State)]
        UserState[(User State)]
        UIState[(UI State)]
    end

    subgraph "WebSocket Layer"
        WS_Manager[WebSocket Manager]
        Connection[Connection Handler]
        Subscribe[Subscription Handler]
        Reconnect[Reconnection Logic]
    end

    subgraph "Data Processing"
        Updates[Real-time Updates]
        History[Historical Data]
        Cache_Client[Client-side Cache]
    end

    Dashboard --> Redux
    Portfolio --> Redux
    Details --> Redux
    Search --> Redux

    Redux --> StockState
    Redux --> UserState
    Redux --> UIState

    StockState --> WS_Manager
    WS_Manager --> Connection
    WS_Manager --> Subscribe
    WS_Manager --> Reconnect

    Connection --> Updates
    Updates --> Cache_Client
    History --> Cache_Client

    Cache_Client --> StockState
```

### Backend Service Architecture

```mermaid
graph TB
    subgraph "WebSocket Handler Service"
        WS_Handler[WebSocket Handler]
        Conn_Manager[Connection Manager]
        Sub_Manager[Subscription Manager]
        Auth_Middleware[Auth Middleware]
        Rate_Limiter[Rate Limiter]
    end

    subgraph "Market Data Service"
        Market_Service[Market Data Service]
        Price_Aggregator[Price Aggregator]
        Data_Transformer[Data Transformer]
        Throttler[Update Throttler]
    end

    subgraph "User Service"
        User_Service[User Service]
        Portfolio_Service[Portfolio Service]
        Watchlist_Service[Watchlist Service]
    end

    subgraph "Cache Service"
        Cache_Service[Cache Service]
        Price_Cache[Price Cache]
        User_Cache[User Cache]
        Session_Cache[Session Cache]
    end

    subgraph "Database Service"
        DB_Service[Database Service]
        Repo_Stock[Stock Repository]
        Repo_User[User Repository]
        Repo_History[History Repository]
    end

    WS_Handler --> Conn_Manager
    WS_Handler --> Sub_Manager
    WS_Handler --> Auth_Middleware
    WS_Handler --> Rate_Limiter

    WS_Handler --> Market_Service
    Market_Service --> Price_Aggregator
    Market_Service --> Data_Transformer
    Market_Service --> Throttler

    WS_Handler --> User_Service
    User_Service --> Portfolio_Service
    User_Service --> Watchlist_Service

    Market_Service --> Cache_Service
    Cache_Service --> Price_Cache
    Cache_Service --> User_Cache
    Cache_Service --> Session_Cache

    User_Service --> DB_Service
    DB_Service --> Repo_Stock
    DB_Service --> Repo_User
    DB_Service --> Repo_History
```

## Data Flow Diagrams

### Real-Time Update Flow

```mermaid
sequenceDiagram
    autonumber
    participant Source as Data Source
    participant Broker as Message Broker
    participant Cache as Redis Cache
    participant Server as WebSocket Server
    participant Client as Web Client
    participant DB as Database

    Source->>Broker: Publish price update<br/>{"symbol": "AAPL", "price": 150.50}

    Broker->>Cache: Store latest price
    Cache-->>Broker: Acknowledged

    Broker->>Server: Notify update available

    Note over Server: Find all subscribers for AAPL

    Server->>Server: Query subscription list
    Server->>Client: Send update to client 1
    Server->>Client: Send update to client 2
    Server->>Client: Send update to client 3

    Note over Client: Update UI with new price

    Server->>DB: Persist historical data<br/>(async operation)
    DB-->>Server: Data persisted
```

### Client Subscription Flow

```mermaid
sequenceDiagram
    autonumber
    participant User as User
    participant Client as Web Client
    participant Server as WebSocket Server
    participant Auth as Auth Service
    participant Broker as Message Broker
    participant Cache as Redis Cache

    User->>Client: Opens app
    Client->>Server: Establish WebSocket connection

    Server->>Client: Send connection confirmation
    Client->>Auth: Request authentication token
    Auth-->>Client: Return JWT token

    Client->>Server: Send authentication<br/>{"token": "jwt_token"}
    Server->>Auth: Validate token
    Auth-->>Server: User authenticated<br/>userId: 123

    User->>Client: Selects stock "AAPL"
    Client->>Server: Subscribe request<br/>{"action": "subscribe", "symbol": "AAPL"}

    Server->>Server: Add subscription<br/>user_123 -> "AAPL"

    Server->>Cache: Get latest price for AAPL
    Cache-->>Server: Current price: $150.50

    Server->>Client: Send current price<br/>{"symbol": "AAPL", "price": 150.50}

    Broker->>Server: New price update
    Server->>Client: Send real-time update<br/>{"symbol": "AAPL", "price": 150.75}

    Client->>Client: Update UI with new price
```

### Connection Management Flow

```mermaid
stateDiagram-v2
    [*] --> Connecting

    Connecting --> Connected: WebSocket Established
    Connecting --> Disconnected: Connection Failed

    Connected --> Subscribed: User Subscribes
    Subscribed --> Listening: Ready to Receive

    Listening --> Updating: Price Update Received
    Updating --> Listening: UI Updated

    Listening --> Unsubscribed: User Unsubscribes
    Unsubscribed --> Listening: Return to Listening

    Connected --> Disconnected: Network Error
    Listening --> Disconnected: Network Error

    Disconnected --> Reconnecting: Auto-Reconnect
    Reconnecting --> Connected: Reconnection Success
    Reconnecting --> Disconnected: Reconnection Failed

    Disconnected --> [*]: User Closes App
```

## Technology Decision Matrix

### Backend Communication Protocol

| Protocol                     | Pros                                            | Cons                         | Use Case                             |
| ---------------------------- | ----------------------------------------------- | ---------------------------- | ------------------------------------ |
| **WebSocket**                | Full duplex, low latency, persistent connection | Higher server resources      | Primary choice for real-time updates |
| **Server-Sent Events (SSE)** | Simpler, built-in reconnection                  | Unidirectional only          | Fallback for simple clients          |
| **HTTP Polling**             | Simple to implement                             | High latency, high bandwidth | Not recommended                      |

### Message Broker Comparison

| Broker            | Pros                    | Cons                   | Best For               |
| ----------------- | ----------------------- | ---------------------- | ---------------------- |
| **Redis Pub/Sub** | Fast, simple, in-memory | No message persistence | High-performance needs |
| **RabbitMQ**      | Feature-rich, reliable  | More complex           | Enterprise needs       |
| **Apache Kafka**  | Very high throughput    | Complex setup          | Big data scenarios     |

### Database Considerations

```mermaid
graph TB
    subgraph "Database Design"
        TSDB[Time-Series Database<br/>TimescaleDB]
        Postgres[PostgreSQL<br/>Relational Data]
        Redis_DB[(Redis<br/>Caching & Sessions)]
    end

    TSDB --> Stock_Prices[(Stock Prices<br/>1-minute OHLC bars)]
    Postgres --> Users[(User Data)]
    Postgres --> Portfolios[(Portfolios)]
    Postgres --> Watchlists[(Watchlists)]
    Redis_DB --> Latest_Prices[(Latest Prices)]
    Redis_DB --> Sessions[(User Sessions)]
```

## Performance Metrics

### Target Performance

- **Latency**: < 100ms from data source to client
- **Throughput**: 10,000+ updates per second
- **Concurrent Connections**: 10,000+ simultaneous users
- **Update Frequency**: 1 update per second per stock
- **Message Size**: < 1KB per update
- **Reconnection Time**: < 500ms

### Monitoring Dashboard

```mermaid
graph LR
    subgraph "Metrics Collection"
        Prometheus[Prometheus<br/>Metrics Server]
        Grafana[Grafana<br/>Visualization]
    end

    subgraph "Key Metrics"
        Latency[Latency<br/>P50, P95, P99]
        Throughput[Throughput<br/>Updates/sec]
        Connections[Active<br/>Connections]
        Errors[Error<br/>Rate]
        CPU[CPU & Memory<br/>Usage]
    end

    Prometheus --> Grafana
    Grafana --> Latency
    Grafana --> Throughput
    Grafana --> Connections
    Grafana --> Errors
    Grafana --> CPU
```

## Security Architecture

```mermaid
graph TB
    subgraph "Security Layers"
        HTTPS[HTTPS/WSS<br/>Encrypted Transport]
        JWT[JWT Tokens<br/>Authentication]
        RateLimit[Rate Limiting<br/>DDoS Protection]
        Validation[Input Validation<br/>Sanitization]
        CORS[CORS Policy<br/>Origin Control]
    end

    Client --> HTTPS
    HTTPS --> JWT
    JWT --> RateLimit
    RateLimit --> Validation
    Validation --> CORS
    CORS --> Backend

    subgraph "Security Features"
        AuthN[Authentication<br/>Verify Identity]
        AuthZ[Authorization<br/>Check Permissions]
        Encryption[Data Encryption<br/>At Rest & In Transit]
        Audit[Audit Logging<br/>Track Actions]
    end

    JWT --> AuthN
    AuthN --> AuthZ
    AuthZ --> Encryption
    Encryption --> Audit
```

## Conclusion

This architecture provides:

1. **Real-time Updates**: WebSocket-based bidirectional communication
2. **Scalability**: Horizontal scaling with load balancing
3. **Reliability**: Message queue decoupling and automatic reconnection
4. **Performance**: Redis caching and optimized data flow
5. **Security**: Multi-layer security with authentication and rate limiting
6. **Monitoring**: Comprehensive metrics and observability

The system is designed to handle high-volume, low-latency stock market data distribution while maintaining security and user experience.
