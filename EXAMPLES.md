# API Examples

This file contains example API calls to test the distributed tracing system.

## Health Checks

```bash
# Check all services
curl http://localhost:8001/health  # Order Service
curl http://localhost:8002/health  # Payment Service
curl http://localhost:8003/health  # User Service
```

## User Service Examples

### List All Users
```bash
curl http://localhost:8003/users
```

### Get Specific User
```bash
curl http://localhost:8003/users/user_1
curl http://localhost:8003/users/user_2
curl http://localhost:8003/users/user_3
```

### Create New User
```bash
curl -X POST http://localhost:8003/users \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_4",
    "name": "Alice Brown",
    "email": "alice@example.com"
  }'
```

## Payment Service Examples

### List All Payments
```bash
curl http://localhost:8002/payments
```

### Get Specific Payment
```bash
# First create an order to get a payment_id, then:
curl http://localhost:8002/payments/payment_1
```

## Order Service Examples

### Create Order (Complete Flow)
This will generate traces across all three services:

```bash
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["laptop", "mouse", "keyboard"],
    "total_amount": 1299.99
  }'
```

### Create Multiple Orders
```bash
# Order 1
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["book"],
    "total_amount": 25.50
  }'

# Order 2
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_2",
    "items": ["phone", "case"],
    "total_amount": 899.99
  }'

# Order 3
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_3",
    "items": ["tablet"],
    "total_amount": 499.99
  }'
```

### List All Orders
```bash
curl http://localhost:8001/orders
```

### Get Specific Order
```bash
curl http://localhost:8001/orders/order_1
curl http://localhost:8001/orders/order_2
```

## Error Scenarios (For Testing Error Traces)

### Invalid User
```bash
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "invalid_user",
    "items": ["item1"],
    "total_amount": 50.00
  }'
```

This will show an error trace in Jaeger.

### Invalid Amount
```bash
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["item1"],
    "total_amount": -10.00
  }'
```

## Batch Testing Script

Create multiple orders in a loop:

```bash
for i in {1..10}; do
  echo "Creating order $i..."
  curl -X POST http://localhost:8001/orders \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": \"user_$((i % 3 + 1))\",
      \"items\": [\"item$i\"],
      \"total_amount\": $((i * 10))
    }"
  echo ""
  sleep 1
done
```

## Viewing Traces

After running these examples:

1. **Jaeger UI**: http://localhost:16686
   - Select service: `order-service`
   - Click "Find Traces"
   - Click on any trace to see the full flow

2. **Grafana**: http://localhost:3000
   - Go to Explore
   - Select Tempo data source
   - Search for traces

## Expected Trace Structure

When you create an order, you should see:

```
order-service: POST /orders
  ├── create_order (span)
  │   ├── validate_user (span)
  │   │   └── user-service: GET /users/{user_id}
  │   │       └── get_user (span)
  │   │           └── database_lookup (span)
  │   └── process_payment (span)
  │       └── payment-service: POST /payments
  │           └── process_payment (span)
  │               ├── validate_payment_details (span)
  │               ├── check_balance (span)
  │               └── process_transaction (span)
```

Each span shows:
- Duration
- Service name
- Operation name
- Tags/Attributes
- Status (OK or ERROR)

