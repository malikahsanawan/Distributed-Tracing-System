from flask import Flask, request, jsonify
import os
import time
import random
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.flask import FlaskInstrumentor

app = Flask(__name__)

# Configure OpenTelemetry
resource = Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "payment-service")})
trace.set_tracer_provider(TracerProvider(resource=resource))

otlp_exporter = OTLPSpanExporter(
    endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317"),
    insecure=True,
)

span_processor = BatchSpanProcessor(otlp_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)

# Instrument Flask
FlaskInstrumentor().instrument_app(app)

tracer = trace.get_tracer(__name__)

# In-memory storage
payments = {}
payment_counter = 0

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "payment-service"}), 200

@app.route('/payments', methods=['POST'])
def process_payment():
    global payment_counter
    
    with tracer.start_as_current_span("process_payment") as span:
        try:
            data = request.get_json()
            user_id = data.get('user_id')
            amount = data.get('amount')
            order_id = data.get('order_id')
            
            span.set_attribute("user_id", user_id)
            span.set_attribute("amount", amount)
            span.set_attribute("order_id", order_id)
            
            # Simulate payment processing with multiple steps
            with tracer.start_as_current_span("validate_payment_details"):
                time.sleep(0.1)  # Simulate validation
                if amount <= 0:
                    span.set_status(trace.Status(trace.StatusCode.ERROR, "Invalid amount"))
                    return jsonify({"error": "Invalid amount"}), 400
            
            with tracer.start_as_current_span("check_balance"):
                time.sleep(0.15)  # Simulate balance check
                # Simulate random failures (5% chance)
                if random.random() < 0.05:
                    span.set_status(trace.Status(trace.StatusCode.ERROR, "Insufficient balance"))
                    return jsonify({"error": "Insufficient balance"}), 400
            
            with tracer.start_as_current_span("process_transaction"):
                time.sleep(0.2)  # Simulate transaction processing
                payment_counter += 1
                payment_id = f"payment_{payment_counter}"
                
                payment = {
                    "payment_id": payment_id,
                    "user_id": user_id,
                    "amount": amount,
                    "order_id": order_id,
                    "status": "completed",
                    "transaction_time": time.time()
                }
                payments[payment_id] = payment
                
                span.set_attribute("payment_id", payment_id)
                span.set_status(trace.Status(trace.StatusCode.OK))
                
                return jsonify(payment), 200
                
        except Exception as e:
            span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            span.record_exception(e)
            return jsonify({"error": str(e)}), 500

@app.route('/payments/<payment_id>', methods=['GET'])
def get_payment(payment_id):
    with tracer.start_as_current_span("get_payment") as span:
        span.set_attribute("payment_id", payment_id)
        
        if payment_id not in payments:
            span.set_status(trace.Status(trace.StatusCode.ERROR, "Payment not found"))
            return jsonify({"error": "Payment not found"}), 404
        
        span.set_status(trace.Status(trace.StatusCode.OK))
        return jsonify(payments[payment_id]), 200

@app.route('/payments', methods=['GET'])
def list_payments():
    with tracer.start_as_current_span("list_payments") as span:
        span.set_attribute("payments_count", len(payments))
        span.set_status(trace.Status(trace.StatusCode.OK))
        return jsonify(list(payments.values())), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8002, debug=True)

