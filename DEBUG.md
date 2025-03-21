# Debugging Guide - Registration Issues

## Step 1: Check if Backend is Running

Open a terminal and run:
```bash
docker-compose ps
```

You should see all three services (db, backend, frontend) with status "Up".

## Step 2: Check Backend Logs

### View Recent Logs
```bash
docker-compose logs backend --tail=100
```

### Follow Logs in Real-Time
```bash
docker-compose logs -f backend
```

Then try to register and watch the logs appear.

## Step 3: Test Backend Connectivity

### Test 1: Simple Health Check
```bash
curl http://localhost:8000/test
```
Expected response: `{"status": "ok", "message": "Backend is responding"}`

### Test 2: Echo Endpoint (Test POST requests)
```bash
curl -X POST http://localhost:8000/api/debug/echo \
  -H "Content-Type: application/json" \
  -d '{"test": "data"}'
```
Expected response: `{"status": "ok", "received": {...}, "message": "Backend received your request successfully"}`

### Test 3: Try Registration via curl
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser123",
    "email": "testuser123@test.com",
    "password": "testpass123"
  }' -v
```

The `-v` flag shows detailed request/response information.

## Step 4: Check Browser Network Tab

1. Open your browser's Developer Tools (F12 or Cmd+Option+I)
2. Go to the **Network** tab
3. Clear existing requests (trash icon)
4. Try to register
5. Find the `register` request and click on it
6. Check these tabs:
   - **Headers**: Shows request/response headers
   - **Payload**: Shows what data was sent
   - **Response**: Shows the server response (THIS IS KEY!)
   - **Preview**: Shows formatted response if JSON

## Step 5: Check Browser Console

1. Open Developer Tools → **Console** tab
2. Try to register
3. Look for error messages - they should now show detailed error information

## Step 6: Check Database Connection

```bash
# Check if database is accessible
docker-compose exec db psql -U postgres -d leetcode_analysis -c "SELECT COUNT(*) FROM users;"

# Check if tables exist
docker-compose exec db psql -U postgres -d leetcode_analysis -c "\dt"
```

## Common Issues and Solutions

### Issue: Empty Response Body
- **Check**: Backend logs for errors
- **Solution**: Backend might be crashing before sending response

### Issue: CORS Errors
- **Check**: Browser console for CORS messages
- **Solution**: Verify CORS settings in `backend/app/main.py`

### Issue: Database Connection Errors
- **Check**: Backend logs for database errors
- **Solution**: Verify database is running and DATABASE_URL is correct

### Issue: 500 Internal Server Error
- **Check**: Backend logs for the actual exception
- **Look for**: Python traceback showing where it failed

## What to Look For in Logs

When you try to register, you should see log messages like:
```
[REGISTER] Starting registration for username: ...
Registration attempt for username: ..., email: ...
Hashing password...
Password hashed successfully
Creating user object...
Adding user to database session...
Committing to database...
User created successfully with ID: ...
```

If any step fails, you'll see an error message right after that step.

## Quick Test Script

Save this as `test_registration.sh` and run it:

```bash
#!/bin/bash
echo "1. Testing backend health..."
curl http://localhost:8000/test
echo -e "\n\n2. Testing echo endpoint..."
curl -X POST http://localhost:8000/api/debug/echo \
  -H "Content-Type: application/json" \
  -d '{"test": "data"}'
echo -e "\n\n3. Testing registration..."
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@test.com","password":"test123"}' \
  -w "\nHTTP Status: %{http_code}\n"
```

Make it executable:
```bash
chmod +x test_registration.sh
./test_registration.sh
```

