# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Docker
docker --version
docker compose version

# If Docker Compose is not available, try:
docker-compose --version
```

## Step-by-Step Instructions

### 1. Start All Services

```bash
docker compose up -d
```

**Wait 30-60 seconds** for all services to start.

### 2. Verify Services Are Running

```bash
docker compose ps
```

All 7 containers should show "Up" status.

### 3. Test the System

```bash
# Run the test script
./test_services.sh

# Or test manually
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
```

### 4. Generate Traces

Create an order to generate traces:

```bash
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["laptop", "mouse"],
    "total_amount": 1299.99
  }'
```

### 5. View Traces

**Jaeger UI**: http://localhost:16686
- Select `order-service` from dropdown
- Click "Find Traces"

**Grafana**: http://localhost:3000
- Go to Explore
- Select Tempo data source
- Search for traces

## Common Issues

### Port Already in Use

```bash
# Stop everything
docker compose down

# Check what's using the port
sudo lsof -i :8001
```

### Services Not Starting

```bash
# Check logs
docker compose logs order-service
docker compose logs otel-collector

# Restart
docker compose restart
```

### No Traces Appearing

1. Wait 30 seconds after starting
2. Generate new traces with API calls
3. Check collector logs: `docker compose logs otel-collector`

## Stop the System

```bash
docker compose down
```

To remove all data:

```bash
docker compose down -v
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore traces in Jaeger UI
- Try different API scenarios
- Check out the architecture diagram

---

**Need Help?** Check the main README.md for troubleshooting and detailed explanations.

