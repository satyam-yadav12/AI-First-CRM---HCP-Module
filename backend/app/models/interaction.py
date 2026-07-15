from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    interaction_type = Column(String(50), nullable=False)
    interaction_date = Column(DateTime(timezone=True), nullable=False)
    products_discussed = Column(Text)
    key_topics = Column(Text)
    outcome = Column(Text)
    follow_up_date = Column(DateTime(timezone=True))
    follow_up_notes = Column(Text)
    raw_notes = Column(Text)
    ai_summary = Column(Text)
    sentiment = Column(String(50))
    compliance_flags = Column(Text)
    logged_via = Column(String(20), default="form")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    hcp = relationship("HCP", back_populates="interactions")
