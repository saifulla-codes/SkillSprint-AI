from datetime import date, timedelta, datetime, timezone
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile
from app.models.roadmap import LearningRoadmap
from app.models.task import DailyTask, UserTaskCompletion
from app.models.experiment import ExperimentAssignment
from app.utils.timezone import to_local_date, get_current_local_date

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

    # User's local calendar date (Asia/Kolkata)
    today = get_current_local_date()

    tasks_data = []
    completed_today_count = 0
    for t in tasks:
        c_record = comp_map.get(t.id)
        status = c_record.status if c_record else "not_started"
        if status == "completed":
            # Check if task was completed in today's local calendar day
            if c_record and c_record.completed_at:
                if to_local_date(c_record.completed_at) == today:
                    completed_today_count += 1
            else:
                completed_today_count += 1
        tasks_data.append({
            **t.to_dict(),
            "user_status": status,
            "points_earned": c_record.points_earned if c_record else 0
        })

    # Weekly activity matrix (past 7 days in local calendar day)
    weekly_activity = []
    for i in range(6, -1, -1):
        day_date = today - timedelta(days=i)
        day_comps = [c for c in completions if c.completed_at and to_local_date(c.completed_at) == day_date]
        weekly_activity.append({
            "day": day_date.strftime("%a"),
            "date": day_date.isoformat(),
            "count": len(day_comps),
            "completed": len(day_comps) > 0
        })

    # 90-Day Learning Activity Heatmap (Feature 1, anchored to local calendar dates)
    completion_by_date = {}
    for c in completions:
        if c.status == "completed" and c.completed_at:
            d_str = to_local_date(c.completed_at).isoformat()
            if d_str not in completion_by_date:
                completion_by_date[d_str] = {"count": 0, "points": 0}
            completion_by_date[d_str]["count"] += 1
            completion_by_date[d_str]["points"] += (c.points_earned or 0)

    heatmap_days = []
    total_active_days_90d = 0
    total_completions_90d = 0

    for i in range(89, -1, -1):
        day_date = today - timedelta(days=i)
        d_str = day_date.isoformat()
        day_info = completion_by_date.get(d_str, {"count": 0, "points": 0})
        cnt = day_info["count"]
        pts = day_info["points"]

        if cnt == 0:
            level = 0
        elif cnt == 1:
            level = 1
        elif cnt == 2:
            level = 2
        else:
            level = 3

        if cnt > 0:
            total_active_days_90d += 1
            total_completions_90d += cnt

        heatmap_days.append({
            "date": d_str,
            "day_of_week": day_date.weekday(),  # 0=Mon, 6=Sun
            "formatted_date": day_date.strftime("%b %d, %Y"),
            "count": cnt,
            "points": pts,
            "level": level
        })

    heatmap_summary = {
        "days": heatmap_days,
        "total_active_days": total_active_days_90d,
        "total_completions": total_completions_90d,
        "start_date": (today - timedelta(days=89)).isoformat(),
        "end_date": today.isoformat()
    }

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
        "heatmap_90d": heatmap_summary,
        "streak_flame_active": (profile.current_streak > 0) if profile else False
    }), 200
