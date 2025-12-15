# Distributed Tracing System

A complete distributed tracing system using OpenTelemetry, Jaeger, and Grafana Tempo. This project demonstrates how to instrument microservices for observability and trace requests across multiple services.

## 🏗️ Architecture

```
Microservices → OpenTelemetry Collector → Jaeger/Tempo → Analysis (Grafana)
```

### Components

1. **Microservices** (3 services):
   - **Order Service** (Port 8001): Handles order creation and management
   - **Payment Service** (Port 8002): Processes payments
   - **User Service** (Port 8003): Manages user information

2. **OpenTelemetry Collector**: Receives traces from microservices and forwards them to backends

3. **Jaeger**: Distributed tracing backend with UI (Port 16686)

4. **Grafana Tempo**: Alternative tracing backend (Port 3200)

5. **Grafana**: Visualization dashboard (Port 3000)

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **curl** (for testing)
- **jq** (optional, for pretty JSON output)

### Check Your Installation

```bash
# Check Docker version
docker --version

# Check Docker Compose version
docker compose version

# Check if curl is installed
curl --version
```

## 🚀 Quick Start Guide

### Step 1: Clone or Navigate to the Project

```bash
cd /home/champ/site/folder-12
```

### Step 2: Start All Services

Start all services using Docker Compose:

```bash
docker compose up -d
```

This command will:
- Build the microservices Docker images
- Start all containers (Jaeger, Tempo, Grafana, Collector, and 3 microservices)
- Set up networking between services

**Note**: The first time you run this, it may take a few minutes to download Docker images.

### Step 3: Verify Services Are Running

Check that all containers are running:

```bash
docker compose ps
```

You should see 7 containers running:
- jaeger
- tempo
- otel-collector
- grafana
- order-service
- payment-service
- user-service

### Step 4: Test the Services

Wait about 30 seconds for all services to start, then test them:

```bash
# Make the test script executable
chmod +x test_services.sh

# Run the test script
./test_services.sh
```

Or test manually:

```bash
# Test User Service
curl http://localhost:8003/health

# Test Payment Service
curl http://localhost:8002/health

# Test Order Service
curl http://localhost:8001/health

# Create an order (this generates traces)
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["laptop", "mouse"],
    "total_amount": 1299.99
  }'
```

### Step 5: View Traces

#### Option 1: Jaeger UI

1. Open your browser and go to: **http://localhost:16686**
2. Select `order-service` from the "Service" dropdown
3. Click "Find Traces"
4. You should see traces showing the complete request flow:
   - Order creation
   - User validation
   - Payment processing

#### Option 2: Grafana

1. Open your browser and go to: **http://localhost:3000**
2. Navigate to **Explore** (compass icon in the left sidebar)
3. Select **Tempo** as the data source
4. Use the query builder to search for traces

## 📖 Understanding the System

### How Distributed Tracing Works

1. **Request Initiation**: When a request comes to the Order Service, OpenTelemetry creates a trace (a unique trace ID)

2. **Span Creation**: Each operation creates a "span":
   - `create_order` span in Order Service
   - `validate_user` span when calling User Service
   - `process_payment` span when calling Payment Service
   - `get_user` span in User Service
   - `process_payment` span in Payment Service

3. **Context Propagation**: The trace ID and span context are automatically propagated through HTTP headers between services

4. **Collection**: All spans are sent to the OpenTelemetry Collector via OTLP (OpenTelemetry Protocol)

5. **Storage**: The Collector forwards traces to both Jaeger and Tempo

6. **Visualization**: You can view the complete trace in Jaeger UI or Grafana

### Trace Flow Example

When you create an order:

```
Order Service (create_order)
  ├── User Service (get_user)
  │     └── database_lookup
  └── Payment Service (process_payment)
        ├── validate_payment_details
        ├── check_balance
        └── process_transaction
```

## 🔧 Configuration

### OpenTelemetry Collector

The collector configuration is in `otel-collector/otel-collector-config.yaml`. It:
- Receives traces via OTLP (gRPC and HTTP)
- Processes and batches traces
- Exports to Jaeger and Tempo

### Service Configuration

