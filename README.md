# SkillSprint AI
### Toggle Wars 2026 — Track 01: Test Something Real

> **SkillSprint AI** is a commercial-grade, production-style student learning platform that converts career ambitions into personalized technical roadmaps, daily coding challenges, and verifiable skill progression. It features a genuine, statistically rigorous product experiment powered by self-hosted **Flagsmith** multivariate feature flags.

---

## 1. Product Vision & Architecture

SkillSprint AI is engineered to commercial SaaS standards inspired by the design and interaction paradigms of **Linear**, **Stripe**, and **Vercel**. Rather than presenting generic video lectures or ordinary dashboards, the platform focuses on active learning velocity:

- **Personalized Engineering Roadmaps:** Structured 4-stage syllabi across 4 high-demand career tracks:
  1. *AI & Machine Learning* (NumPy vectorization, gradient descent, neural backprop, transformer attention)
  2. *Data Science & Statistics* (Pandas wrangling, IQR outlier filtering, hypothesis testing, XGBoost)
  3. *Full-Stack Web Systems* (React 19 lifecycle, browser event loop, REST architectures, PostgreSQL)
  4. *Python Systems Development* (Dunder protocols, context managers, LRU caches, AsyncIO concurrency)
- **Interactive Daily Coding Arena:** In-browser IDE split workspace with problem specifications, constraints, test case runners, time tracking, and confetti celebrations upon completion.
- **AI Learning Assistant (Gemini 2.5 Flash):** Server-side AI gateway providing conceptual breakdowns and progressive pedagogical hints without spoiling solutions.
- **Executive Student Cockpit:** Learning streak tracking with flame counter, 7-day commit activity heatmap, points, and syllabus completion meters.

---

## 2. Core Hackathon Experiment (Track 01)

The platform evaluates two distinct onboarding paradigms to answer a central product hypothesis:

> **Hypothesis:** While **Variant A (Quick Start)** will achieve higher initial onboarding completion due to minimal friction, **Variant B (Guided Start)** will yield a statistically significant higher **`first_task_completed`** conversion rate because diagnostic calibration creates psychological commitment and alignment with the initial challenge.

### Experiment Structure

| Parameter | Variant A — Quick Start (Control) | Variant B — Guided Start (Treatment) |
| :--- | :--- | :--- |
| **Philosophy** | Zero-friction instant momentum | Diagnostic calibration & buy-in |
| **Student Flow** | 1-click career goal selection $\rightarrow$ directly dropped into Task 1 | Career goal $\rightarrow$ 3 diagnostic questions (experience, time, style) $\rightarrow$ custom roadmap preview $\rightarrow$ Task 1 |
| **Flagsmith Flag** | `onboarding_flow_experiment` | `onboarding_flow_experiment` |
| **Variant Value** | `quick_start` (50% weight) | `guided_start` (50% weight) |
| **Primary Metric** | `first_task_completed` | `first_task_completed` |
| **Secondary Metric** | `onboarding_completed` | `onboarding_completed` |
| **Guardrails** | `first_task_started`, `time_to_first_task` | `first_task_started`, `time_to_first_task` |

### Experimentation Engineering Integrity
1. **Isolated Flagsmith Project:** A separate project named `SkillSprint AI` was created on the existing local Flagsmith server (`http://localhost:8000`). The pre-existing `FlagOps` project remains completely intact and untouched.
2. **Deterministic Identity Hashing:** Variant assignment is evaluated server-side via `flagsmith-python-sdk` using the user's unique identity (`user_{id}`). Once allocated, a student's variant remains permanent across sessions and devices.
3. **Idempotent Exposure Logging:** Exposures are captured via PostgreSQL unique constraints (`uq_user_exp_exposure` on `user_id, experiment_name, exposure_step`) preventing duplicate counting or intention-to-treat dilution.
4. **Statistical Rigor & Scientific Honesty:**
   - Evaluates two-proportion $Z$-scores, two-tailed $p$-values, and $95\%$ confidence intervals for $(p_B - p_A)$.
   - **No Fabricated Significance:** Under small hackathon sample sizes ($N < 380$ per variant), the UI explicitly issues an amber warning: *"Directional Observation (Sample Size Insufficient for Statistical Power)"* along with the calculated Minimum Detectable Effect (MDE).
   - **Dual Dataset Modes:** The Experiment Hub features a transparent toggle between **Live Production DB** (authentic real-time student entries) and a **500-User Simulated Cohort** (Monte Carlo model demonstrating large-scale asymptotic convergence without contaminating real records).

