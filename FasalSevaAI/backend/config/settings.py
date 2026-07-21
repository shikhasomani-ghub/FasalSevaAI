import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DATAGOV_API_KEY = os.getenv("DATAGOV_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Paths - go up from backend -> FasalSevaAI level
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
MODELS_PATH = os.path.join(PROJECT_ROOT, 'models')

# CORS Configuration
ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://localhost:8081",
    "http://localhost:3000",
    "http://localhost:5173",
    "https://fasalseva-ai.vercel.app",
]

# Storage Standardization
STORAGE_TEMP_OFFSET = 5       # outdoor + 5°C = storage temp
STORAGE_HUMIDITY_OFFSET = 8   # outdoor + 8% = storage humidity
