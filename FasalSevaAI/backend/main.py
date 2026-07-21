import warnings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Suppress harmless pickle/version-mismatch warnings from XGBoost and sklearn
warnings.filterwarnings("ignore", category=UserWarning, module="xgboost")
warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")

# Import all route modules
from api import prediction, analysis, recommendation, storage, chat, price, weather
from config.settings import ALLOWED_ORIGINS
from auth.routes import auth_router

# Initialize FastAPI app
app = FastAPI(
    title="FasalSeva API",
    description="AI-powered post-harvest crop prediction system",
    version="2.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include auth router
app.include_router(auth_router)

# Include all API routers
app.include_router(prediction.router)
app.include_router(analysis.router)
app.include_router(recommendation.router)
app.include_router(storage.router)
app.include_router(chat.router)
app.include_router(price.router)
app.include_router(weather.router)

# Health check and root endpoints
@app.get("/")
def root():
    return {"message": "FasalSeva API Running", "version": "2.0"}

@app.get("/healthz")
def healthz():
    return {"status": "ok"}
