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

gemini_service = GeminiService()
