#!/bin/bash

# Setup script for LeetCode Problem Analysis Platform
# This script helps with initial project setup

set -e  # Exit on error

echo "🚀 Setting up LeetCode Problem Analysis Platform..."
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose are installed${NC}"

# Check if .env file exists in backend
if [ ! -f "backend/.env" ]; then
    echo -e "${YELLOW}📝 Creating backend/.env from env.example...${NC}"
    if [ -f "backend/env.example" ]; then
        cp backend/env.example backend/.env
        echo -e "${GREEN}✅ Created backend/.env file${NC}"
        echo -e "${YELLOW}⚠️  Please update backend/.env with your configuration (especially SECRET_KEY)${NC}"
    else
        echo -e "${RED}❌ backend/env.example not found${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ backend/.env already exists${NC}"
fi

# Build Docker images
echo ""
echo -e "${YELLOW}🔨 Building Docker images...${NC}"
docker-compose build

# Start services
echo ""
echo -e "${YELLOW}🚀 Starting services...${NC}"
docker-compose up -d

# Wait for database to be ready
echo ""
echo -e "${YELLOW}⏳ Waiting for database to be ready...${NC}"
sleep 5

# Check database connectivity
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Database is ready${NC}"
        break
    fi
    attempt=$((attempt + 1))
    sleep 1
done

if [ $attempt -eq $max_attempts ]; then
    echo -e "${RED}❌ Database failed to start${NC}"
    exit 1
fi

# Run migrations
echo ""
echo -e "${YELLOW}📊 Running database migrations...${NC}"
docker-compose exec -T backend alembic upgrade head
echo -e "${GREEN}✅ Migrations completed${NC}"

# Seed sample problems
echo ""
read -p "Do you want to seed sample problems? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}🌱 Seeding sample problems...${NC}"
    docker-compose exec -T backend python scripts/seed_problems.py
    echo -e "${GREEN}✅ Sample problems seeded${NC}"
fi

# Health check
echo ""
echo -e "${YELLOW}🏥 Checking service health...${NC}"
sleep 2

# Check backend
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend is running (http://localhost:8000)${NC}"
else
    echo -e "${RED}❌ Backend is not responding${NC}"
fi

# Check frontend
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is running (http://localhost:3000)${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend might still be starting...${NC}"
fi

echo ""
echo -e "${GREEN}✨ Setup complete!${NC}"
echo ""
echo "📚 Useful commands:"
echo "  make logs          - View logs from all services"
echo "  make shell-backend - Open shell in backend container"
echo "  make migrate       - Run database migrations"
echo "  make seed          - Seed sample problems"
echo ""
echo "🌐 Access points:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo "  Health Check: http://localhost:8000/health"
echo ""

