from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from dotenv import load_dotenv
from services.ai_service import AIService

ai_service = AIService()


# Load environment variables
load_dotenv()

# Import routes
from routes.auth_routes import router as auth_router
from routes.income_routes import router as income_router 
from routes.expense_routes import router as expense_router
from routes.budget_routes import router as budget_router
from routes.dashboard_routes import router as dashboard_router
from routes.advice_routes import router as advice_router

# Import database
from database.database import engine, Base
from database.seed_data import seed_database

# Create database tables
Base.metadata.create_all(bind=engine)

# Seed database with sample data (only in development)
if os.getenv("DEBUG", "False").lower() == "true":
    try:
        seed_database()
    except Exception as e:
        print(f"Warning: Could not seed database: {e}")

# Create FastAPI app
app = FastAPI(
    title="Financial Budget Tracker API",
    description="AI-powered financial budget tracker with personalized advice",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
cors_origins_env = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
try:
    cors_origins = json.loads(cors_origins_env)
    if isinstance(cors_origins, str):
        cors_origins = [cors_origins]
except Exception:
    cors_origins = [origin.strip() for origin in cors_origins_env.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_origin_regex=r"^http://localhost:\d+$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(income_router)
app.include_router(expense_router)
app.include_router(budget_router)
app.include_router(dashboard_router)
app.include_router(advice_router)

@app.get("/")
def root():
    return {
        "message": "Financial Budget Tracker API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if os.getenv("DEBUG", "False").lower() == "true" else False
    )

@app.get("/test-ai")
def test_ai():

    data = {
        "total_income": 50000,
        "total_expenses": 42000,
        "savings": 8000,
        "score": 78,
        "expense_categories": {
            "Food": 12000,
            "Travel": 5000
        }
    }

    return ai_service.generate_financial_insights(data)