"""Initial schema

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy import inspect

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Get inspector to check existing tables
    bind = op.get_bind()
    inspector = inspect(bind)
    existing_tables = inspector.get_table_names()
    
    # Create users table
    if 'users' not in existing_tables:
        op.create_table(
            'users',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('username', sa.String(), nullable=False),
            sa.Column('email', sa.String(), nullable=False),
            sa.Column('hashed_password', sa.String(), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
        op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)
        op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # Create problems table
    if 'problems' not in existing_tables:
        op.create_table(
            'problems',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('title', sa.String(), nullable=False),
            sa.Column('description', sa.Text(), nullable=False),
            sa.Column('difficulty', sa.Enum('EASY', 'MEDIUM', 'HARD', name='difficulty'), nullable=False),
            sa.Column('tags', postgresql.ARRAY(sa.String()), nullable=True),
            sa.Column('concept_type', sa.Enum('ARRAY', 'STRING', 'LINKED_LIST', 'TREE', 'GRAPH', 'DYNAMIC_PROGRAMMING', 'GREEDY', 'BACKTRACKING', 'BINARY_SEARCH', 'TWO_POINTERS', 'SLIDING_WINDOW', 'HEAP', 'HASH_TABLE', 'MATH', 'BIT_MANIPULATION', name='concepttype'), nullable=False),
            sa.Column('test_cases', sa.Text(), nullable=True),
            sa.Column('constraints', sa.Text(), nullable=True),
            sa.Column('examples', sa.Text(), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_problems_id'), 'problems', ['id'], unique=False)
        op.create_index(op.f('ix_problems_title'), 'problems', ['title'], unique=False)
        op.create_index(op.f('ix_problems_difficulty'), 'problems', ['difficulty'], unique=False)
        op.create_index(op.f('ix_problems_concept_type'), 'problems', ['concept_type'], unique=False)

    # Create solutions table
    if 'solutions' not in existing_tables:
        op.create_table(
            'solutions',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('problem_id', sa.Integer(), nullable=False),
            sa.Column('code', sa.Text(), nullable=False),
            sa.Column('language', sa.String(), nullable=True),
            sa.Column('submitted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('time_spent_seconds', sa.Float(), nullable=False),
            sa.Column('status', sa.Enum('SOLVED', 'FAILED', 'PARTIAL', name='solutionstatus'), nullable=False),
            sa.Column('execution_result', sa.Text(), nullable=True),
            sa.Column('error_message', sa.Text(), nullable=True),
            sa.ForeignKeyConstraint(['problem_id'], ['problems.id'], ),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_solutions_id'), 'solutions', ['id'], unique=False)
        op.create_index(op.f('ix_solutions_status'), 'solutions', ['status'], unique=False)

    # Create attempts table
    if 'attempts' not in existing_tables:
        op.create_table(
            'attempts',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('solution_id', sa.Integer(), nullable=False),
            sa.Column('attempt_number', sa.Integer(), nullable=False),
            sa.Column('error_message', sa.Text(), nullable=True),
            sa.Column('line_number', sa.Integer(), nullable=True),
            sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('code_snapshot', sa.Text(), nullable=True),
            sa.ForeignKeyConstraint(['solution_id'], ['solutions.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_attempts_id'), 'attempts', ['id'], unique=False)

    # Create concept_gaps table
    if 'concept_gaps' not in existing_tables:
        op.create_table(
            'concept_gaps',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('concept_type', sa.Enum('ARRAY', 'STRING', 'LINKED_LIST', 'TREE', 'GRAPH', 'DYNAMIC_PROGRAMMING', 'GREEDY', 'BACKTRACKING', 'BINARY_SEARCH', 'TWO_POINTERS', 'SLIDING_WINDOW', 'HEAP', 'HASH_TABLE', 'MATH', 'BIT_MANIPULATION', name='concepttype'), nullable=False),
            sa.Column('gap_score', sa.Float(), nullable=False),
            sa.Column('detected_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('last_updated', sa.DateTime(timezone=True), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_concept_gaps_id'), 'concept_gaps', ['id'], unique=False)
        op.create_index(op.f('ix_concept_gaps_concept_type'), 'concept_gaps', ['concept_type'], unique=False)

    # Create patterns table
    if 'patterns' not in existing_tables:
        op.create_table(
            'patterns',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('pattern_type', sa.Enum('OFF_BY_ONE', 'INFINITE_LOOP', 'WRONG_DATA_STRUCTURE', 'MISSING_EDGE_CASE', 'TIME_COMPLEXITY', 'SPACE_COMPLEXITY', 'LOGIC_ERROR', 'INDEX_ERROR', 'TYPE_ERROR', name='patterntype'), nullable=False),
            sa.Column('frequency', sa.Integer(), nullable=False, server_default=sa.text('1')),
            sa.Column('first_detected', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('last_detected', sa.DateTime(timezone=True), nullable=True),
            sa.Column('description', sa.String(), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_patterns_id'), 'patterns', ['id'], unique=False)
        op.create_index(op.f('ix_patterns_pattern_type'), 'patterns', ['pattern_type'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_patterns_pattern_type'), table_name='patterns')
    op.drop_index(op.f('ix_patterns_id'), table_name='patterns')
    op.drop_table('patterns')
    op.drop_index(op.f('ix_concept_gaps_concept_type'), table_name='concept_gaps')
    op.drop_index(op.f('ix_concept_gaps_id'), table_name='concept_gaps')
    op.drop_table('concept_gaps')
    op.drop_index(op.f('ix_attempts_id'), table_name='attempts')
    op.drop_table('attempts')
    op.drop_index(op.f('ix_solutions_status'), table_name='solutions')
    op.drop_index(op.f('ix_solutions_id'), table_name='solutions')
    op.drop_table('solutions')
    op.drop_index(op.f('ix_problems_concept_type'), table_name='problems')
    op.drop_index(op.f('ix_problems_difficulty'), table_name='problems')
    op.drop_index(op.f('ix_problems_title'), table_name='problems')
    op.drop_index(op.f('ix_problems_id'), table_name='problems')
    op.drop_table('problems')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')

