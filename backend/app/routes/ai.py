from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.task import DailyTask
from app.services.gemini_service import gemini_service

ai_bp = Blueprint('ai', __name__, url_prefix='/api/v1/ai')

@ai_bp.route('/explain', methods=['POST'])
@jwt_required()
def explain_concept():
    data = request.get_json() or {}
    task_id = data.get('task_id')
    question = data.get('question', '').strip()
    career_goal = data.get('career_goal', 'AI/ML')

    if len(question) > 1000:
        return jsonify({"error": "Question exceeds maximum allowed limit of 1,000 characters."}), 400

    task_title = "General Software Engineering"
    if task_id:
        task = db_session.query(DailyTask).filter_by(id=task_id).first()
        if task:
            task_title = task.title
            career_goal = task.career_goal

    result = gemini_service.explain_concept(
        task_title=task_title,
        question=question or f"Explain how {task_title} works in production",
        career_goal=career_goal
    )
    return jsonify(result), 200


@ai_bp.route('/hint', methods=['POST'])
@jwt_required()
def get_hint():
    data = request.get_json() or {}
    task_id = data.get('task_id')
    submitted_code = data.get('submitted_code', '')
    current_error = data.get('current_error', '')

    if len(submitted_code) > 10000 or len(current_error) > 2000:
        return jsonify({"error": "Code or error input exceeds maximum allowed length."}), 400

    if not task_id:
        return jsonify({"error": "task_id is required"}), 400

    task = db_session.query(DailyTask).filter_by(id=task_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    result = gemini_service.get_task_hint(
        task_title=task.title,
        instructions=task.instructions,
        submitted_code=submitted_code,
        current_error=current_error
    )
    return jsonify(result), 200
