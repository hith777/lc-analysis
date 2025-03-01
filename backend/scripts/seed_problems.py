"""Seed script to populate database with sample LeetCode problems"""
import sys
import os
import json

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.problem import Problem
from app.models.enums import Difficulty, ConceptType


def seed_problems(db: Session):
    """Seed database with sample problems"""
    
    problems_data = [
        {
            "title": "Two Sum",
            "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
            "difficulty": Difficulty.EASY,
            "concept_type": ConceptType.ARRAY,
            "tags": ["array", "hash-table"],
            "examples": json.dumps([
                {"input": {"nums": [2, 7, 11, 15], "target": 9}, "output": [0, 1]},
                {"input": {"nums": [3, 2, 4], "target": 6}, "output": [1, 2]}
            ]),
            "constraints": "2 <= nums.length <= 10^4\n-10^9 <= nums[i] <= 10^9\n-10^9 <= target <= 10^9",
            "test_cases": json.dumps([
                {"input": {"nums": [2, 7, 11, 15], "target": 9}, "expected": [0, 1]},
                {"input": {"nums": [3, 2, 4], "target": 6}, "expected": [1, 2]},
                {"input": {"nums": [3, 3], "target": 6}, "expected": [0, 1]}
            ])
        },
        {
            "title": "Best Time to Buy and Sell Stock",
            "description": "You are given an array prices where prices[i] is the price of a given stock on the ith day. Find the maximum profit you can achieve.",
            "difficulty": Difficulty.EASY,
            "concept_type": ConceptType.ARRAY,
            "tags": ["array", "dynamic-programming"],
            "examples": json.dumps([
                {"input": {"prices": [7, 1, 5, 3, 6, 4]}, "output": 5},
                {"input": {"prices": [7, 6, 4, 3, 1]}, "output": 0}
            ]),
            "constraints": "1 <= prices.length <= 10^5\n0 <= prices[i] <= 10^4",
            "test_cases": json.dumps([
                {"input": {"prices": [7, 1, 5, 3, 6, 4]}, "expected": 5},
                {"input": {"prices": [7, 6, 4, 3, 1]}, "expected": 0},
                {"input": {"prices": [1, 2]}, "expected": 1}
            ])
        },
        {
            "title": "Contains Duplicate",
            "description": "Given an integer array nums, return true if any value appears at least twice in the array, and return false if every element is distinct.",
            "difficulty": Difficulty.EASY,
            "concept_type": ConceptType.HASH_TABLE,
            "tags": ["array", "hash-table", "sorting"],
            "examples": json.dumps([
                {"input": {"nums": [1, 2, 3, 1]}, "output": True},
                {"input": {"nums": [1, 2, 3, 4]}, "output": False}
            ]),
            "constraints": "1 <= nums.length <= 10^5\n-10^9 <= nums[i] <= 10^9",
            "test_cases": json.dumps([
                {"input": {"nums": [1, 2, 3, 1]}, "expected": True},
                {"input": {"nums": [1, 2, 3, 4]}, "expected": False},
                {"input": {"nums": [1, 1, 1, 3, 3, 4, 3, 2, 4, 2]}, "expected": True}
            ])
        },
        {
            "title": "Maximum Subarray",
            "description": "Given an integer array nums, find the contiguous subarray (containing at least one number) which has the largest sum and return its sum.",
            "difficulty": Difficulty.MEDIUM,
            "concept_type": ConceptType.DYNAMIC_PROGRAMMING,
            "tags": ["array", "divide-and-conquer", "dynamic-programming"],
            "examples": json.dumps([
                {"input": {"nums": [-2, 1, -3, 4, -1, 2, 1, -5, 4]}, "output": 6},
                {"input": {"nums": [1]}, "output": 1}
            ]),
            "constraints": "1 <= nums.length <= 10^5\n-10^4 <= nums[i] <= 10^4",
            "test_cases": json.dumps([
                {"input": {"nums": [-2, 1, -3, 4, -1, 2, 1, -5, 4]}, "expected": 6},
                {"input": {"nums": [1]}, "expected": 1},
                {"input": {"nums": [5, 4, -1, 7, 8]}, "expected": 23}
            ])
        },
        {
            "title": "Climbing Stairs",
            "description": "You are climbing a staircase. It takes n steps to reach the top. Each time you can either climb 1 or 2 steps. In how many distinct ways can you climb to the top?",
            "difficulty": Difficulty.EASY,
            "concept_type": ConceptType.DYNAMIC_PROGRAMMING,
            "tags": ["math", "dynamic-programming", "memoization"],
            "examples": json.dumps([
                {"input": {"n": 2}, "output": 2},
                {"input": {"n": 3}, "output": 3}
            ]),
            "constraints": "1 <= n <= 45",
            "test_cases": json.dumps([
                {"input": {"n": 2}, "expected": 2},
                {"input": {"n": 3}, "expected": 3},
                {"input": {"n": 5}, "expected": 8}
            ])
        },
        {
            "title": "Valid Anagram",
            "description": "Given two strings s and t, return true if t is an anagram of s, and false otherwise.",
            "difficulty": Difficulty.EASY,
            "concept_type": ConceptType.STRING,
            "tags": ["hash-table", "string", "sorting"],
            "examples": json.dumps([
                {"input": {"s": "anagram", "t": "nagaram"}, "output": True},
                {"input": {"s": "rat", "t": "car"}, "output": False}
            ]),
            "constraints": "1 <= s.length, t.length <= 5 * 10^4\ns and t consist of lowercase English letters.",
            "test_cases": json.dumps([
                {"input": {"s": "anagram", "t": "nagaram"}, "expected": True},
                {"input": {"s": "rat", "t": "car"}, "expected": False},
                {"input": {"s": "a", "t": "ab"}, "expected": False}
            ])
        },
        {
            "title": "Binary Search",
            "description": "Given an array of integers nums which is sorted in ascending order, and an integer target, write a function to search target in nums. If target exists, then return its index. Otherwise, return -1.",
            "difficulty": Difficulty.EASY,
            "concept_type": ConceptType.BINARY_SEARCH,
            "tags": ["array", "binary-search"],
            "examples": json.dumps([
                {"input": {"nums": [-1, 0, 3, 5, 9, 12], "target": 9}, "output": 4},
                {"input": {"nums": [-1, 0, 3, 5, 9, 12], "target": 2}, "output": -1}
            ]),
            "constraints": "1 <= nums.length <= 10^4\n-10^4 < nums[i], target < 10^4\nAll the integers in nums are unique.\nnums is sorted in ascending order.",
            "test_cases": json.dumps([
                {"input": {"nums": [-1, 0, 3, 5, 9, 12], "target": 9}, "expected": 4},
                {"input": {"nums": [-1, 0, 3, 5, 9, 12], "target": 2}, "expected": -1},
                {"input": {"nums": [5], "target": 5}, "expected": 0}
            ])
        }
    ]
    
    for problem_data in problems_data:
        # Check if problem already exists
        existing = db.query(Problem).filter(Problem.title == problem_data["title"]).first()
        if existing:
            print(f"Problem '{problem_data['title']}' already exists, skipping...")
            continue
        
        problem = Problem(**problem_data)
        db.add(problem)
        print(f"Added problem: {problem_data['title']}")
    
    db.commit()
    print(f"\nSuccessfully seeded {len(problems_data)} problems!")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_problems(db)
    except Exception as e:
        print(f"Error seeding problems: {e}")
        db.rollback()
    finally:
        db.close()

