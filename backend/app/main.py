from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.database import init_db
from app.models.hcp import HCP
from app.database import SessionLocal

app = FastAPI(
    title="AI-First CRM - HCP Module",
    description="Healthcare Professional interaction logging with LangGraph AI agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
def startup():
    init_db()
    _seed_sample_data()


@app.get("/")
def root():
    return {"message": "AI-First CRM HCP Module API", "docs": "/docs"}


def _seed_sample_data():
    db = SessionLocal()
    try:
        if db.query(HCP).count() == 0:
            sample_hcps = [
                HCP(
                    name="Dr. Sarah Chen",
                    specialty="Oncology",
                    institution="Memorial Cancer Center",
                    email="s.chen@memorialcancer.org",
                    phone="555-0101",
                    territory="Northeast",
                    notes="Key opinion leader in immunotherapy",
                ),
                HCP(
                    name="Dr. James Rodriguez",
                    specialty="Cardiology",
                    institution="Heart Institute of Chicago",
                    email="j.rodriguez@heartinstitute.org",
                    phone="555-0102",
                    territory="Midwest",
                    notes="Interested in new anticoagulant therapies",
                ),
                HCP(
                    name="Dr. Emily Watson",
                    specialty="Neurology",
                    institution="Pacific Neuroscience Group",
                    email="e.watson@pacificneuro.org",
                    phone="555-0103",
                    territory="West Coast",
                    notes="Active in MS clinical trials",
                ),
            ]
            db.add_all(sample_hcps)
            db.commit()
    finally:
        db.close()
