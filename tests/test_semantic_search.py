"""Test semantic search"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.semantic_search import SemanticSearchEngine


def test_search_engine_initialization():
    """Test search engine initializes correctly"""
    embeddings = np.random.randn(10, 384)
    metadata = [{"title": f"Item {i}", "genre": "Drama", "views": 1000*i} for i in range(10)]
    
    engine = SemanticSearchEngine(embeddings, metadata)
    assert engine.embeddings is not None
    assert len(engine.content_metadata) == 10


def test_search_similar():
    """Test searching for similar content"""
    embeddings = np.random.randn(20, 384)
    metadata = [
        {"title": f"Content {i}", "genre": "Drama", "views": 1000*i} 
        for i in range(20)
    ]
    
    engine = SemanticSearchEngine(embeddings, metadata)
    
    # Search with first embedding
    results = engine.search_similar(embeddings[0], top_k=5)
    
    assert len(results) == 5
    assert all('content_id' in r for r in results)
    assert all('similarity' in r for r in results)
    assert all('metadata' in r for r in results)
    
    # Similarities should be in descending order
    similarities = [r['similarity'] for r in results]
    assert similarities == sorted(similarities, reverse=True)


def test_search_by_theme():
    """Test searching by theme/genre"""
    embeddings = np.random.randn(15, 384)
    metadata = [
        {"title": f"Drama {i}", "genre": "Drama", "views": 1000}
        if i < 5 else
        {"title": f"Comedy {i}", "genre": "Comedy", "views": 2000}
        for i in range(15)
    ]
    
    engine = SemanticSearchEngine(embeddings, metadata)
    
    # Search for Drama
    drama_results = engine.search_by_theme("Drama", top_k=10)
    assert len(drama_results) <= 10
    assert all("Drama" in r['metadata']['genre'] for r in drama_results)
    
    # Search for Comedy
    comedy_results = engine.search_by_theme("Comedy", top_k=10)
    assert len(comedy_results) <= 10
    assert all("Comedy" in r['metadata']['genre'] for r in comedy_results)


def test_find_competitors():
    """Test finding competing content"""
    embeddings = np.random.randn(20, 384)
    metadata = [
        {"title": f"Content {i}", "genre": "Drama", "views": 1000*i} 
        for i in range(20)
    ]
    
    engine = SemanticSearchEngine(embeddings, metadata)
    
    # Find competitors for content 0
    competitors = engine.find_competitors(content_id=0, top_k=5)
    
    assert len(competitors) <= 5
    assert all(c['content_id'] != 0 for c in competitors)  # Should exclude query item
    assert all('similarity' in c for c in competitors)


def test_search_similar_top_k():
    """Test that top_k parameter works correctly"""
    embeddings = np.random.randn(50, 384)
    metadata = [
        {"title": f"Item {i}", "genre": "Drama", "views": 1000} 
        for i in range(50)
    ]
    
    engine = SemanticSearchEngine(embeddings, metadata)
    
    # Test different top_k values
    for k in [3, 5, 10, 20]:
        results = engine.search_similar(embeddings[0], top_k=k)
        assert len(results) == k


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
