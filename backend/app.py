from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
from urllib.parse import urlparse
import json

from extensions import jwt, init_mongodb

def create_app():
    load_dotenv()

    app = Flask(__name__)
    CORS(app)

    # Load env config
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "super-secret")
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "jwt-secret")

    # MongoDB Configuration
    db_uri = os.getenv("DATABASE_URI", "mongodb://localhost:27017/hr_payroll")
    
    # Initialize MongoDB
    if db_uri.startswith("mongodb"):
        parsed = urlparse(db_uri)
        db_name = parsed.path.lstrip('/') or 'hr_payroll'
        
        # Initialize mongoen connection
        init_mongodb(db_uri, db_name)
        print(f"Initialized MongoDB: {db_uri}")
    else:
        raise ValueError(f"Invalid DATABASE_URI: {db_uri}. Expected MongoDB URI.")

    # Initialize JWT
    jwt.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.employee import employee_bp
    from routes.attendance import attendance_bp
    from routes.leave import leave_bp
    from routes.payroll import payroll_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(leave_bp)
    app.register_blueprint(payroll_bp)

    # Global error handler for JSON parsing errors
    @app.errorhandler(400)
    def bad_request(error):
        if "Failed to decode JSON object" in str(error.description):
            return jsonify({
                "error": "400 Bad Request",
                "msg": "Invalid JSON format. Please ensure your request body is valid JSON.",
                "details": str(error.description)
            }), 400
        return jsonify({"error": "400 Bad Request", "msg": str(error.description)}), 400

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "500 Internal Server Error", "msg": "An unexpected server error occurred"}), 500

    return app
