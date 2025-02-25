# LeetCode Problem Analysis Platform

A platform that analyzes how you solve problems, not just whether you solved them. Track time spent, detect mistake patterns, identify concept gaps, and get personalized explanations for why you got stuck.

## Features

- **Time Tracking**: Automatically track time spent per problem
- **Pattern Detection**: Identify common mistakes (off-by-one errors, infinite loops, wrong data structures)
- **Concept Grouping**: Problems organized by algorithm concepts (DP, graph, greedy, etc.)
- **Auto Explanations**: Get "why you got stuck" explanations generated automatically
- **Concept Gap Analysis**: Visualize your weaknesses across different problem types
- **AST Analysis**: Deep code analysis using Python's AST parser

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL
- **Frontend**: React (coming soon)
- **Code Analysis**: Python AST parsing
- **Database**: PostgreSQL with Alembic migrations
- **Containerization**: Docker & Docker Compose

## Project Structure

```
project-4/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── models/    # SQLAlchemy models
│   │   ├── schemas/   # Pydantic schemas
│   │   ├── api/       # API routes
│   │   ├── services/  # Business logic (AST analyzer, pattern detector)
│   │   └── db/        # Database configuration
│   ├── alembic/       # Database migrations
│   └── requirements.txt
├── frontend/          # React frontend (coming soon)
└── docker-compose.yml  # Docker services
```

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (or use Docker)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd project-4
   ```

2. **Set up environment variables**
   ```bash
   cd backend
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Start services with Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Run database migrations**
   ```bash
   cd backend
   docker-compose exec backend alembic upgrade head
   ```

5. **Access the API**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

### Development

#### Backend Development

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and get JWT token

### Problems
- `GET /api/problems` - List problems (with filters)
- `GET /api/problems/{id}` - Get problem details
- `POST /api/problems` - Create a problem (admin)

### Solutions
- `POST /api/solutions` - Submit a solution
- `GET /api/solutions` - Get user's solutions
- `GET /api/solutions/{id}` - Get solution details

### Analysis
- `GET /api/analysis/patterns` - Get mistake patterns
- `GET /api/analysis/concept-gaps` - Get concept gap analysis
- `GET /api/analysis/explanations/{solution_id}` - Get explanation

## Database Schema

- **users**: User accounts
- **problems**: LeetCode problems with metadata
- **solutions**: User submissions with code and results
- **attempts**: Failed attempts tracking
- **concept_gaps**: User weaknesses per concept
- **patterns**: Mistake patterns detected

## Contributing

This project is in active development. More features coming soon!

## License

MIT

