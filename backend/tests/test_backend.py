import pytest
import uuid
from app import create_app
from app.database import db_session
from app.models.experiment import ExperimentAssignment, ExperimentExposure, AnalyticsEvent
from app.models.roadmap import SkillAssessment

@pytest.fixture(scope='module')
def test_client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        with app.app_context():
            yield client

def test_health_check(test_client):
    res = test_client.get('/health')
    assert res.status_code == 200
    data = res.get_json()
    assert data['status'] == 'healthy'

def test_user_registration_and_experiment_assignment(test_client):
    # Isolated test email using UUID to prevent collisions
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    payload = {
        "email": email,
        "password": "SecurePassword123!",
        "display_name": "Test Student",
        "career_goal": "AI/ML"
    }
    res = test_client.post('/api/v1/auth/register', json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert "token" in data
    assert data["variant"] in ["quick_start", "guided_start"]

    # Verify assignment record in database
    user_id = data["user"]["id"]
    assignment = db_session.query(ExperimentAssignment).filter_by(user_id=user_id).first()
    assert assignment is not None
    assert assignment.variant == data["variant"]

def test_exposure_logging_idempotency(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "Exposure Tester"
    })
    assert res.status_code == 201
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # First exposure
    exp_res1 = test_client.post('/api/v1/experiment/exposure', json={"step": "onboarding_view"}, headers=headers)
    assert exp_res1.status_code == 200
    assert exp_res1.get_json()["status"] == "recorded"

    # Second exposure must be idempotent
    exp_res2 = test_client.post('/api/v1/experiment/exposure', json={"step": "onboarding_view"}, headers=headers)
    assert exp_res2.status_code == 200
    assert exp_res2.get_json()["status"] == "already_exposed"

def test_onboarding_and_task_completion_lifecycle(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "Lifecycle Student"
    })
    assert res.status_code == 201
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Complete Quick Start onboarding
    onboard_res = test_client.post('/api/v1/onboarding/quick-start', json={"career_goal": "AI/ML"}, headers=headers)
    assert onboard_res.status_code == 200
    onboard_data = onboard_res.get_json()
    assert onboard_data["roadmap"] is not None
    assert onboard_data["first_task"] is not None
    task_id = onboard_data["first_task"]["id"]

    # 2. Start Task 1
    start_res = test_client.post(f'/api/v1/tasks/{task_id}/start', headers=headers)
    assert start_res.status_code == 200

    # 3. Complete Task 1 with valid code
    valid_code = (
        "import math\n\n"
        "def cosine_similarity(vec1, vec2):\n"
        "    dot = sum(a * b for a, b in zip(vec1, vec2))\n"
        "    norm1 = math.sqrt(sum(a * a for a in vec1))\n"
        "    norm2 = math.sqrt(sum(b * b for b in vec2))\n"
        "    if norm1 == 0 or norm2 == 0:\n"
        "        return 0.0\n"
        "    return round(dot / (norm1 * norm2), 4)\n"
    )
    comp_res = test_client.post(f'/api/v1/tasks/{task_id}/complete', json={
        "submitted_code": valid_code,
        "time_taken_seconds": 145
    }, headers=headers)
    assert comp_res.status_code == 200
    comp_data = comp_res.get_json()
    assert comp_data["status"] == "completed"
    assert comp_data["streak_count"] >= 1
    assert comp_data["is_primary_metric_achieved"] is True

    # 4. Duplicate task completion must be idempotent in event tracking
    comp_res2 = test_client.post(f'/api/v1/tasks/{task_id}/complete', json={
        "submitted_code": valid_code,
        "time_taken_seconds": 150
    }, headers=headers)
    assert comp_res2.status_code == 200

