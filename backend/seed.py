"""Seed script - run after first startup if needed."""
from app.database import init_db, SessionLocal
from app.models.hcp import HCP

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
