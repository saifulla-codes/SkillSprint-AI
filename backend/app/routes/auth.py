import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile
from app.models.experiment import ExperimentAssignment, ExperimentExposure
from app.models.roadmap import LearningRoadmap
from app.models.task import UserTaskCompletion
from app.services.flagsmith_service import flagsmith_service

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')

EMAIL_REGEX = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()
    display_name = data.get('display_name', '').strip()

    if not email or not re.match(EMAIL_REGEX, email):
        return jsonify({"error": "A valid email address is required"}), 400
    if not password or len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if not display_name:
        display_name = email.split('@')[0].capitalize()

    existing_user = db_session.query(User).filter_by(email=email).first()
    if existing_user:
        return jsonify({"error": "An account with this email already exists"}), 409

    try:
        # 1. Create User
        user = User(email=email)
        user.set_password(password)
        db_session.add(user)
        db_session.flush()

        # 2. Create UserProfile
        profile = UserProfile(
            user_id=user.id,
            display_name=display_name,
            career_goal=data.get('career_goal', 'AI/ML')
        )
        db_session.add(profile)
        db_session.flush()

        # 3. Evaluate Flagsmith Identity & Assign Variant
        variant = flagsmith_service.get_variant_for_user(user.id)
        assignment = ExperimentAssignment(
            user_id=user.id,
            experiment_name="onboarding_flow_experiment",
            variant=variant,
            flagsmith_identity=f"user_{user.id}"
        )
        db_session.add(assignment)
        db_session.commit()

        # 4. Generate Session Token
        access_token = create_access_token(identity=str(user.id))

        return jsonify({
            "message": "User registered successfully",
            "token": access_token,
            "user": user.to_dict(),
            "variant": variant,
            "onboarding_completed": False
        }), 201

    except Exception as e:
        db_session.rollback()
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = db_session.query(User).filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password credentials"}), 401

    # Check assigned variant
    assignment = db_session.query(ExperimentAssignment).filter_by(user_id=user.id).first()
    variant = assignment.variant if assignment else flagsmith_service.get_variant_for_user(user.id)

    # Check if onboarding completed (has an active roadmap)
    has_roadmap = db_session.query(LearningRoadmap).filter_by(user_id=user.id, is_active=True).first() is not None

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        "message": "Login successful",
        "token": access_token,
        "user": user.to_dict(),
        "variant": variant,
        "onboarding_completed": has_roadmap
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())
    user = db_session.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"error": "User not found"}), 404

    assignment = db_session.query(ExperimentAssignment).filter_by(user_id=user.id).first()
    variant = assignment.variant if assignment else flagsmith_service.get_variant_for_user(user.id)

    has_roadmap = db_session.query(LearningRoadmap).filter_by(user_id=user.id, is_active=True).first() is not None
    
    # Check if user has completed first task
    first_task_comp = db_session.query(UserTaskCompletion).filter_by(
        user_id=user.id, status='completed'
    ).first() is not None

    return jsonify({
        "user": user.to_dict(),
        "variant": variant,
        "onboarding_completed": has_roadmap,
        "first_task_completed": first_task_comp
    }), 200
