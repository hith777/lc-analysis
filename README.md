# LeetCode Problem Analysis Platform

A platform that analyzes how you solve problems, not just whether you solved them. Track time spent, detect mistake patterns, identify concept gaps, and get personalized explanations for why you got stuck.

## Features

- **Time Tracking**: Automatically track time spent per problem
- **Pattern Detection**: Identify common mistakes (off-by-one errors, infinite loops, wrong data structures)
- **Concept Grouping**: Problems organized by algorithm concepts (DP, graph, greedy, etc.)
- **Auto Explanations**: Get "why you got stuck" explanations generated automatically
- **Concept Gap Analysis**: Visualize your weaknesses across different problem types
- **AST Analysis**: Deep code analysis using Python's AST parser
- **Code Execution**: Test solutions against test cases automatically
- **Analytics Dashboard**: Visualize performance with charts and metrics

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, Python 3.11
- **Frontend**: React 18, Vite, Monaco Editor, Recharts
- **Code Analysis**: Python AST parsing
- **Database**: PostgreSQL 15 with Alembic migrations
- **Containerization**: Docker & Docker Compose
- **Authentication**: JWT tokens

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
   # Edit .env with your configuration (update SECRET_KEY for production!)
   ```

3. **Start services with Docker Compose**
   ```bash
   docker-compose up -d
   ```
   
   This will start:
   - PostgreSQL database on port 5432
   - FastAPI backend on port 8000
   - React frontend on port 3000

4. **Run database migrations**
   ```bash
   docker-compose exec backend alembic upgrade head
   ```

5. **Seed sample problems (optional)**
   ```bash
   docker-compose exec backend python scripts/seed_problems.py
   ```

6. **Access the application**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

### Development

#### Backend Development

Without Docker:
```bash
cd backend
pip install -r requirements.txt
# Make sure PostgreSQL is running
uvicorn app.main:app --reload
```

With Docker:
```bash
docker-compose up backend  # Runs with hot reload
```

#### Frontend Development

Without Docker:
```bash
cd frontend
npm install
npm run dev
```

With Docker:
```bash
docker-compose up frontend  # Runs with hot reload
```

#### Database Migrations

```bash
# Create a new migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Apply migrations
docker-compose exec backend alembic upgrade head

# Rollback
docker-compose exec backend alembic downgrade -1
```

#### Running Tests (Future)

```bash
# Backend tests
docker-compose exec backend pytest

# Frontend tests
cd frontend
npm test
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
  - Body: `{username, email, password}`
  - Returns: User object
- `POST /api/auth/login` - Login and get JWT token
  - Body: Form data with `username` and `password`
  - Returns: `{access_token, token_type}`

### Problems
- `GET /api/problems` - List problems (with filters)
  - Query params: `difficulty`, `concept_type`, `search`, `skip`, `limit`
  - Returns: `{problems: [], total: number}`
- `GET /api/problems/{id}` - Get problem details
  - Returns: Problem object with description, examples, constraints
- `POST /api/problems` - Create a problem (requires authentication)

### Solutions
- `POST /api/solutions` - Submit a solution
  - Body: `{problem_id, code, language, time_spent_seconds}`
  - Returns: Solution object with status and execution results
- `GET /api/solutions` - Get user's solutions
  - Query params: `problem_id`, `skip`, `limit`
  - Returns: `{solutions: [], total: number}`
- `GET /api/solutions/{id}` - Get solution details

### Analysis
- `GET /api/analysis/patterns` - Get mistake patterns
  - Returns: List of patterns with frequency
- `GET /api/analysis/concept-gaps` - Get concept gap analysis
  - Returns: List of concept gaps with scores (0-1)
- `GET /api/analysis/performance` - Get performance metrics per concept
  - Returns: Detailed metrics (success rate, avg time, attempts)
- `GET /api/analysis/explanations/{solution_id}` - Get explanation
  - Returns: Explanation with patterns, suggestions, complexity

## Database Schema

- **users**: User accounts
- **problems**: LeetCode problems with metadata
- **solutions**: User submissions with code and results
- **attempts**: Failed attempts tracking
- **concept_gaps**: User weaknesses per concept
- **patterns**: Mistake patterns detected

## Usage

### Getting Started

1. **Register/Login**: Create an account or login with existing credentials
2. **Browse Problems**: View problems by difficulty, concept type, or search
3. **Solve Problems**: 
   - Click on a problem to view details
   - Write your solution in the code editor
   - Time is automatically tracked
   - Submit your solution to test it
4. **View Analysis**: 
   - Get explanations for your solutions
   - See identified mistake patterns
   - View concept gap analysis
5. **Track Progress**: 
   - Check analytics dashboard for performance metrics
   - Review solution history
   - Identify areas for improvement

### Code Submission Format

Solutions should contain a function that solves the problem. The code executor will look for:
- `solve()` function, or
- `solution()` function, or
- First callable function in the code

Example:
```python
def solve(nums, target):
    # Your solution here
    return result
```

## Project Structure

```
project-4/
├── backend/
│   ├── app/
│   │   ├── api/routes/      # API endpoints
│   │   ├── models/          # Database models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic (AST, patterns, concepts)
│   │   ├── db/              # Database configuration
│   │   └── core/            # Core utilities (logging)
│   ├── alembic/             # Database migrations
│   ├── scripts/             # Utility scripts (seed data)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API service layer
│   │   ├── context/         # React context (auth)
│   │   ├── utils/           # Utility functions
│   │   └── constants/       # Constants and config
│   └── package.json
└── docker-compose.yml
```

## Environment Variables

### Backend (.env)

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/leetcode_analysis
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=True
```

### Frontend

Configured via Vite - API proxy automatically routes `/api` to backend.

## Testing

See [TESTING.md](TESTING.md) for comprehensive testing instructions including:
- API endpoint testing with curl
- Frontend user flow testing
- Feature-specific testing
- Integration testing
- Error case testing
- Performance testing

Quick test:
```bash
# Start services
make up

# Run migrations and seed data
make migrate
make seed

# Test health endpoint
curl http://localhost:8000/health
```

## Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is running
- Check `DATABASE_URL` in `.env` file
- Verify database exists: `docker-compose exec db psql -U postgres -l`

### Frontend Not Loading

- Check if backend is running: `curl http://localhost:8000/health`
- Verify port 3000 is not in use
- Check browser console for errors

### Migration Issues

- Reset database: `docker-compose exec backend alembic downgrade base && alembic upgrade head`
- Check migration files in `backend/alembic/versions/`

## Contributing

This project is in active development. Contributions welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT

