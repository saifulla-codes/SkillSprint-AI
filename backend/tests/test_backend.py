import pytest
import uuid
from datetime import datetime, timezone, timedelta, date
from app import create_app
from app.database import db_session
from app.models.experiment import ExperimentAssignment, ExperimentExposure, AnalyticsEvent
from app.models.roadmap import SkillAssessment
from app.models.user import User, UserProfile
from app.models.task import DailyTask, UserTaskCompletion
from app.utils.timezone import to_local_date, get_current_local_date, to_local_datetime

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


def test_90d_learning_activity_heatmap(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "Heatmap Student",
        "career_goal": "AI/ML"
    })
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Onboard
    onboard_res = test_client.post('/api/v1/onboarding/quick-start', json={"career_goal": "AI/ML"}, headers=headers)
    task_id = onboard_res.get_json()["first_task"]["id"]

    # 1. Check heatmap before any completions
    summary_pre = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()
    assert "heatmap_90d" in summary_pre
    h_pre = summary_pre["heatmap_90d"]
    assert len(h_pre["days"]) == 90
    assert h_pre["total_completions"] == 0
    assert h_pre["total_active_days"] == 0

    # 2. Complete Task 1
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
    test_client.post(f'/api/v1/tasks/{task_id}/complete', json={
        "submitted_code": valid_code,
        "time_taken_seconds": 90
    }, headers=headers)

    # 3. Check heatmap post-completion
    summary_post = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()
    h_post = summary_post["heatmap_90d"]
    assert h_post["total_completions"] == 1
    assert h_post["total_active_days"] == 1
    today_cell = h_post["days"][-1]
    assert today_cell["count"] == 1
    assert today_cell["level"] == 1
    assert today_cell["points"] == 50


def test_ai_skill_gap_analyzer(test_client):
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "SkillGap Student",
        "career_goal": "AI/ML"
    })
    token = res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Skill gap before completing tasks (new user baseline)
    gap_pre = test_client.get('/api/v1/ai/skill-gap', headers=headers)
    assert gap_pre.status_code == 200
    data_pre = gap_pre.get_json()
    assert "summary" in data_pre
    assert "primary_focus_gap" in data_pre
    assert "competencies" in data_pre
    assert len(data_pre["competencies"]) == 4
    assert "recommended_actions" in data_pre
    assert "disclaimer" in data_pre
    assert data_pre["career_goal"] == "AI/ML"

    # 2. Onboard and complete task 1
    onboard_res = test_client.post('/api/v1/onboarding/quick-start', json={"career_goal": "AI/ML"}, headers=headers)
    task_id = onboard_res.get_json()["first_task"]["id"]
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
    test_client.post(f'/api/v1/tasks/{task_id}/complete', json={"submitted_code": valid_code}, headers=headers)

    # 3. Skill gap after completing task 1 reflects progression
    gap_post = test_client.get('/api/v1/ai/skill-gap', headers=headers)
    assert gap_post.status_code == 200
    data_post = gap_post.get_json()
    comp1 = data_post["competencies"][0]
    assert comp1["status"] == "proficient"
    assert comp1["coverage_percentage"] >= 80


def test_streak_consistency_and_lapse_scenarios(test_client):
    """
    Focused Dashboard Consistency & Streak Regression Test:
    1. Test a new user with no activity (streak == 0).
    2. Test a user with activity today (streak == 1, 50 pts, 1 active day).
    3. Test a user whose last activity was yesterday (streak == 1, still alive).
    4. Test a user whose last activity was 2+ days ago (streak == 0, lapsed).
    5. Verify /auth/me and /dashboard/summary return identical streak and points in all scenarios.
    6. Verify points, completed tasks, and heatmap data remain intact when streak lapses.
    7. Verify date and timezone consistency (UTC-anchored calendar arithmetic).
    """
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    reg_res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "Consistency Audit User",
        "career_goal": "AI/ML"
    })
    token = reg_res.get_json()["token"]
    user_id = reg_res.get_json()["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}

    today = get_current_local_date()

    # --- Scenario 4: New user with no activity ---
    me_res = test_client.get('/api/v1/auth/me', headers=headers)
    dash_res = test_client.get('/api/v1/dashboard/summary', headers=headers)
    assert me_res.status_code == 200
    assert dash_res.status_code == 200

    me_data = me_res.get_json()
    dash_data = dash_res.get_json()

    # Parity check: Nav (/auth/me) and Cockpit (/dashboard/summary)
    assert me_data["user"]["profile"]["streak_count"] == 0
    assert dash_data["profile"]["streak_count"] == 0
    assert me_data["user"]["profile"]["streak_count"] == dash_data["profile"]["streak_count"]
    assert dash_data["streak_flame_active"] is False
    assert dash_data["profile"]["total_points"] == 0
    assert dash_data["completed_today_count"] == 0
    assert dash_data["heatmap_90d"]["total_active_days"] == 0
    assert dash_data["heatmap_90d"]["total_completions"] == 0

    # --- Scenario 1: User with activity today ---
    onboard_res = test_client.post('/api/v1/onboarding/quick-start', json={"career_goal": "AI/ML"}, headers=headers)
    task_id = onboard_res.get_json()["first_task"]["id"]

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
    complete_res = test_client.post(f'/api/v1/tasks/{task_id}/complete', json={
        "submitted_code": valid_code,
        "time_taken_seconds": 65
    }, headers=headers)
    assert complete_res.status_code == 200
    c_data = complete_res.get_json()
    assert c_data["points_awarded"] == 50
    assert c_data["total_points"] == 50
    assert c_data["streak_count"] == 1

    # Verify /auth/me and /dashboard/summary after activity today
    me_post = test_client.get('/api/v1/auth/me', headers=headers).get_json()
    dash_post = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()

    # Strict parity
    assert me_post["user"]["profile"]["streak_count"] == 1
    assert dash_post["profile"]["streak_count"] == 1
    assert me_post["user"]["profile"]["streak_count"] == dash_post["profile"]["streak_count"]
    assert me_post["user"]["profile"]["total_points"] == 50
    assert dash_post["profile"]["total_points"] == 50
    assert me_post["user"]["profile"]["total_points"] == dash_post["profile"]["total_points"]

    assert dash_post["streak_flame_active"] is True
    assert dash_post["completed_today_count"] == 1
    assert dash_post["roadmap"]["progress_percentage"] == 25
    assert dash_post["heatmap_90d"]["total_active_days"] == 1
    assert dash_post["heatmap_90d"]["total_completions"] == 1

    # --- Scenario 2: User whose last activity was yesterday ---
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    profile.last_active_date = today - timedelta(days=1)
    profile.streak_count = 1
    db_session.commit()

    me_yest = test_client.get('/api/v1/auth/me', headers=headers).get_json()
    dash_yest = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()

    assert me_yest["user"]["profile"]["streak_count"] == 1
    assert dash_yest["profile"]["streak_count"] == 1
    assert me_yest["user"]["profile"]["streak_count"] == dash_yest["profile"]["streak_count"]
    assert dash_yest["streak_flame_active"] is True
    # Points unchanged
    assert me_yest["user"]["profile"]["total_points"] == 50
    assert dash_yest["profile"]["total_points"] == 50

    # --- Scenario 3: User whose last activity was two or more days ago (streak lapsed) ---
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    profile.last_active_date = today - timedelta(days=2)
    profile.streak_count = 1
    db_session.commit()

    me_lapsed = test_client.get('/api/v1/auth/me', headers=headers).get_json()
    dash_lapsed = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()

    # Streak is lapsed (0), but strictly identical across navigation and cockpit
    assert me_lapsed["user"]["profile"]["streak_count"] == 0
    assert dash_lapsed["profile"]["streak_count"] == 0
    assert me_lapsed["user"]["profile"]["streak_count"] == dash_lapsed["profile"]["streak_count"]
    assert dash_lapsed["streak_flame_active"] is False

    # CRITICAL: Points, roadmap progress, completed tasks and heatmap records remain UNCHANGED
    assert me_lapsed["user"]["profile"]["total_points"] == 50
    assert dash_lapsed["profile"]["total_points"] == 50
    assert dash_lapsed["roadmap"]["progress_percentage"] == 25
    assert dash_lapsed["heatmap_90d"]["total_completions"] == 1
    assert dash_lapsed["heatmap_90d"]["total_active_days"] == 1

    # --- Midnight boundary check: Test activity spanning UTC midnight ---
    # User completes another task on next day -> streak should increment from 1 to 2
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    profile.last_active_date = today - timedelta(days=1)
    profile.streak_count = 1
    profile.record_activity(active_date=today)
    db_session.commit()

    assert profile.current_streak == 2
    me_midnight = test_client.get('/api/v1/auth/me', headers=headers).get_json()
    dash_midnight = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()
    assert me_midnight["user"]["profile"]["streak_count"] == 2
    assert dash_midnight["profile"]["streak_count"] == 2


def test_ist_midnight_boundary_separate_days(test_client):
    """
    Requirement 3: Verify activity at 11:45 PM IST and 12:15 AM IST
    (just 30 minutes apart across midnight IST) are treated as separate calendar days,
    incrementing streak from 1 to 2 and creating two distinct active days in the heatmap.
    Also verify timezone-aware and timezone-naive handling safety.
    """
    # 1. 11:45 PM IST on Nov 21 = 18:15 UTC on Nov 21
    dt_1145_pm_utc = datetime(2026, 11, 21, 18, 15, tzinfo=timezone.utc)
    # 2. 12:15 AM IST on Nov 22 = 18:45 UTC on Nov 21 (only 30 mins later)
    dt_0015_am_utc = datetime(2026, 11, 21, 18, 45, tzinfo=timezone.utc)

    # Verify to_local_date converts both to consecutive local days (Asia/Kolkata)
    date_1 = to_local_date(dt_1145_pm_utc)
    date_2 = to_local_date(dt_0015_am_utc)

    assert date_1 == date(2026, 11, 21)
    assert date_2 == date(2026, 11, 22)
    assert date_1 != date_2
    assert (date_2 - date_1).days == 1

    # Safe timezone-naive handling verification
    naive_dt = datetime(2026, 11, 21, 18, 45)  # Naive without tzinfo
    assert naive_dt.tzinfo is None
    date_naive = to_local_date(naive_dt)
    assert date_naive == date(2026, 11, 22)  # Assumed UTC, converted to IST successfully without crash

    # Register isolated user
    email = f"test_{uuid.uuid4().hex[:8]}@skillsprint.ai"
    reg_res = test_client.post('/api/v1/auth/register', json={
        "email": email,
        "password": "Password123!",
        "display_name": "IST Midnight Student",
        "career_goal": "AI/ML"
    })
    token = reg_res.get_json()["token"]
    user_id = reg_res.get_json()["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}

    # First activity at 11:45 PM IST on Nov 21
    profile = db_session.query(UserProfile).filter_by(user_id=user_id).first()
    profile.record_activity(active_date=date_1)
    db_session.commit()

    assert profile.streak_count == 1
    assert profile.last_active_date == date(2026, 11, 21)

    # Second activity at 12:15 AM IST on Nov 22 (next calendar day in IST)
    profile.record_activity(active_date=date_2)
    db_session.commit()

    # Streak MUST increment to 2 because it is the next local calendar day!
    assert profile.streak_count == 2
    assert profile.last_active_date == date(2026, 11, 22)

    # Verify heatmap representation for both timestamps
    # Insert completed tasks with these UTC timestamps into PostgreSQL
    t1 = UserTaskCompletion(
        user_id=user_id,
        task_id=1,
        status="completed",
        points_earned=50,
        completed_at=dt_1145_pm_utc
    )
    t2 = UserTaskCompletion(
        user_id=user_id,
        task_id=2,
        status="completed",
        points_earned=50,
        completed_at=dt_0015_am_utc
    )
    db_session.add_all([t1, t2])
    profile.total_points = 100
    db_session.commit()

    dash_summary = test_client.get('/api/v1/dashboard/summary', headers=headers).get_json()
    heatmap = dash_summary["heatmap_90d"]

    # Verify both dates appear distinctly in the heatmap
    day_map = {d["date"]: d for d in heatmap["days"]}
    assert "2026-11-21" in day_map
    assert "2026-11-22" in day_map

    # Each belongs to its own separate calendar day
    assert day_map["2026-11-21"]["count"] == 1
    assert day_map["2026-11-21"]["points"] == 50
    assert day_map["2026-11-22"]["count"] == 1
    assert day_map["2026-11-22"]["points"] == 50
