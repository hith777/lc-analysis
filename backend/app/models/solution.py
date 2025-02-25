from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.database import Base


class SolutionStatus(enum.Enum):
    SOLVED = "solved"
    FAILED = "failed"
    PARTIAL = "partial"


class Solution(Base):
    __tablename__ = "solutions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    code = Column(Text, nullable=False)
    language = Column(String, default="python")
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    time_spent_seconds = Column(Float, nullable=False)
    status = Column(Enum(SolutionStatus), nullable=False, index=True)
    execution_result = Column(Text)  # JSON string of test results
    error_message = Column(Text)  # If failed, store error

    # Relationships
    user = relationship("User", back_populates="solutions")
    problem = relationship("Problem", back_populates="solutions")
    attempts = relationship("Attempt", back_populates="solution", cascade="all, delete-orphan")


class Attempt(Base):
    __tablename__ = "attempts"

    id = Column(Integer, primary_key=True, index=True)
    solution_id = Column(Integer, ForeignKey("solutions.id"), nullable=False)
    attempt_number = Column(Integer, nullable=False)
    error_message = Column(Text)
    line_number = Column(Integer)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    code_snapshot = Column(Text)  # Code at the time of attempt

    # Relationships
    solution = relationship("Solution", back_populates="attempts")

