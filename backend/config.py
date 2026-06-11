import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./nlp_teaching.db")
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:3000"]
MAX_PARSE_TREES = 50
