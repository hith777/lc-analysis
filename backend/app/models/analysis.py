from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func, text
from app.db.database import Base
from app.models.enums import ConceptType, PatternType


class ConceptGap(Base):
    __tablename__ = "concept_gaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    concept_type = Column(Enum(ConceptType), nullable=False, index=True)
    gap_score = Column(Float, nullable=False)  # 0-1, higher = bigger gap
    detected_at = Column(DateTime(timezone=True), server_default=func.now())
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="concept_gaps")


class Pattern(Base):
    __tablename__ = "patterns"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pattern_type = Column(Enum(PatternType), nullable=False, index=True)
    frequency = Column(Integer, nullable=False, server_default=text('1'), default=1)
    first_detected = Column(DateTime(timezone=True), server_default=func.now())
    last_detected = Column(DateTime(timezone=True), onupdate=func.now())
    description = Column(String)  # Additional context about the pattern

    # Relationships
    user = relationship("User", back_populates="patterns")

