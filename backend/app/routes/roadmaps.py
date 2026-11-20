from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.roadmap import LearningRoadmap
from app.services.seed_data import create_user_roadmap

roadmaps_bp = Blueprint('roadmaps', __name__, url_prefix='/api/v1/roadmaps')

@roadmaps_bp.route('/current', methods=['GET'])
@jwt_required()
def get_current_roadmap():
    user_id = int(get_jwt_identity())
    roadmap = db_session.query(LearningRoadmap).filter_by(user_id=user_id, is_active=True).first()
    if not roadmap:
        return jsonify({"message": "No active roadmap found", "roadmap": None}), 200

    roadmap.recalculate_progress()
    db_session.commit()
    return jsonify({"roadmap": roadmap.to_dict()}), 200


@roadmaps_bp.route('/switch-track', methods=['POST'])
@jwt_required()
def switch_track():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    new_goal = data.get('career_goal')
    if not new_goal:
        return jsonify({"error": "career_goal is required"}), 400

    # Deactivate current roadmap
    current = db_session.query(LearningRoadmap).filter_by(user_id=user_id, is_active=True).first()
    if current:
        current.is_active = False

    new_roadmap = create_user_roadmap(user_id=user_id, career_goal=new_goal)
    db_session.commit()

    return jsonify({
        "message": f"Successfully switched to {new_goal} track",
        "roadmap": new_roadmap.to_dict()
    }), 200
