from datetime import date, timedelta
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile
from app.models.roadmap import LearningRoadmap
from app.models.task import DailyTask, UserTaskCompletion
from app.models.experiment import ExperimentAssignment

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/v1/dashboard')

@dashboard_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_dashboard_summary():
    user_id = int(get_jwt_identity())
    user = db_session.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"error": "User not found"}), 404

    profile = user.profile
    career_goal = profile.career_goal if profile else "AI/ML"

    # Fetch active roadmap
    roadmap = db_session.query(LearningRoadmap).filter_by(user_id=user_id, is_active=True).first()

    # Fetch today's tasks & completions
    tasks = db_session.query(DailyTask).filter_by(career_goal=career_goal).order_by(DailyTask.id.asc()).all()
    completions = db_session.query(UserTaskCompletion).filter_by(user_id=user_id).all()
    comp_map = {c.task_id: c for c in completions}

    tasks_data = []
    completed_today_count = 0
    for t in tasks:
        c_record = comp_map.get(t.id)
        status = c_record.status if c_record else "not_started"
        if status == "completed":
            completed_today_count += 1
        tasks_data.append({
            **t.to_dict(),
            "user_status": status,
            "points_earned": c_record.points_earned if c_record else 0
        })

    # Weekly activity matrix (past 7 days)
    today = date.today()
    weekly_activity = []
    for i in range(6, -1, -1):
        day_date = today - timedelta(days=i)
        # Check completions on this day
        day_comps = [c for c in completions if c.completed_at and c.completed_at.date() == day_date]
        weekly_activity.append({
            "day": day_date.strftime("%a"),
            "date": day_date.isoformat(),
            "count": len(day_comps),
            "completed": len(day_comps) > 0
        })

    # Assigned experiment variant
    assignment = db_session.query(ExperimentAssignment).filter_by(user_id=user_id).first()
    variant = assignment.variant if assignment else "quick_start"

    return jsonify({
        "profile": profile.to_dict() if profile else None,
        "variant": variant,
        "roadmap": roadmap.to_dict() if roadmap else None,
        "tasks": tasks_data,
        "completed_today_count": completed_today_count,
        "total_tasks_count": len(tasks),
        "weekly_activity": weekly_activity,
        "streak_flame_active": (profile.streak_count > 0) if profile else False
    }), 200
