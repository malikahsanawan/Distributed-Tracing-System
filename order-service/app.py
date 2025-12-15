from flask import Flask, request, jsonify
import requests
import os
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

app = Flask(__name__)

# Configure OpenTelemetry
resource = Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "order-service")})
trace.set_tracer_provider(TracerProvider(resource=resource))

otlp_exporter = OTLPSpanExporter(
    endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317"),
    insecure=True,
)

span_processor = BatchSpanProcessor(otlp_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)

# Instrument Flask and Requests
FlaskInstrumentor().instrument_app(app)
RequestsInstrumentor().instrument()

tracer = trace.get_tracer(__name__)

# Service URLs
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://localhost:8002")
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8003")

# In-memory storage
orders = {}
order_counter = 0

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "order-service"}), 200

@app.route('/orders', methods=['POST'])
def create_order():
    global order_counter
    
    with tracer.start_as_current_span("create_order") as span:
        try:
            data = request.get_json()
            user_id = data.get('user_id')
            items = data.get('items', [])
            total_amount = data.get('total_amount', 0)
            
            span.set_attribute("user_id", user_id)
            span.set_attribute("total_amount", total_amount)
            span.set_attribute("items_count", len(items))
            
            # Validate user
            with tracer.start_as_current_span("validate_user"):
                user_response = requests.get(
                    f"{USER_SERVICE_URL}/users/{user_id}",
                    timeout=5
                )
                if user_response.status_code != 200:
                    span.set_status(trace.Status(trace.StatusCode.ERROR, "User not found"))
                    return jsonify({"error": "User not found"}), 404
            
            # Process payment
            with tracer.start_as_current_span("process_payment"):
                payment_data = {
                    "user_id": user_id,
                    "amount": total_amount,
                    "order_id": f"order_{order_counter + 1}"
                }
                payment_response = requests.post(
                    f"{PAYMENT_SERVICE_URL}/payments",
                    json=payment_data,
                    timeout=5
                )
                
                if payment_response.status_code != 200:
                    span.set_status(trace.Status(trace.StatusCode.ERROR, "Payment failed"))
                    return jsonify({"error": "Payment failed"}), 400
                
                payment_result = payment_response.json()
                span.set_attribute("payment_id", payment_result.get("payment_id"))
            
            # Create order
            order_counter += 1
            order_id = f"order_{order_counter}"
            order = {
                "order_id": order_id,
                "user_id": user_id,
                "items": items,
                "total_amount": total_amount,
                "status": "completed",
                "payment_id": payment_result.get("payment_id")
            }
            orders[order_id] = order
            
            span.set_attribute("order_id", order_id)
            span.set_status(trace.Status(trace.StatusCode.OK))
            
            return jsonify(order), 201
            
        except Exception as e:
            span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            span.record_exception(e)
            return jsonify({"error": str(e)}), 500

@app.route('/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    with tracer.start_as_current_span("get_order") as span:
        span.set_attribute("order_id", order_id)
        
        if order_id not in orders:
            span.set_status(trace.Status(trace.StatusCode.ERROR, "Order not found"))
            return jsonify({"error": "Order not found"}), 404
        
        span.set_status(trace.Status(trace.StatusCode.OK))
        return jsonify(orders[order_id]), 200

@app.route('/orders', methods=['GET'])
def list_orders():
    with tracer.start_as_current_span("list_orders") as span:
        span.set_attribute("orders_count", len(orders))
        span.set_status(trace.Status(trace.StatusCode.OK))
        return jsonify(list(orders.values())), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001, debug=True)

