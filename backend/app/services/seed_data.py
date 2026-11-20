import logging
from app.database import db_session
from app.models.task import DailyTask
from app.models.roadmap import LearningRoadmap, RoadmapMilestone

logger = logging.getLogger(__name__)

CURRICULUM_TEMPLATES = {
    "AI/ML": {
        "title": "Artificial Intelligence & Machine Learning Architect",
        "description": "Master foundational linear algebra, neural network architectures, and modern transformer-based LLMs.",
        "milestones": [
            {
                "stage": 1,
                "title": "Python for Numerical Computing & Vectorization",
                "description": "Understand NumPy arrays, vectorized tensor operations, and broadcasting rules.",
                "skills": ["NumPy", "Vectorization", "Linear Algebra basics"]
            },
            {
                "stage": 2,
                "title": "Classical Machine Learning & Loss Optimization",
                "description": "Implement linear/logistic regression, cost function minimization, and gradient descent.",
                "skills": ["Scikit-Learn", "Gradient Descent", "Cross-Validation"]
            },
            {
                "stage": 3,
                "title": "Deep Neural Networks & Backpropagation",
                "description": "Build multi-layer perceptrons, activation functions (ReLU, GELU), and backprop calculation.",
                "skills": ["PyTorch", "Backpropagation", "Loss Functions"]
            },
            {
                "stage": 4,
                "title": "Generative AI, Transformers & Attention",
                "description": "Implement scaled dot-product attention, positional encodings, and prompt fine-tuning.",
                "skills": ["Transformers", "Self-Attention", "LLM Inference"]
            }
        ],
        "tasks": [
            {
                "is_first_task": True,
                "title": "Vectorized Dot Product & Cosine Similarity",
                "description": "In modern machine learning and embedding search, computing the cosine similarity between feature vectors is fundamental.",
                "instructions": "Implement `cosine_similarity(vec1, vec2)` in Python. The function takes two numeric lists and returns their cosine similarity rounded to 4 decimal places. Formula: (A · B) / (||A|| * ||B||). If both vectors have zero norm, return 0.0.",
                "difficulty": "Beginner",
                "estimated_minutes": 10,
                "points": 50,
                "starter_code": "def cosine_similarity(vec1, vec2):\n    # Write your solution here\n    pass\n",
                "solution_code": "import math\n\ndef cosine_similarity(vec1, vec2):\n    dot = sum(a * b for a, b in zip(vec1, vec2))\n    norm1 = math.sqrt(sum(a * a for a in vec1))\n    norm2 = math.sqrt(sum(b * b for b in vec2))\n    if norm1 == 0 or norm2 == 0:\n        return 0.0\n    return round(dot / (norm1 * norm2), 4)\n",
                "test_cases": [
                    {"input": "([1, 2, 3], [1, 2, 3])", "expected": "1.0", "description": "Identical vectors"},
                    {"input": "([1, 0], [0, 1])", "expected": "0.0", "description": "Orthogonal vectors"},
                    {"input": "([3, 4], [4, 3])", "expected": "0.96", "description": "Standard 2D vectors"}
                ]
            },
            {
                "is_first_task": False,
                "title": "Implement Sigmoid Activation & Binary Cross-Entropy",
                "description": "Binary classification networks utilize the sigmoid activation function to map real-valued logits to probabilities [0, 1].",
                "instructions": "Implement `sigmoid(x)` and `bce_loss(y_true, y_pred)`. Clamp predictions to prevent log(0) errors.",
                "difficulty": "Intermediate",
                "estimated_minutes": 15,
                "points": 75,
                "starter_code": "import math\n\ndef sigmoid(x):\n    pass\n\ndef bce_loss(y_true, y_pred):\n    pass\n",
                "solution_code": "import math\n\ndef sigmoid(x):\n    return round(1.0 / (1.0 + math.exp(-x)), 4)\n\ndef bce_loss(y_true, y_pred):\n    eps = 1e-15\n    total = 0.0\n    for y, p in zip(y_true, y_pred):\n        p_clamped = max(min(p, 1 - eps), eps)\n        total += y * math.log(p_clamped) + (1 - y) * math.log(1 - p_clamped)\n    return round(-total / len(y_true), 4)\n",
                "test_cases": [
                    {"input": "(0)", "expected": "0.5", "description": "Sigmoid zero input"},
                    {"input": "([1, 0], [0.9, 0.1])", "expected": "0.1054", "description": "BCE confident prediction"}
                ]
            }
        ]
    },
    "Data Science": {
        "title": "Data Science & Statistical Modeling Specialist",
        "description": "Extract empirical insights from complex datasets using robust statistical inference and predictive models.",
        "milestones": [
            {
                "stage": 1,
                "title": "Data Cleaning & Statistical Summaries",
                "description": "Identify missing values, detect outliers using IQR, and compute robust location estimates.",
                "skills": ["Pandas", "Descriptive Statistics", "Data Wrangling"]
            },
            {
                "stage": 2,
                "title": "Exploratory Visual Analysis & Distributions",
                "description": "Construct probability density functions, histograms, and correlation heatmaps.",
                "skills": ["Seaborn", "Matplotlib", "Distributions"]
            },
            {
                "stage": 3,
                "title": "Hypothesis Testing & Statistical Inference",
                "description": "Conduct Student's t-tests, Mann-Whitney U tests, and ANOVA with family-wise error control.",
                "skills": ["Hypothesis Testing", "p-values", "A/B Testing Foundations"]
            },
            {
                "stage": 4,
                "title": "Feature Engineering & Ensemble Models",
                "description": "Perform target encoding, interaction features, and train gradient-boosted trees (XGBoost).",
                "skills": ["Feature Engineering", "XGBoost", "Model Evaluation"]
            }
        ],
        "tasks": [
            {
                "is_first_task": True,
                "title": "Interquartile Range (IQR) Outlier Detector",
                "description": "Outliers skew sample statistics like mean and variance. The IQR filtering method provides a distribution-free baseline.",
                "instructions": "Implement `detect_outliers(data)`. Calculate Q1 (25th percentile) and Q3 (75th percentile). Lower bound = Q1 - 1.5 * IQR, Upper bound = Q3 + 1.5 * IQR. Return a sorted list of all outlier numbers.",
                "difficulty": "Beginner",
                "estimated_minutes": 10,
                "points": 50,
                "starter_code": "def detect_outliers(data):\n    # Write your solution here\n    pass\n",
                "solution_code": "import numpy as np\n\ndef detect_outliers(data):\n    if len(data) < 4:\n        return []\n    q1 = np.percentile(data, 25)\n    q3 = np.percentile(data, 75)\n    iqr = q3 - q1\n    lower = q1 - 1.5 * iqr\n    upper = q3 + 1.5 * iqr\n    outliers = [x for x in data if x < lower or x > upper]\n    return sorted(outliers)\n",
                "test_cases": [
                    {"input": "([10, 12, 12, 13, 12, 11, 100])", "expected": "[100]", "description": "Single high outlier"},
                    {"input": "([1, 2, 3, 4, 5])", "expected": "[]", "description": "Normal sequence without outliers"}
                ]
            }
        ]
    },
    "Web Development": {
        "title": "Full-Stack Web Systems Engineer",
        "description": "Build high-performance, accessible, and reactive web applications using modern full-stack architectures.",
        "milestones": [
            {
                "stage": 1,
                "title": "DOM Manipulation, State & Event Loop",
                "description": "Master asynchronous JavaScript (Promises, async/await), closures, and browser rendering phases.",
                "skills": ["JavaScript ES6+", "Event Loop", "DOM APIs"]
            },
            {
                "stage": 2,
                "title": "React Component Lifecycle & Hooks Architecture",
                "description": "Design custom hooks, memoization strategies (useMemo, useCallback), and reducer pipelines.",
                "skills": ["React 19", "State Management", "Tailwind CSS"]
            },
            {
                "stage": 3,
                "title": "REST API Design & Secure Session Auth",
                "description": "Construct stateless REST endpoints, CORS policies, JWT rotation, and rate limiters.",
                "skills": ["Node/Flask", "JWT Auth", "REST Best Practices"]
            },
            {
                "stage": 4,
                "title": "Database Optimization & Production Deployments",
                "description": "Optimize SQL query plans, implement Redis cache tiers, and configure CI/CD pipelines.",
                "skills": ["PostgreSQL Indexing", "Docker", "Vercel / Cloud Deployment"]
            }
        ],
        "tasks": [
            {
                "is_first_task": True,
                "title": "Deep Object Path Query & Sanitizer",
                "description": "In client-state handling, querying deeply nested JSON state keys without runtime exceptions is critical.",
                "instructions": "Implement `get_nested_value(obj, path, default=None)` in Python. `path` is a dot-separated string like 'user.profile.name'. Return the nested value, or `default` if any key in the path does not exist.",
                "difficulty": "Beginner",
                "estimated_minutes": 10,
                "points": 50,
                "starter_code": "def get_nested_value(obj, path, default=None):\n    # Write your solution here\n    pass\n",
                "solution_code": "def get_nested_value(obj, path, default=None):\n    keys = path.split('.')\n    current = obj\n    for k in keys:\n        if isinstance(current, dict) and k in current:\n            current = current[k]\n        else:\n            return default\n    return current\n",
                "test_cases": [
                    {"input": "({'a': {'b': {'c': 42}}}, 'a.b.c')", "expected": "42", "description": "3-level valid lookup"},
                    {"input": "({'a': 1}, 'a.b.c', 'fallback')", "expected": "'fallback'", "description": "Missing nested path"}
                ]
            }
        ]
    },
    "Python Development": {
        "title": "Senior Python Systems & Backend Developer",
        "description": "Master advanced Python idioms, metaclasses, memory management, and concurrent architectures.",
        "milestones": [
            {
                "stage": 1,
                "title": "Idiomatic Python & Functional Primitives",
                "description": "Comprehensions, generator pipelines, itertools, functools, and memory profiling.",
                "skills": ["Generators", "Itertools", "Functional Programming"]
            },
            {
                "stage": 2,
                "title": "Object-Oriented Design & Dunder Protocols",
                "description": "Context managers (__enter__/__exit__), descriptor protocols, and abstract base classes.",
                "skills": ["OOP Protocols", "Context Managers", "Descriptors"]
            },
            {
                "stage": 3,
                "title": "AsyncIO & Concurrency Architecture",
                "description": "Event loops, coroutines, tasks, thread pools, and producer-consumer queue systems.",
                "skills": ["AsyncIO", "Multithreading", "Task Queues"]
            },
            {
                "stage": 4,
                "title": "Production Microservices & Packaging",
                "description": "Package distribution, pyproject.toml standards, automated test fixtures, and typing.",
                "skills": ["Pytest Fixtures", "Type Hints (mypy)", "Microservices"]
            }
        ],
        "tasks": [
            {
                "is_first_task": True,
                "title": "LRU (Least Recently Used) Cache Decorator",
                "description": "Caching expensive function evaluations with a strict capacity bound prevents memory leaks.",
                "instructions": "Implement a class `SimpleLRUCache(capacity)`. It supports `get(key)` (returns value or -1 if absent) and `put(key, value)` (inserts or updates value; if capacity exceeded, evicts the least recently accessed key).",
                "difficulty": "Beginner",
                "estimated_minutes": 10,
                "points": 50,
                "starter_code": "class SimpleLRUCache:\n    def __init__(self, capacity: int):\n        # Initialize cache\n        pass\n\n    def get(self, key: int) -> int:\n        pass\n\n    def put(self, key: int, value: int) -> None:\n        pass\n",
                "solution_code": "from collections import OrderedDict\n\nclass SimpleLRUCache:\n    def __init__(self, capacity: int):\n        self.capacity = capacity\n        self.cache = OrderedDict()\n\n    def get(self, key: int) -> int:\n        if key not in self.cache:\n            return -1\n        self.cache.move_to_end(key)\n        return self.cache[key]\n\n    def put(self, key: int, value: int) -> None:\n        if key in self.cache:\n            self.cache.move_to_end(key)\n        self.cache[key] = value\n        if len(self.cache) > self.capacity:\n            self.cache.popitem(last=False)\n",
                "test_cases": [
                    {"input": "capacity=2, put(1, 1), put(2, 2), get(1)", "expected": "1", "description": "Retrieve existing key"},
                    {"input": "capacity=2, put(1, 1), put(2, 2), put(3, 3), get(2)", "expected": "-1", "description": "Evicts least recently used"}
                ]
            }
        ]
    }
}

