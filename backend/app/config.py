import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "skillsprint_secret_key_prod_2026")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", 
        "postgresql://skillsprint:skillsprint_secret@localhost:5432/skillsprint_ai"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "skillsprint_jwt_super_secret_key_2026_togglewars")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
    
    FLAGSMITH_ENVIRONMENT_KEY = os.getenv("FLAGSMITH_ENVIRONMENT_KEY", "LhY2xFZgxJ8vw6JhEyVX6i")
    FLAGSMITH_API_URL = os.getenv("FLAGSMITH_API_URL", "http://localhost:8000/api/v1/")
    
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000").split(",") if o.strip()]
    
    PORT = int(os.getenv("PORT", 5001))
