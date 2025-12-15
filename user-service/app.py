from flask import Flask, request, jsonify
import os
import time
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.flask import FlaskInstrumentor

app = Flask(__name__)

# Configure OpenTelemetry
resource = Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", "user-service")})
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

# In-memory storage with sample users
users = {
    "user_1": {"user_id": "user_1", "name": "John Doe", "email": "john@example.com"},
    "user_2": {"user_id": "user_2", "name": "Jane Smith", "email": "jane@example.com"},
    "user_3": {"user_id": "user_3", "name": "Bob Johnson", "email": "bob@example.com"},
}

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "user-service"}), 200

@app.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    with tracer.start_as_current_span("get_user") as span:
        span.set_attribute("user_id", user_id)
        
        # Simulate database lookup
        with tracer.start_as_current_span("database_lookup"):
            time.sleep(0.05)  # Simulate database query
            
            if user_id not in users:
                span.set_status(trace.Status(trace.StatusCode.ERROR, "User not found"))
                return jsonify({"error": "User not found"}), 404
            
            user = users[user_id]
            span.set_attribute("user_name", user.get("name"))
            span.set_status(trace.Status(trace.StatusCode.OK))
            
            return jsonify(user), 200

@app.route('/users', methods=['POST'])
def create_user():
    with tracer.start_as_current_span("create_user") as span:
        try:
            data = request.get_json()
            user_id = data.get('user_id')
            name = data.get('name')
            email = data.get('email')
            
            span.set_attribute("user_id", user_id)
            span.set_attribute("user_name", name)
            
            if user_id in users:
                span.set_status(trace.Status(trace.StatusCode.ERROR, "User already exists"))
                return jsonify({"error": "User already exists"}), 400
            
            user = {
                "user_id": user_id,
                "name": name,
                "email": email
            }
            users[user_id] = user
            
            span.set_status(trace.Status(trace.StatusCode.OK))
            return jsonify(user), 201
            
        except Exception as e:
            span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            span.record_exception(e)
            return jsonify({"error": str(e)}), 500

@app.route('/users', methods=['GET'])
def list_users():
    with tracer.start_as_current_span("list_users") as span:
        span.set_attribute("users_count", len(users))
        span.set_status(trace.Status(trace.StatusCode.OK))
        return jsonify(list(users.values())), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8003, debug=True)

