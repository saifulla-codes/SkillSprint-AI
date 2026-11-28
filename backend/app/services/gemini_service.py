import os
import logging
from app.config import Config

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        self.api_key = Config.GEMINI_API_KEY
        self._client = None
        self._init_client()

    def _init_client(self):
        if self.api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Gemini API client initialized successfully.")
            except Exception as e:
                logger.warning(f"Could not initialize Gemini Client: {e}")
                self._client = None

    def explain_concept(self, task_title: str, question: str, career_goal: str = "AI/ML") -> dict:
        """
        Generates an architectural and intuitive pedagogical explanation for a learning concept.
        """
        if self._client:
            try:
                prompt = (
                    f"You are the senior technical tutor for SkillSprint AI, an elite EdTech platform.\n"
                    f"Career Track: {career_goal}\n"
                    f"Related Task: {task_title}\n"
                    f"Student Question: {question}\n\n"
                    "Provide a crisp, clear, Senior Engineer level pedagogical explanation. "
                    "Use 2 to 3 concise bullet points, mention real-world industry application, and show a minimal code snippet."
                )
                response = self._client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                return {
                    "source": "gemini-2.5-flash",
                    "explanation": response.text
                }
            except Exception as e:
                logger.warning(f"Gemini API call failed: {e}. Falling back to structured response.")

        # Structured pedagogical fallback
        return {
            "source": "curated_tutor_engine",
            "explanation": (
                f"### Core Concept Breakdown: {task_title}\n\n"
                f"**1. Theoretical Foundation:**\n"
                f"When working in {career_goal}, this operation forms the fundamental mathematical building block. "
                "For vector similarity, the dot product measures the projection of one vector onto another, while the magnitude normalization "
                "ensures scale-invariance (bounding output between -1.0 and 1.0).\n\n"
                "**2. Industry Relevance:**\n"
                "Used in modern Vector Databases (like Pinecone, Qdrant, Chroma) to retrieve semantic embeddings for LLMs and RAG architectures.\n\n"
                "**3. Implementation Tip:**\n"
                "Avoid iterative loops in large-scale production; use vectorized SIMD operations via NumPy (`np.dot(a, b) / (norm_a * norm_b)`)."
            )
        }

    def get_task_hint(self, task_title: str, instructions: str, submitted_code: str = "", current_error: str = "") -> dict:
        """
        Generates a progressive pedagogical hint without giving away the entire solution.
        """
        if self._client:
            try:
                prompt = (
                    f"You are an AI coding coach on SkillSprint AI.\n"
                    f"Task: {task_title}\n"
                    f"Instructions: {instructions}\n"
                    f"Student Code:\n{submitted_code}\n"
                    f"Error/Feedback:\n{current_error}\n\n"
                    "Give ONE specific, encouraging hint that points out the next logical step without writing the whole solution."
                )
                response = self._client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                return {
                    "source": "gemini-2.5-flash",
                    "hint": response.text
                }
            except Exception as e:
                logger.warning(f"Gemini hint failed: {e}. Using fallback.")

        # Progressive hint fallback based on task context
        return {
            "source": "curated_tutor_engine",
            "hint": (
                "**Pedagogical Hint:**\n"
                "1. Break the calculation into 3 components: the dot product (`sum(a * b)`), the magnitude of vector 1 (`sqrt(sum(a^2))`), "
                "and the magnitude of vector 2 (`sqrt(sum(b^2))`).\n"
                "2. Remember to guard against zero-division if either vector norm is 0.0!"
            )
        }

    def analyze_skill_gaps(self, career_goal: str, experience_level: str = "Beginner",
                           familiar_tech: list = None, completed_milestones: list = None,
                           pending_milestones: list = None, completed_tasks: list = None) -> dict:
        """
        Feature 2: AI Skill Gap Analyzer.
        Synthesizes student assessment data, completed tasks, and roadmap milestones
        to identify competencies, actionable skill gaps, and next sprint priorities.
        Uses Gemini 2.5 Flash when available with robust curriculum-mapped fallback.
        """
        familiar_tech = familiar_tech or []
        completed_milestones = completed_milestones or []
        pending_milestones = pending_milestones or []
        completed_tasks = completed_tasks or []

        if self._client:
            try:
                import json
                prompt = (
                    f"You are the Lead Technical Architect and AI Career Diagnostic Coach for SkillSprint AI.\n"
                    f"Student Career Track: {career_goal}\n"
                    f"Diagnosed Experience Level: {experience_level}\n"
                    f"Familiar Technologies: {', '.join(familiar_tech) if familiar_tech else 'None specified'}\n"
                    f"Completed Milestones: {', '.join(completed_milestones) if completed_milestones else 'None yet'}\n"
                    f"Pending Milestones: {', '.join(pending_milestones) if pending_milestones else 'All'}\n"
                    f"Completed Challenges: {len(completed_tasks)} tasks solved\n\n"
                    "Perform an objective, senior-level skill gap analysis. Return ONLY valid JSON in this exact structure:\n"
                    "{\n"
                    '  "summary": "2 concise sentences summarizing the student\'s readiness trajectory",\n'
                    '  "primary_focus_gap": {\n'
                    '    "topic": "Name of single most critical skill gap to address next",\n'
                    '    "urgency": "High",\n'
                    '    "rationale": "Why this specific gap is essential for industry engineering readiness"\n'
                    '  },\n'
                    '  "competencies": [\n'
                    '    {\n'
                    '      "name": "Competency area name",\n'
                    '      "status": "proficient" | "in_progress" | "gap",\n'
                    '      "coverage_percentage": 10-100,\n'
                    '      "evidence": "Factual basis referencing their completed work or pending roadmap milestones"\n'
                    '    }\n'
                    '  ],\n'
                    '  "recommended_actions": [\n'
                    '    {\n'
                    '      "title": "Action title",\n'
                    '      "action_type": "coding_task" | "conceptual_study",\n'
                    '      "description": "Specific non-judgmental guidance",\n'
                    '      "estimated_minutes": 15\n'
                    '    }\n'
                    '  ]\n'
                    "}"
                )
                response = self._client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                raw_text = response.text.strip()
                # Clean code fences if returned
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.startswith("```"):
                    raw_text = raw_text[3:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                parsed = json.loads(raw_text.strip())
                parsed["source"] = "gemini-2.5-flash"
                parsed["career_goal"] = career_goal
                parsed["experience_level"] = experience_level
                parsed["disclaimer"] = "Skill gap guidance is advisory based on current roadmap completion and diagnostic inputs. It is intended to guide self-directed study and does not constitute formal certification."
                return parsed
            except Exception as e:
                logger.warning(f"Gemini skill gap analysis failed: {e}. Utilizing curated diagnostic engine.")

        # Curated Curriculum-Mapped Diagnostic Engine (Deterministic Fallback)
        track_matrix = {
            "AI/ML": {
                "competencies": [
                    {"name": "Linear Algebra & Vectorization", "stage": 1, "topic": "NumPy vector math & cosine similarity"},
                    {"name": "Loss Optimization & Gradient Descent", "stage": 2, "topic": "Sigmoid activation & binary cross-entropy"},
                    {"name": "Deep Learning & Neural Backpropagation", "stage": 3, "topic": "PyTorch tensors & gradient graphs"},
                    {"name": "Generative AI & Transformer Architectures", "stage": 4, "topic": "Multi-head attention & LLM inference"}
                ],
                "primary_gap_candidate": "Loss Optimization & Binary Cross-Entropy",
                "next_action": "Complete Task 2: Implement Sigmoid Activation & Binary Cross-Entropy Loss"
            },
            "Data Science": {
                "competencies": [
                    {"name": "Data Wrangling & Indexing with Pandas", "stage": 1, "topic": "DataFrames, boolean indexing & groupby aggregations"},
                    {"name": "Statistical Outlier Detection & Cleaning", "stage": 2, "topic": "IQR outlier filtering & robust scaling"},
                    {"name": "Hypothesis Testing & A/B Experimentation", "stage": 3, "topic": "Two-proportion Z-tests, p-values & statistical power"},
                    {"name": "Supervised Machine Learning & Ensembles", "stage": 4, "topic": "Gradient boosted trees (XGBoost) & cross-validation"}
                ],
                "primary_gap_candidate": "Statistical Outlier Detection & Robust Scaling",
                "next_action": "Complete Task: IQR Outlier Filter and Robust Feature Scaling"
            },
            "Web Development": {
                "competencies": [
                    {"name": "Modern React & Browser Concurrency", "stage": 1, "topic": "React 19 hooks, virtual DOM & microtask loop"},
                    {"name": "RESTful Systems & Token Authentication", "stage": 2, "topic": "JWT security, refresh mechanics & CORS"},
                    {"name": "Relational Data Modeling & PostgreSQL", "stage": 3, "topic": "Relational schema design, indexes & ACID transactions"},
                    {"name": "Full-Stack System Architecture & Deployment", "stage": 4, "topic": "Containerization, reverse proxies & caching"}
                ],
                "primary_gap_candidate": "Relational Schema Design & ACID Isolation",
                "next_action": "Complete Task: Relational Database Modeling and Index Optimization"
            },
            "Python Development": {
                "competencies": [
                    {"name": "Python Dunder Data Model & Protocols", "stage": 1, "topic": "Object model protocols, context managers & hash tables"},
                    {"name": "Structural Typing & Decorator Patterns", "stage": 2, "topic": "Type hints, memoization & runtime validation"},
                    {"name": "Asynchronous Concurrency & AsyncIO", "stage": 3, "topic": "Coroutines, event loops & non-blocking I/O"},
                    {"name": "Systems Architecture & Microservices", "stage": 4, "topic": "Production service architecture & package distribution"}
                ],
                "primary_gap_candidate": "Asynchronous Concurrency & AsyncIO Event Loops",
                "next_action": "Complete Task: Implement an LRU Cache with O(1) Operations"
            }
        }

        track_info = track_matrix.get(career_goal, track_matrix["AI/ML"])
        has_completed_tasks = len(completed_tasks) > 0
        has_completed_milestones = len(completed_milestones) > 0

        competency_results = []
        for c in track_info["competencies"]:
            stage_num = c["stage"]
            if stage_num == 1:
                if has_completed_tasks or has_completed_milestones:
                    status = "proficient"
                    cov = 85
                    evidence = f"Completed foundational exercises in {c['topic']}."
                else:
                    status = "in_progress"
                    cov = 25
                    evidence = f"Active first milestone in syllabus; initial challenge pending."
            elif stage_num == 2:
                if has_completed_tasks:
                    status = "in_progress"
                    cov = 45
                    evidence = f"Upcoming milestone in {c['topic']}; next recommended coding sprint."
                else:
                    status = "gap"
                    cov = 0
                    evidence = f"Stage 2 milestone; prerequisite foundational challenge not yet solved."
            else:
                status = "gap"
                cov = 0
                evidence = f"Advanced curriculum stage; scheduled following Stage 1 & 2 mastery."

            competency_results.append({
                "name": c["name"],
                "status": status,
                "coverage_percentage": cov,
                "evidence": evidence
            })

        summary_text = (
            f"You are actively calibrating toward the {career_goal} engineering profile at the {experience_level} level. "
            f"With {len(completed_tasks)} challenge(s) completed and {len(completed_milestones)} milestone(s) achieved, "
            f"your foundational skills are established, and the primary growth area lies in {track_info['primary_gap_candidate']}."
            if has_completed_tasks else
            f"Welcome to the {career_goal} sprint track. As a {experience_level} engineer, your curriculum is structured to "
            f"build from {track_info['competencies'][0]['name']} through advanced systems. Begin with the Stage 1 challenge to establish your diagnostic baseline."
        )

        return {
            "source": "curated_diagnostic_engine",
            "career_goal": career_goal,
            "experience_level": experience_level,
            "summary": summary_text,
            "primary_focus_gap": {
                "topic": track_info["primary_gap_candidate"],
                "urgency": "High",
                "rationale": f"Mastery of {track_info['primary_gap_candidate']} is a core industry prerequisite for {career_goal} engineers."
            },
            "competencies": competency_results,
            "recommended_actions": [
                {
                    "title": track_info["next_action"],
                    "action_type": "coding_task",
                    "description": f"Targeted hands-on coding challenge to close the identified gap in {track_info['primary_gap_candidate']}.",
                    "estimated_minutes": 15
                },
                {
                    "title": f"Review Core Design Patterns for {career_goal}",
                    "action_type": "conceptual_study",
                    "description": "Deepen architectural intuition using the Gemini AI Tutor drawer.",
                    "estimated_minutes": 10
                }
            ],
            "disclaimer": "Skill gap guidance is advisory based on current roadmap completion and diagnostic inputs. It is intended to guide self-directed study and does not constitute formal certification."
        }

gemini_service = GeminiService()
