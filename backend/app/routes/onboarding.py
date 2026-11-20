from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.database import db_session
from app.models.user import User, UserProfile
from app.models.roadmap import SkillAssessment, LearningRoadmap
from app.models.task import DailyTask
from app.services.seed_data import create_user_roadmap
from app.services.experiment_service import experiment_service

onboarding_bp = Blueprint('onboarding', __name__, url_prefix='/api/v1/onboarding')

VALID_GOALS = ["AI/ML", "Data Science", "Web Development", "Python Development"]

@onboarding_bp.route('/quick-start', methods=['POST'])
@jwt_required()
def quick_start():
    """
    Variant A: Minimal onboarding.
    User selects career goal and immediately receives curriculum + Task 1.
    """
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    career_goal = data.get('career_goal', 'AI/ML')
    if career_goal not in VALID_GOALS:
        career_goal = 'AI/ML'

    # Record exposure to Variant A
    experiment_service.record_exposure(user_id=user_id, step="onboarding_view", client_metadata={"flow": "quick_start"})

    # Update User Profile
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    if profile:
        profile.career_goal = career_goal

    # Create Roadmap & Milestones
    roadmap = create_user_roadmap(user_id=user_id, career_goal=career_goal)

    # Record secondary metric event: onboarding_completed
    experiment_service.record_event(
        user_id=user_id,
        event_name="onboarding_completed",
        properties={"flow": "quick_start", "career_goal": career_goal}
    )

    # Fetch initial task
    first_task = db_session.query(DailyTask).filter_by(career_goal=career_goal, is_first_task=True).first()
    if not first_task:
        first_task = db_session.query(DailyTask).filter_by(career_goal=career_goal).first()

    db_session.commit()

    return jsonify({
        "message": "Quick Start onboarding completed successfully",
        "variant": "quick_start",
        "career_goal": career_goal,
        "roadmap": roadmap.to_dict(),
        "first_task": first_task.to_dict() if first_task else None
    }), 200


@onboarding_bp.route('/guided-start', methods=['POST'])
@jwt_required()
def guided_start():
    """
    Variant B: Guided diagnostic onboarding.
    User answers experience, availability, and learning preferences -> tailored curriculum + Task 1.
    """
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    career_goal = data.get('career_goal', 'AI/ML')
    if career_goal not in VALID_GOALS:
        career_goal = 'AI/ML'

    # Record exposure to Variant B
    experiment_service.record_exposure(user_id=user_id, step="onboarding_view", client_metadata={"flow": "guided_start"})

    # Store Skill Assessment Diagnostic
    assessment = SkillAssessment(
        user_id=user_id,
        career_goal=career_goal,
        coding_experience_years=data.get('coding_experience_years', '<1'),
        familiar_technologies=data.get('familiar_technologies', []),
        preferred_learning_style=data.get('preferred_learning_style', 'hands_on'),
        weekly_hours_commitment=int(data.get('weekly_hours_commitment', 5))
    )
    db_session.add(assessment)

    # Update Profile
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    if profile:
        profile.career_goal = career_goal
        profile.experience_level = data.get('experience_level', 'Beginner')
        profile.daily_goal_minutes = int(data.get('daily_goal_minutes', 20))

    # Generate Tailored Roadmap
    roadmap = create_user_roadmap(
        user_id=user_id,
        career_goal=career_goal,
        assessment_data={
            "experience_level": data.get('experience_level', 'Beginner'),
            "weekly_hours": data.get('weekly_hours_commitment', 5)
        }
    )

    # Record secondary metric event: onboarding_completed
    experiment_service.record_event(
        user_id=user_id,
        event_name="onboarding_completed",
        properties={
            "flow": "guided_start",
            "career_goal": career_goal,
            "experience_level": data.get('experience_level', 'Beginner')
        }
    )

    # Fetch initial task
    first_task = db_session.query(DailyTask).filter_by(career_goal=career_goal, is_first_task=True).first()
    if not first_task:
        first_task = db_session.query(DailyTask).filter_by(career_goal=career_goal).first()

    db_session.commit()

    return jsonify({
        "message": "Guided Start diagnostic onboarding completed successfully",
        "variant": "guided_start",
        "career_goal": career_goal,
        "assessment": assessment.to_dict(),
        "roadmap": roadmap.to_dict(),
        "first_task": first_task.to_dict() if first_task else None
    }), 200
