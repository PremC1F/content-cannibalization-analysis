#!/bin/bash

# Content Intelligence Platform - API Endpoint Tester
# Tests all API endpoints

echo "=========================================="
echo "Content Intelligence Platform"
echo "API Endpoint Tester"
echo "=========================================="
echo ""

# Check if API is running
echo "Checking if API is running on localhost:8000..."
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ API is not running!"
    echo "Start the API with: python -m uvicorn src.app:app --reload"
    exit 1
fi

echo "✓ API is running"
echo ""

# Test 1: Health check
echo "Test 1: Health Check"
echo "GET /health"
curl -s http://localhost:8000/health | python -m json.tool
echo ""

# Test 2: Root endpoint
echo "=========================================="
echo "Test 2: Root Endpoint"
echo "GET /"
curl -s http://localhost:8000/ | python -m json.tool
echo ""

# Test 3: Semantic search
echo "=========================================="
echo "Test 3: Semantic Search"
echo "POST /semantic_search"
curl -s -X POST http://localhost:8000/semantic_search \
  -H "Content-Type: application/json" \
  -d '{"content_id": 42, "top_k": 5}' | python -m json.tool
echo ""

# Test 4: Cannibalization analysis
echo "=========================================="
echo "Test 4: Cannibalization Analysis"
echo "POST /cannibalization"
curl -s -X POST http://localhost:8000/cannibalization \
  -H "Content-Type: application/json" \
  -d '{"threshold": 0.65, "include_clusters": true}' | python -m json.tool
echo ""

# Test 5: Ranking comparison
echo "=========================================="
echo "Test 5: Ranking Comparison"
echo "POST /ranking_comparison"
curl -s -X POST http://localhost:8000/ranking_comparison \
  -H "Content-Type: application/json" \
  -d '{"top_k": 10, "diversity_weight": 0.3}' | python -m json.tool
echo ""

# Test 6: Platform stats
echo "=========================================="
echo "Test 6: Platform Stats"
echo "GET /stats"
curl -s http://localhost:8000/stats | python -m json.tool
echo ""

echo "=========================================="
echo "All endpoint tests completed!"
echo "=========================================="