def test_guided_start_assessment_persistence(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "Guided Assessment Student"
    })
    assert res.status_code == 201
    token = res.get_json()["token"]
    user_id = res.get_json()["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}

    # Submit Guided Start
    guided_res = test_client.post('/api/v1/onboarding/guided-start', json={
        "career_goal": "Data Science",
        "experience_level": "Intermediate",
        "coding_experience_years": "1-3",
        "familiar_technologies": ["Python", "SQL", "Pandas"],
        "preferred_learning_style": "hands_on",
        "daily_goal_minutes": 30,
        "weekly_hours_commitment": 8
    }, headers=headers)
    assert guided_res.status_code == 200

    # Verify skill_assessment record in database
    assessment = db_session.query(SkillAssessment).filter_by(user_id=user_id).first()
    assert assessment is not None
    assert assessment.career_goal == "Data Science"
    assert "Pandas" in assessment.familiar_technologies

def test_experiment_analytics_calculations(test_client):
    # Test live analytics
    res_live = test_client.get('/api/v1/experiment/analytics?cohort=live')
    assert res_live.status_code == 200
    data_live = res_live.get_json()
    assert "experiment" in data_live
    assert "flagsmith" in data_live
    assert data_live["experiment"]["primary_metric"] == "first_task_completed"
    assert "time_to_first_task" in data_live["experiment"]["variant_a"]
    assert "time_to_first_task" in data_live["experiment"]["variant_b"]

    # Test simulated 500-user cohort
    res_sim = test_client.get('/api/v1/experiment/analytics?cohort=simulated')
    assert res_sim.status_code == 200
    data_sim = res_sim.get_json()
    assert data_sim["experiment"]["dataset_type"] == "simulated_cohort"
    assert data_sim["experiment"]["variant_a"]["sample_size"] == 500
    assert data_sim["experiment"]["variant_b"]["sample_size"] == 500
    assert data_sim["experiment"]["comparison"]["is_significant"] is True
    assert data_sim["experiment"]["sample_size_status"]["is_sufficient"] is True


def test_code_arena_validation(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "Validation Student"
    })
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Onboard
    onboard_res = test_client.post('/api/v1/onboarding/quick-start', json={"career_goal": "AI/ML"}, headers=headers)
    task_id = onboard_res.get_json()["first_task"]["id"]

    # 1. Valid code passes
    valid_code = (
        "import math\n\n"
        "def cosine_similarity(vec1, vec2):\n"
        "    dot = sum(a * b for a, b in zip(vec1, vec2))\n"
        "    norm1 = math.sqrt(sum(a * a for a in vec1))\n"
        "    norm2 = math.sqrt(sum(b * b for b in vec2))\n"
        "    if norm1 == 0 or norm2 == 0:\n"
        "        return 0.0\n"
        "    return round(dot / (norm1 * norm2), 4)\n"
    )
    val_res = test_client.post(f'/api/v1/tasks/{task_id}/validate', json={"code": valid_code}, headers=headers)
    assert val_res.status_code == 200
    val_data = val_res.get_json()
    assert val_data["all_passed"] is True
    assert len(val_data["tests"]) > 0

    # 2. Failing code returns all_passed: False
    failing_code = "def cosine_similarity(vec1, vec2):\n    return 0.0\n"
    fail_res = test_client.post(f'/api/v1/tasks/{task_id}/validate', json={"code": failing_code}, headers=headers)
    assert fail_res.status_code == 200
    fail_data = fail_res.get_json()
    assert fail_data["all_passed"] is False

    # 3. Forbidden code blocked by AST validator
    security_res = test_client.post(f'/api/v1/tasks/{task_id}/validate', json={"code": "import os\nos.system('echo test')"}, headers=headers)
    assert security_res.status_code == 200
    sec_data = security_res.get_json()
    assert sec_data["all_passed"] is False
    assert "Security restriction" in sec_data["error"]


def test_ai_input_length_guard(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "AI Guard Student"
    })
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Excessively long question (> 1000 chars)
    long_question = "A" * 1001
    ai_res = test_client.post('/api/v1/ai/explain', json={"question": long_question}, headers=headers)
    assert ai_res.status_code == 400
    assert "exceeds maximum allowed limit" in ai_res.get_json()["error"]

