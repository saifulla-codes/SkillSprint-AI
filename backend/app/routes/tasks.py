from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile
from app.models.task import DailyTask, UserTaskCompletion
from app.models.roadmap import LearningRoadmap, RoadmapMilestone
from app.services.experiment_service import experiment_service
from app.services.code_evaluator import execute_code_validation
from app.utils.timezone import to_local_date

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/v1/tasks')

@tasks_bp.route('/today', methods=['GET'])
@jwt_required()
def get_today_tasks():
    user_id = int(get_jwt_identity())
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    career_goal = profile.career_goal if profile else "AI/ML"

    # Fetch daily tasks for this career track
    tasks = db_session.query(DailyTask).filter_by(career_goal=career_goal).order_by(DailyTask.id.asc()).all()
    
    # Fetch user's completion records
    completions = db_session.query(UserTaskCompletion).filter_by(user_id=user_id).all()
    comp_map = {c.task_id: c for c in completions}

    tasks_payload = []
    for t in tasks:
        c_record = comp_map.get(t.id)
        task_data = t.to_dict()
        task_data["user_status"] = c_record.status if c_record else "not_started"
        task_data["time_taken_seconds"] = c_record.time_taken_seconds if c_record else 0
        task_data["points_earned"] = c_record.points_earned if c_record else 0
        tasks_payload.append(task_data)

    return jsonify({"tasks": tasks_payload}), 200


@tasks_bp.route('/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task_detail(task_id: int):
    user_id = int(get_jwt_identity())
    task = db_session.query(DailyTask).filter_by(id=task_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    completion = db_session.query(UserTaskCompletion).filter_by(user_id=user_id, task_id=task_id).first()
    payload = task.to_dict()
    payload["user_status"] = completion.status if completion else "not_started"
    payload["submitted_code"] = completion.submitted_code if completion else task.starter_code
    return jsonify(payload), 200


@tasks_bp.route('/<int:task_id>/start', methods=['POST'])
@jwt_required()
def start_task(task_id: int):
    user_id = int(get_jwt_identity())
    task = db_session.query(DailyTask).filter_by(id=task_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    completion = db_session.query(UserTaskCompletion).filter_by(user_id=user_id, task_id=task_id).first()
    if not completion:
        completion = UserTaskCompletion(
            user_id=user_id,
            task_id=task_id,
            status="started",
            started_at=datetime.now(timezone.utc)
        )
        db_session.add(completion)

        # Log first_task_started if this is user's first task
        if task.is_first_task:
            experiment_service.record_event(
                user_id=user_id,
                event_name="first_task_started",
                properties={"task_id": task_id, "task_title": task.title}
            )

        db_session.commit()

    return jsonify({
        "message": "Task started",
        "task_id": task_id,
        "status": completion.status
    }), 200


@tasks_bp.route('/<int:task_id>/validate', methods=['POST'])
@jwt_required()
def validate_task_code(task_id: int):
    task = db_session.query(DailyTask).filter_by(id=task_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json() or {}
    code = data.get('code', '')
    if not code or not code.strip():
        return jsonify({
            "success": False,
            "all_passed": False,
            "error": "No code submitted for validation",
            "tests": []
        }), 400

    result = execute_code_validation(code, task.test_cases or [])
    return jsonify(result), 200


@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
@jwt_required()
def complete_task(task_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    submitted_code = data.get('submitted_code', '').strip()
    time_taken_seconds = int(data.get('time_taken_seconds', 60))

    task = db_session.query(DailyTask).filter_by(id=task_id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404

    # If test cases are defined and code is submitted, validate before completing
    if task.test_cases and submitted_code:
        validation_res = execute_code_validation(submitted_code, task.test_cases)
        if not validation_res.get("all_passed"):
            return jsonify({
                "error": "Code validation failed. All test cases must pass before completion.",
                "validation": validation_res
            }), 400

    completion = db_session.query(UserTaskCompletion).filter_by(user_id=user_id, task_id=task_id).first()
    was_already_completed = (completion is not None and completion.status == "completed")

    if not completion:
        completion = UserTaskCompletion(
            user_id=user_id,
            task_id=task_id,
            status="started",
            started_at=datetime.now(timezone.utc)
        )
        db_session.add(completion)

    completion.status = "completed"
    completion.submitted_code = submitted_code
    completion.time_taken_seconds = time_taken_seconds
    completion.points_earned = task.points
    now_utc = datetime.now(timezone.utc)
    if not was_already_completed:
        completion.completed_at = now_utc

    # Update User Profile (streak and points) using local calendar date (Asia/Kolkata)
    local_date = to_local_date(now_utc)
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    if profile:
        if not was_already_completed:
            profile.total_points += task.points
        profile.record_activity(active_date=local_date)

    # If this is the user's first task, trigger primary experiment metric: first_task_completed!
    if task.is_first_task and not was_already_completed:
        experiment_service.record_event(
            user_id=user_id,
            event_name="first_task_completed",
            properties={
                "task_id": task_id,
                "task_title": task.title,
                "time_taken_seconds": time_taken_seconds,
                "points_earned": task.points
            }
        )

    # Check and update roadmap milestone progress
    roadmap = db_session.query(LearningRoadmap).filter_by(user_id=user_id, is_active=True).first()
    if roadmap and roadmap.milestones:
        # Mark first milestone complete if task 1 is finished
        if task.is_first_task:
            first_milestone = roadmap.milestones[0]
            first_milestone.is_completed = True
            if not first_milestone.completed_at:
                first_milestone.completed_at = now_utc
        roadmap.recalculate_progress()

    db_session.commit()

    points_awarded = task.points if not was_already_completed else 0
    return jsonify({
        "message": "Task completed successfully!" if not was_already_completed else "Task solution updated successfully!",
        "points_awarded": points_awarded,
        "total_points": profile.total_points if profile else points_awarded,
        "streak_count": profile.current_streak if profile else 1,
        "task_id": task_id,
        "status": "completed",
        "is_primary_metric_achieved": task.is_first_task and not was_already_completed
    }), 200
