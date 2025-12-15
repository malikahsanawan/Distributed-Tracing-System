#!/bin/bash

echo "Testing Distributed Tracing System..."
echo "====================================="

# Test User Service
echo -e "\n1. Testing User Service..."
curl -s http://localhost:8003/health | jq .
echo -e "\n   Getting user_1..."
curl -s http://localhost:8003/users/user_1 | jq .

# Test Payment Service
echo -e "\n2. Testing Payment Service..."
curl -s http://localhost:8002/health | jq .

# Test Order Service
echo -e "\n3. Testing Order Service..."
curl -s http://localhost:8001/health | jq .

# Create an order (this will create traces)
echo -e "\n4. Creating an order (this generates traces)..."
ORDER_RESPONSE=$(curl -s -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "items": ["item1", "item2"],
    "total_amount": 100.50
  }')

echo "$ORDER_RESPONSE" | jq .

ORDER_ID=$(echo "$ORDER_RESPONSE" | jq -r '.order_id')
if [ "$ORDER_ID" != "null" ] && [ -n "$ORDER_ID" ]; then
  echo -e "\n5. Retrieving order $ORDER_ID..."
  curl -s http://localhost:8001/orders/$ORDER_ID | jq .
fi

echo -e "\n====================================="
echo "Test completed!"
echo ""
echo "Now check the traces in:"
echo "  - Jaeger UI: http://localhost:16686"
echo "  - Grafana: http://localhost:3000"
echo ""