Each microservice is configured via environment variables:
- `OTEL_EXPORTER_OTLP_ENDPOINT`: Where to send traces (default: http://otel-collector:4317)
- `OTEL_SERVICE_NAME`: Service name for identification in traces

### Tempo Configuration

Tempo configuration is in `tempo/tempo.yaml`. It receives traces via OTLP and stores them locally.

## 🧪 Testing Scenarios

### Scenario 1: Successful Order

```bash
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["product1", "product2"],
    "total_amount": 50.00
  }'
```

### Scenario 2: Invalid User

```bash
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "invalid_user",
    "items": ["product1"],
    "total_amount": 25.00
  }'
```

This will show an error trace in Jaeger.

### Scenario 3: Multiple Orders

Create multiple orders to see multiple traces:

```bash
for i in {1..5}; do
  curl -X POST http://localhost:8001/orders \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": \"user_$((i % 3 + 1))\",
      \"items\": [\"item$i\"],
      \"total_amount\": $((i * 10))
    }"
  echo ""
done
```

## 📊 Viewing Traces in Jaeger

### Finding Traces

1. **By Service**: Select a service from the dropdown (e.g., `order-service`)
2. **By Operation**: Filter by operation name (e.g., `create_order`)
3. **By Tags**: Search using tags like `user_id=user_1`
4. **By Time Range**: Adjust the time range selector

### Understanding Trace Details

- **Timeline View**: Shows spans horizontally with their duration
- **Span Details**: Click a span to see:
  - Operation name
  - Duration
  - Tags/Attributes
  - Logs
  - Process information

### Trace Timeline

The timeline shows:
- **Total Duration**: How long the entire request took
- **Service Breakdown**: Time spent in each service
- **Span Hierarchy**: Parent-child relationships between spans

## 🛠️ Troubleshooting

### Services Not Starting

```bash
# Check container logs
docker compose logs order-service
docker compose logs payment-service
docker compose logs user-service
docker compose logs otel-collector

# Restart a specific service
docker compose restart order-service
```

### No Traces Appearing

1. **Check Collector Logs**:
   ```bash
   docker compose logs otel-collector
   ```

2. **Verify Collector is Running**:
   ```bash
   docker compose ps otel-collector
   ```

3. **Check Service Endpoints**:
   ```bash
   curl http://localhost:8001/health
   curl http://localhost:8002/health
   curl http://localhost:8003/health
   ```

4. **Generate New Traces**: Make some API calls to generate traces

### Port Already in Use

If you get port conflicts:

1. Stop existing containers:
   ```bash
   docker compose down
   ```

2. Check what's using the port:
   ```bash
   # For Linux
   sudo lsof -i :8001
   
   # Or use netstat
   netstat -tulpn | grep 8001
   ```

3. Modify ports in `docker-compose.yml` if needed

### Docker Build Issues

If Docker images fail to build:

```bash
# Rebuild without cache
docker compose build --no-cache

# Rebuild specific service
docker compose build order-service
```

## 📁 Project Structure

```
.
├── docker-compose.yml          # Main orchestration file
├── README.md                   # This file
├── test_services.sh            # Test script
├── .gitignore                  # Git ignore file
│
├── otel-collector/
│   └── otel-collector-config.yaml  # Collector configuration
│
├── tempo/
│   └── tempo.yaml              # Tempo configuration
│
├── grafana/
│   └── provisioning/
│       └── datasources/
│           └── datasource.yml  # Grafana data sources
│
├── order-service/
│   ├── app.py                  # Order service application
│   ├── requirements.txt        # Python dependencies
│   └── Dockerfile              # Docker image definition
│
├── payment-service/
│   ├── app.py                  # Payment service application
│   ├── requirements.txt        # Python dependencies
│   └── Dockerfile              # Docker image definition
│
└── user-service/
    ├── app.py                  # User service application
    ├── requirements.txt        # Python dependencies
    └── Dockerfile              # Docker image definition
```

## 🔍 Key Concepts

### OpenTelemetry

- **Trace**: A complete request flow across services
- **Span**: A single operation within a trace
- **Context Propagation**: Passing trace context between services
- **OTLP**: OpenTelemetry Protocol for sending telemetry data

### Jaeger

- **All-in-One**: Single container with UI, collector, and storage
- **Trace Search**: Find traces by service, operation, tags, or time
- **Trace Visualization**: See the complete request flow

### Grafana Tempo

- **Object Storage**: Stores traces efficiently
- **Grafana Integration**: View traces directly in Grafana
- **High Performance**: Designed for scale

## 🎓 Learning Resources

- **OpenTelemetry**: https://opentelemetry.io/docs/
- **Jaeger**: https://www.jaegertracing.io/docs/
- **Grafana Tempo**: https://grafana.com/docs/tempo/

## 🛑 Stopping the System

To stop all services:

```bash
docker compose down
```

To stop and remove volumes (clears all data):

```bash
docker compose down -v
```

## 🔄 Restarting Services

```bash
# Restart all services
docker compose restart

# Restart specific service
docker compose restart order-service
```

## 📝 API Endpoints

### Order Service (Port 8001)

- `GET /health` - Health check
- `POST /orders` - Create a new order
- `GET /orders` - List all orders
- `GET /orders/<order_id>` - Get specific order

### Payment Service (Port 8002)

- `GET /health` - Health check
- `POST /payments` - Process a payment
- `GET /payments` - List all payments
- `GET /payments/<payment_id>` - Get specific payment

### User Service (Port 8003)

- `GET /health` - Health check
- `GET /users` - List all users
- `GET /users/<user_id>` - Get specific user
- `POST /users` - Create a new user

## 🎯 Next Steps

1. **Explore Traces**: Create various scenarios and view them in Jaeger
2. **Add More Services**: Extend the system with additional microservices
3. **Add Metrics**: Instrument services with OpenTelemetry metrics
4. **Add Logs**: Correlate logs with traces
5. **Production Setup**: Configure persistent storage and scaling

## 📞 Support

If you encounter issues:

1. Check the logs: `docker compose logs`
2. Verify all containers are running: `docker compose ps`
3. Ensure ports are not in use
4. Check Docker and Docker Compose versions

## 📄 License

This project is provided as-is for educational purposes.

---

**Happy Tracing! 🚀**

