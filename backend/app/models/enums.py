"""Shared enums used across multiple models"""
import enum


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

