import pytest
import json
from app import create_app
from app.database import db_session, Base, engine
from app.models.user import User
from app.models.experiment import ExperimentAssignment, ExperimentExposure, AnalyticsEvent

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
    email = "test_student_experiment@skillsprint.ai"
    # Clean up previous run if any
    existing = db_session.query(User).filter_by(email=email).first()
    if existing:
        db_session.delete(existing)
        db_session.commit()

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
    # Register a new user
    res = test_client.post('/api/v1/auth/register', json={
        "email": "exposure_test@skillsprint.ai",
        "password": "Password123!",
        "display_name": "Exposure Tester"
    })
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # First exposure
    exp_res1 = test_client.post('/api/v1/experiment/exposure', json={"step": "onboarding_view"}, headers=headers)
    assert exp_res1.status_code == 200
    assert exp_res1.get_json()["status"] == "recorded"

    # Second exposure should be idempotent
    exp_res2 = test_client.post('/api/v1/experiment/exposure', json={"step": "onboarding_view"}, headers=headers)
    assert exp_res2.status_code == 200
    assert exp_res2.get_json()["status"] == "already_exposed"

def test_onboarding_and_task_completion_lifecycle(test_client):
    # 1. Register student
    res = test_client.post('/api/v1/auth/register', json={
        "email": "lifecycle_student@skillsprint.ai",
        "password": "Password123!",
        "display_name": "Lifecycle Student"
    })
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Complete Quick Start onboarding
    onboard_res = test_client.post('/api/v1/onboarding/quick-start', json={"career_goal": "AI/ML"}, headers=headers)
    assert onboard_res.status_code == 200
    onboard_data = onboard_res.get_json()
    assert onboard_data["roadmap"] is not None
    assert onboard_data["first_task"] is not None
    task_id = onboard_data["first_task"]["id"]

    # 3. Start Task 1
    start_res = test_client.post(f'/api/v1/tasks/{task_id}/start', headers=headers)
    assert start_res.status_code == 200

    # 4. Complete Task 1
    comp_res = test_client.post(f'/api/v1/tasks/{task_id}/complete', json={
        "submitted_code": "def cosine_similarity(v1, v2): return 1.0",
        "time_taken_seconds": 145
    }, headers=headers)
    assert comp_res.status_code == 200
    comp_data = comp_res.get_json()
    assert comp_data["status"] == "completed"
    assert comp_data["streak_count"] >= 1
    assert comp_data["is_primary_metric_achieved"] is True

def test_experiment_analytics_calculations(test_client):
    # Test live analytics
    res_live = test_client.get('/api/v1/experiment/analytics?cohort=live')
    assert res_live.status_code == 200
    data_live = res_live.get_json()
    assert "experiment" in data_live
    assert "flagsmith" in data_live
    assert data_live["experiment"]["primary_metric"] == "first_task_completed"
    assert data_live["experiment"]["sample_size_status"]["is_sufficient"] is False # Low sample size warning active!

    # Test simulated 500-user cohort
    res_sim = test_client.get('/api/v1/experiment/analytics?cohort=simulated')
    assert res_sim.status_code == 200
    data_sim = res_sim.get_json()
    assert data_sim["experiment"]["dataset_type"] == "simulated_cohort"
    assert data_sim["experiment"]["variant_a"]["sample_size"] == 500
    assert data_sim["experiment"]["variant_b"]["sample_size"] == 500
    assert data_sim["experiment"]["comparison"]["is_significant"] is True
    assert data_sim["experiment"]["sample_size_status"]["is_sufficient"] is True
