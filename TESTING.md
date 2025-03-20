# Testing Guide

This guide explains how to test the LeetCode Problem Analysis Platform.

## Quick Start Testing

### 1. Initial Setup

```bash
# Run the setup script
./scripts/setup.sh

# Or manually:
docker-compose up -d
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/seed_problems.py
```

### 2. Verify Services Are Running

```bash
# Check health
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","api":"operational","database":"connected"}
```

### 3. Test API Endpoints

#### Register a User

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123"
  }'
```

#### Login and Get Token

```bash
# Get access token
TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=testpass123" \
  | jq -r '.access_token')

echo "Token: $TOKEN"
```

#### Get Problems

```bash
# List all problems
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/problems

# Filter by difficulty
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/problems?difficulty=easy"

# Get specific problem
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/problems/1
```

#### Submit a Solution

```bash
# Submit a solution for problem ID 1
curl -X POST http://localhost:8000/api/solutions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 1,
    "code": "def solve(nums, target):\n    for i in range(len(nums)):\n        for j in range(i+1, len(nums)):\n            if nums[i] + nums[j] == target:\n                return [i, j]\n    return []",
    "language": "python",
    "time_spent_seconds": 120.5
  }'
```

#### Get Solutions

```bash
# Get all your solutions
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/solutions

# Get solutions for specific problem
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/solutions?problem_id=1"
```

#### Get Analysis

```bash
# Get mistake patterns
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/analysis/patterns

# Get concept gaps
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/analysis/concept-gaps

# Get performance metrics
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/analysis/performance

# Get explanation for solution (replace 1 with actual solution ID)
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/analysis/explanations/1
```

## Frontend Testing

### 1. Access the Frontend

Open your browser and navigate to: http://localhost:3000

### 2. Test User Flow

1. **Register/Login**
   - Click on login page
   - Register a new account or login
   - Should redirect to dashboard after successful login

2. **Browse Problems**
   - View problem list on dashboard
   - Test filters (difficulty, concept type, search)
   - Click on a problem to view details

3. **Solve a Problem**
   - Open a problem detail page
   - Write code in the Monaco editor
   - Check that time tracker is running
   - Submit solution
   - View results and explanation

4. **View Analytics**
   - Navigate to Analytics page
   - Check that charts load with data
   - Verify concept gaps visualization
   - Check pattern detection charts

5. **View Solution History**
   - Go to Dashboard
   - Click "My Solutions" tab
   - Verify solutions are listed
   - Check solution details

## Testing Specific Features

### Time Tracking

1. Open a problem detail page
2. Verify time tracker shows elapsed time
3. Wait a few seconds
4. Verify time updates
5. Submit solution
6. Check that time is included in submission

### Pattern Detection

1. Submit a solution with an intentional error (e.g., off-by-one)
2. Check that patterns are detected
3. View patterns in Analytics page
4. Verify pattern frequency increments on repeat errors

### Concept Gap Analysis

1. Solve problems across different concepts
2. Check Analytics page for concept gaps
3. Verify gap scores update based on performance
4. Check that weaker concepts show higher gap scores

### Code Execution

1. Submit a correct solution
2. Verify status is "solved"
3. Submit an incorrect solution
4. Verify status is "failed" with error message
5. Check execution results in response

### AST Analysis

1. Submit solutions with different patterns:
   - DFS (recursive)
   - BFS (queue)
   - DP (memoization)
   - Greedy (sorting)
2. Check explanations for detected algorithm patterns
3. Verify complexity analysis is shown

## Database Testing

### Check Database Content

```bash
# Connect to database
docker-compose exec db psql -U postgres -d leetcode_analysis

# Run queries
SELECT * FROM users;
SELECT * FROM problems;
SELECT * FROM solutions;
SELECT * FROM patterns;
SELECT * FROM concept_gaps;
```

### Test Migrations

```bash
# Create a new migration
docker-compose exec backend alembic revision --autogenerate -m "test migration"

# Apply migration
docker-compose exec backend alembic upgrade head

# Rollback
docker-compose exec backend alembic downgrade -1
```

## Integration Testing

### Full User Journey

1. Register → Login → Browse Problems → Solve Problem → View Analytics

2. **Test Flow:**
   ```bash
   # 1. Register
   curl -X POST http://localhost:8000/api/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username":"user1","email":"user1@test.com","password":"pass123"}'
   
   # 2. Login
   TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=user1&password=pass123" | jq -r '.access_token')
   
   # 3. Get problems
   curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/problems
   
   # 4. Submit solution
   curl -X POST http://localhost:8000/api/solutions \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "problem_id": 1,
       "code": "def solve(nums, target): return [0, 1]",
       "language": "python",
       "time_spent_seconds": 60
     }'
   
   # 5. Check patterns
   curl -H "Authorization: Bearer $TOKEN" \
     http://localhost:8000/api/analysis/patterns
   
   # 6. Check concept gaps
   curl -H "Authorization: Bearer $TOKEN" \
     http://localhost:8000/api/analysis/concept-gaps
   ```

## Testing Error Cases

### Invalid Credentials

```bash
# Wrong password
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=wrongpass"
# Should return 401
```

### Missing Authentication

```bash
# Try to access protected endpoint without token
curl http://localhost:8000/api/problems
# Should return 401
```

### Invalid Problem ID

```bash
# Get non-existent problem
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/problems/9999
# Should return 404
```

### Invalid Solution Submission

```bash
# Submit solution with invalid problem_id
curl -X POST http://localhost:8000/api/solutions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 9999,
    "code": "def solve(): pass",
    "language": "python",
    "time_spent_seconds": 0
  }'
# Should return 404
```

## Performance Testing

### Check Response Times

```bash
# Time API calls
time curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/problems

# Check process time in response headers
curl -I -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/problems
# Look for X-Process-Time header
```

## Logging

### View Backend Logs

```bash
# All logs
docker-compose logs backend

# Follow logs
docker-compose logs -f backend

# Filter for errors
docker-compose logs backend | grep ERROR
```

### View Frontend Logs

```bash
docker-compose logs -f frontend
```

## Troubleshooting Tests

### Services Not Starting

```bash
# Check service status
docker-compose ps

# Check logs
docker-compose logs

# Restart services
docker-compose restart
```

### Database Connection Issues

```bash
# Check database is running
docker-compose ps db

# Test database connection
docker-compose exec db psql -U postgres -c "SELECT 1"

# Check database URL in backend
docker-compose exec backend env | grep DATABASE
```

### Frontend Not Loading

```bash
# Check if frontend is running
curl http://localhost:3000

# Check backend API is accessible
curl http://localhost:8000/health

# Check browser console for errors
# Open DevTools (F12) and check Console tab
```

## Automated Testing (Future)

Once unit tests are added:

```bash
# Run backend tests
docker-compose exec backend pytest

# Run frontend tests
cd frontend && npm test
```

