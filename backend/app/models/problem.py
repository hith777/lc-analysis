from sqlalchemy import Column, Integer, String, Text, ARRAY, Enum
from sqlalchemy.orm import relationship
import enum
from app.db.database import Base


class Difficulty(enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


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


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    difficulty = Column(Enum(Difficulty), nullable=False, index=True)
    tags = Column(ARRAY(String), default=[])
    concept_type = Column(Enum(ConceptType), nullable=False, index=True)
    test_cases = Column(Text)  # JSON string of test cases
    constraints = Column(Text)  # Problem constraints
    examples = Column(Text)  # JSON string of examples

    # Relationships
    solutions = relationship("Solution", back_populates="problem")

