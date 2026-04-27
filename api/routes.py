from flask import request, jsonify
from api.services import get_smart_route, run_simulation

def register_routes(app):

    @app.route("/")
    def home():
        return jsonify({"status": "🚀 Smart Chain Supply API Running"})

    @app.route("/api/v1/optimize-route", methods=["POST"])
    def route():
        data = request.get_json(silent=True) or {}
        
        # Aligned with your HTML/JS: source, target, traffic, weather
        required_fields = ("source", "target", "traffic", "weather")
        
        if not all(k in data for k in required_fields):
            return jsonify({
                "status": "error", 
                "message": f"Missing required fields. Needs: {required_fields}"
            }), 400
            
        result = get_smart_route(
            source=data["source"],
            target=data["target"],
            traffic=data["traffic"],
            weather=data["weather"]
        )
        
        # Wrapping in "data" key so your JS (result = responseJson.data) works perfectly
        return jsonify({"status": "success", "data": result})

    @app.route("/api/v1/simulate", methods=["POST"])
    def simulate():
        data = request.get_json(silent=True) or {}
        result = run_simulation(
            traffic=data.get("traffic", "Medium"),
            weather=data.get("weather", "Clear")
        )
        return jsonify({"status": "success", "data": result})