def seed_curriculums():
    """
    Seeds initial tasks in the daily_tasks table if empty.
    """
    existing_tasks = db_session.query(DailyTask).count()
    if existing_tasks > 0:
        return

    logger.info("Seeding initial curriculums and tasks into database...")
    for goal, data in CURRICULUM_TEMPLATES.items():
        for task_info in data["tasks"]:
            task = DailyTask(
                career_goal=goal,
                title=task_info["title"],
                description=task_info["description"],
                instructions=task_info["instructions"],
                difficulty=task_info["difficulty"],
                estimated_minutes=task_info["estimated_minutes"],
                points=task_info["points"],
                starter_code=task_info["starter_code"],
                solution_code=task_info["solution_code"],
                test_cases=task_info["test_cases"],
                is_first_task=task_info["is_first_task"]
            )
            db_session.add(task)
    db_session.commit()
    logger.info("Curriculum tasks successfully seeded.")

def create_user_roadmap(user_id: int, career_goal: str, assessment_data: dict = None) -> LearningRoadmap:
    """
    Creates a tailored LearningRoadmap and milestones for a student.
    """
    template = CURRICULUM_TEMPLATES.get(career_goal, CURRICULUM_TEMPLATES["AI/ML"])
    
    # Check if user already has an active roadmap for this goal
    existing = db_session.query(LearningRoadmap).filter_by(user_id=user_id, is_active=True).first()
    if existing:
        return existing

    title_suffix = ""
    if assessment_data:
        exp = assessment_data.get("experience_level", "Beginner")
        title_suffix = f" (Tailored for {exp})"

    roadmap = LearningRoadmap(
        user_id=user_id,
        career_goal=career_goal,
        title=f"{template['title']}{title_suffix}",
        description=template["description"],
        total_stages=len(template["milestones"]),
        current_stage=1,
        progress_percentage=0.00
    )
    db_session.add(roadmap)
    db_session.flush()

    for idx, m in enumerate(template["milestones"]):
        milestone = RoadmapMilestone(
            roadmap_id=roadmap.id,
            stage_number=m["stage"],
            title=m["title"],
            description=m["description"],
            skills_covered=m["skills"],
            sort_order=idx
        )
        db_session.add(milestone)

    db_session.commit()
    return roadmap