---

## 3. Technology Stack

- **Frontend:** React 19, Vite, Tailwind CSS v4, Lucide Icons, Recharts, Framer Motion, Canvas Confetti.
- **Backend:** Python 3.13, Flask REST API, Flask-JWT-Extended, Flask-Cors, SQLAlchemy, Werkzeug.
- **Database:** PostgreSQL (Docker container `skillsprint_postgres` on port 5432).
- **Experimentation Engine:** Flagsmith (Self-hosted on port 8000), `flagsmith` Python SDK 6.6.0.
- **AI Gateway:** Google Gemini 2.5 Flash via `google-genai` SDK with server-side prompt caching and static fallback.
- **Testing:** Pytest test suite for auth, flag evaluation, exposure idempotency, and statistical tests.

---

## 4. Quick Start & Execution

### Prerequisites
- Docker Desktop running on macOS/Linux.
- Python 3.13 and Node.js 20+ installed.

### One-Command Launch
```bash
./start.sh
```

This automated script:
1. Verifies/starts the `skillsprint_postgres` Docker container on port 5432.
2. Verifies the local Flagsmith server at `http://localhost:8000`.
3. Starts the Flask backend API on `http://localhost:5001`.
4. Starts the Vite frontend application on `http://localhost:5173`.

### Access Points
- **Web Application:** [http://localhost:5173](http://localhost:5173)
- **Backend API Health:** [http://localhost:5001/health](http://localhost:5001/health)
- **Live Experiment Telemetry:** [http://localhost:5001/api/v1/experiment/analytics](http://localhost:5001/api/v1/experiment/analytics)
- **Flagsmith Management Console:** [http://localhost:8000](http://localhost:8000)

---

## 5. Automated Test Verification

Run the test suite:
```bash
cd backend
PYTHONPATH=. venv/bin/pytest tests/test_backend.py -v
```

### Verified Test Results
```text
tests/test_backend.py::test_health_check PASSED                          [ 20%]
tests/test_backend.py::test_user_registration_and_experiment_assignment PASSED [ 40%]
tests/test_backend.py::test_exposure_logging_idempotency PASSED          [ 60%]
tests/test_backend.py::test_onboarding_and_task_completion_lifecycle PASSED [ 80%]
tests/test_backend.py::test_experiment_analytics_calculations PASSED     [100%]

============================== 5 passed in 1.44s ===============================
```

---

## 6. API Reference

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/v1/auth/register` | `POST` | Registers student, evaluates Flagsmith variant, returns JWT |
| `/api/v1/auth/login` | `POST` | Authenticates student, returns session + assigned variant |
| `/api/v1/auth/me` | `GET` | Returns authenticated student profile, streak, and flags |
| `/api/v1/experiment/variant` | `GET` | Evaluates assigned variant from Flagsmith SDK |
| `/api/v1/experiment/exposure` | `POST` | Idempotently records exposure to onboarding variant |
| `/api/v1/experiment/analytics` | `GET` | Returns conversion rates, Z-scores, p-values, 95% CIs (`?cohort=live\|simulated`) |
| `/api/v1/onboarding/quick-start` | `POST` | Executes Variant A (1-click goal selection $\rightarrow$ Task 1) |
| `/api/v1/onboarding/guided-start` | `POST` | Executes Variant B (Diagnostic assessment $\rightarrow$ tailored Task 1) |
| `/api/v1/dashboard/summary` | `GET` | Returns streak, points, roadmap stage, 7-day activity matrix |
| `/api/v1/tasks/today` | `GET` | Returns today's tasks and student completion statuses |
| `/api/v1/tasks/<id>/start` | `POST` | Starts task, logs `first_task_started` |
| `/api/v1/tasks/<id>/complete` | `POST` | Validates submission, increments streak, logs `first_task_completed` |
| `/api/v1/ai/explain` | `POST` | Gemini 2.5 Flash conceptual explanation |
| `/api/v1/ai/hint` | `POST` | Gemini 2.5 Flash progressive coding hint |
