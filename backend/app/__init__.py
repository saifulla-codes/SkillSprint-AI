from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.config import Config
from app.database import db_session, init_db
from app.services.seed_data import seed_curriculums

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Enable CORS for specified frontend origins
    cors_origins = app.config.get("CORS_ORIGINS", ["http://localhost:5173", "http://127.0.0.1:5173"])
    CORS(app, resources={r"/api/*": {"origins": cors_origins}}, supports_credentials=True)

    # Setup JWT
    jwt = JWTManager(app)

    @jwt.unauthorized_loader
    def unauthorized_callback(callback):
        return jsonify({"error": "Missing or invalid authorization header"}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(callback):
        return jsonify({"error": "Signature verification failed or token malformed"}), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({"error": "Authentication token has expired"}), 401

    # Teardown database session
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db_session.remove()

    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.onboarding import onboarding_bp
    from app.routes.experiment import experiment_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.roadmaps import roadmaps_bp
    from app.routes.tasks import tasks_bp
    from app.routes.ai import ai_bp
    from app.routes.profile import profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(onboarding_bp)
    app.register_blueprint(experiment_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(roadmaps_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(profile_bp)

    @app.route('/health')
    def health_check():
        return jsonify({
            "status": "healthy",
            "service": "SkillSprint AI Backend API",
            "version": "1.0.0"
        }), 200

    # Initialize tables and seed curriculums
    with app.app_context():
        init_db()
        seed_curriculums()

    return app
