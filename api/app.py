from flask import Flask
from flask_cors import CORS
from api.routes import register_routes
import os

app = Flask(__name__)

# ✅ CRITICAL: Enable CORS so your HTML dashboard can talk to this API
# Install this first: pip install flask-cors
CORS(app)

# Register the routes from your routes.py file
register_routes(app)

if __name__ == "__main__":
    # We run on port 5000 by default for Flask
    # Your JS 'fetch' URL should be: http://127.0.0.1:5000/api/v1/optimize-route
    app.run(debug=True, port=5000)