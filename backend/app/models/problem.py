from sqlalchemy import Column, Integer, String, Text, ARRAY, Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import Difficulty, ConceptType


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    difficulty = Column(Enum(Difficulty), nullable=False, index=True)
    tags = Column(ARRAY(String), default=list)
    concept_type = Column(Enum(ConceptType), nullable=False, index=True)
    test_cases = Column(Text)  # JSON string of test cases
    constraints = Column(Text)  # Problem constraints
    examples = Column(Text)  # JSON string of examples

    # Relationships
    solutions = relationship("Solution", back_populates="problem")

