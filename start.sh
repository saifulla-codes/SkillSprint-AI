#!/bin/bash
set -e

echo "=========================================================="
echo "  🚀 Starting SkillSprint AI — Toggle Wars 2026 (Track 01)"
echo "=========================================================="

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# 1. Check & Ensure SkillSprint PostgreSQL is running
echo "Checking PostgreSQL container..."
if [ "$(docker ps -q -f name=skillsprint_postgres)" ]; then
    echo "✅ skillsprint_postgres is running on port 5432."
elif [ "$(docker ps -aq -f status=exited -f name=skillsprint_postgres)" ]; then
    echo "Starting existing skillsprint_postgres container..."
    docker start skillsprint_postgres
else
    echo "Launching skillsprint_postgres container..."
    docker run -d --name skillsprint_postgres \
        -e POSTGRES_USER=skillsprint \
        -e POSTGRES_PASSWORD=skillsprint_secret \
        -e POSTGRES_DB=skillsprint_ai \
        -p 5432:5432 postgres:15.5-alpine
fi

# 2. Check Flagsmith instance (localhost:8000)
echo "Checking local Flagsmith server at http://localhost:8000..."
if curl -sI http://localhost:8000/ > /dev/null 2>&1; then
    echo "✅ Flagsmith is healthy at http://localhost:8000"
else
    echo "⚠️ Flagsmith not reachable. Attempting to start Flagsmith containers..."
    docker start flagsmith_postgres flagsmith-local-flagsmith-1 flagsmith-local-flagsmith-task-processor-1 2>/dev/null || true
    sleep 3
fi

# 3. Start Backend if not already running
if lsof -i :5001 > /dev/null 2>&1; then
    echo "✅ Backend API is already running on port 5001."
else
    echo "Starting Backend API on port 5001..."
    cd "$PROJECT_DIR/backend"
    nohup venv/bin/python run.py > backend.log 2>&1 &
    cd "$PROJECT_DIR"
    sleep 2
fi

# 4. Start Frontend
echo "Starting Frontend on http://localhost:5173..."
cd "$PROJECT_DIR/frontend"
npm run dev -- --host &

echo ""
echo "=========================================================="
echo "  🎉 SkillSprint AI is live and ready for hackathon review!"
echo "  - Web Application:       http://localhost:5173"
echo "  - Backend API Health:    http://localhost:5001/health"
echo "  - Experiment Analytics:  http://localhost:5001/api/v1/experiment/analytics"
echo "  - Flagsmith Console:     http://localhost:8000"
echo "=========================================================="
