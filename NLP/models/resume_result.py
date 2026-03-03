from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func

from models.db import Base


class ResumeResult(Base):
    __tablename__ = "resume_results"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(String(100), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    raw_text = Column(Text, nullable=False)
    processed_text = Column(Text, nullable=False)
    extracted_skills = Column(Text, nullable=False)  # comma separated
    matched_keywords = Column(Text, nullable=False)  # comma separated
    similarity_score = Column(Float, nullable=False)
    match_percentage = Column(Float, nullable=False)
    fit_probability = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
