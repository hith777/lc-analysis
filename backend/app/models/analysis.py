from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.database import Base


class ConceptType(enum.Enum):
    ARRAY = "array"
    STRING = "string"
    LINKED_LIST = "linked_list"
    TREE = "tree"
    GRAPH = "graph"
    DYNAMIC_PROGRAMMING = "dp"
    GREEDY = "greedy"
    BACKTRACKING = "backtracking"
    BINARY_SEARCH = "binary_search"
    TWO_POINTERS = "two_pointers"
    SLIDING_WINDOW = "sliding_window"
    HEAP = "heap"
    HASH_TABLE = "hash_table"
    MATH = "math"
    BIT_MANIPULATION = "bit_manipulation"


class PatternType(enum.Enum):
    OFF_BY_ONE = "off_by_one"
    INFINITE_LOOP = "infinite_loop"
    WRONG_DATA_STRUCTURE = "wrong_data_structure"
    MISSING_EDGE_CASE = "missing_edge_case"
    TIME_COMPLEXITY = "time_complexity"
    SPACE_COMPLEXITY = "space_complexity"
    LOGIC_ERROR = "logic_error"
    INDEX_ERROR = "index_error"
    TYPE_ERROR = "type_error"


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
    frequency = Column(Integer, default=1)
    first_detected = Column(DateTime(timezone=True), server_default=func.now())
    last_detected = Column(DateTime(timezone=True), onupdate=func.now())
    description = Column(String)  # Additional context about the pattern

    # Relationships
    user = relationship("User", back_populates="patterns")

