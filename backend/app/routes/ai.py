from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile
from app.models.roadmap import LearningRoadmap, SkillAssessment
from app.models.task import DailyTask, UserTaskCompletion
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


@ai_bp.route('/skill-gap', methods=['GET'])
@jwt_required()
def get_skill_gap():
    """
    Feature 2: AI Skill Gap Analyzer endpoint.
    Synthesizes student's actual career goal, diagnostic profile, completed tasks,
    and roadmap progress into an objective gap analysis with targeted next actions.
    """
    user_id = int(get_jwt_identity())
    user = db_session.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"error": "User not found"}), 404

    profile = user.profile
    career_goal = profile.career_goal if profile else "AI/ML"
    experience_level = profile.experience_level if profile else "Beginner"

    # Fetch assessment if user completed Guided Start
    assessment = db_session.query(SkillAssessment).filter_by(user_id=user_id).first()
    familiar_tech = assessment.familiar_technologies if assessment and assessment.familiar_technologies else []

    # Fetch active roadmap and milestones
    roadmap = db_session.query(LearningRoadmap).filter_by(user_id=user_id, is_active=True).first()
    completed_milestones = []
    pending_milestones = []
    if roadmap and roadmap.milestones:
        completed_milestones = [m.title for m in roadmap.milestones if m.is_completed]
        pending_milestones = [m.title for m in roadmap.milestones if not m.is_completed]

    # Fetch task completions
    completions = db_session.query(UserTaskCompletion).filter_by(user_id=user_id, status='completed').all()
    completed_tasks = [{"task_id": c.task_id, "points": c.points_earned} for c in completions]

    result = gemini_service.analyze_skill_gaps(
        career_goal=career_goal,
        experience_level=experience_level,
        familiar_tech=familiar_tech,
        completed_milestones=completed_milestones,
        pending_milestones=pending_milestones,
        completed_tasks=completed_tasks
    )

    return jsonify(result), 200
