from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile

profile_bp = Blueprint('profile', __name__, url_prefix='/api/v1/profile')

@profile_bp.route('', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    if not profile:
        return jsonify({"error": "Profile not found"}), 404

    return jsonify({"profile": profile.to_dict()}), 200


@profile_bp.route('', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    if not profile:
        return jsonify({"error": "Profile not found"}), 404

    if 'display_name' in data:
        profile.display_name = data['display_name'].strip()
    if 'daily_goal_minutes' in data:
        profile.daily_goal_minutes = int(data['daily_goal_minutes'])
    if 'experience_level' in data:
        profile.experience_level = data['experience_level']

    db_session.commit()
    return jsonify({
        "message": "Profile updated successfully",
        "profile": profile.to_dict()
    }), 200
