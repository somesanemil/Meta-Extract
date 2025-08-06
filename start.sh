#!/bin/bash

# Insurance Policy Metadata Extractor - Startup Script

set -e

echo "🚀 Starting Insurance Policy Metadata Extractor"
echo "================================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is available
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available. Please install Docker Compose first."
    exit 1
fi

# Create temp directory if it doesn't exist
mkdir -p temp

echo "📦 Building and starting services..."
docker compose up --build -d

echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
if curl -f http://localhost:8000/ > /dev/null 2>&1; then
    echo "✅ API service is running on http://localhost:8000"
else
    echo "❌ API service failed to start"
    echo "📋 Checking logs..."
    docker compose logs api
    exit 1
fi

if curl -f http://localhost/ > /dev/null 2>&1; then
    echo "✅ Frontend service is running on http://localhost"
else
    echo "⚠️  Frontend service may not be ready yet"
fi

echo ""
echo "🎉 Services are ready!"
echo "======================"
echo "🌐 Frontend: http://localhost"
echo "🔧 API: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""
echo "💡 To stop the services, run: docker compose down"
echo "📋 To view logs, run: docker compose logs -f"
echo ""
echo "🧪 To test the API, run: python test_api.py" 