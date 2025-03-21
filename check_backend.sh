#!/bin/bash
echo "Checking backend logs..."
echo "========================"
docker-compose logs --tail=50 backend
echo ""
echo "Checking if backend container is running..."
docker-compose ps backend

