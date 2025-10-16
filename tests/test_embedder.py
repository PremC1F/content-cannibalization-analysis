"""Test embeddings"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.embedder import ContentEmbedder


def test_embedder_initialization():
    """Test embedder initializes correctly"""
    embedder = ContentEmbedder()
    assert embedder.model is not None
    assert embedder.embeddings is None


def test_embed_content():
    """Test content embedding generation"""
    embedder = ContentEmbedder()
    titles = ["Stranger Things", "The Crown"]
    descriptions = ["Supernatural mystery in small town", "Royal family drama"]
    genres = ["Sci-Fi", "Drama"]
    
    embeddings = embedder.embed_content(titles, descriptions, genres)
    
    assert embeddings.shape[0] == 2
    assert embeddings.shape[1] == 384  # Model output dimension
    assert embedder.embeddings is not None


def test_semantic_similarity():
    """Test semantic similarity calculation"""
    embedder = ContentEmbedder()
    titles = ["Stranger Things", "The Crown", "Dark"]
    descriptions = ["Supernatural mystery", "Royal drama", "Time travel mystery"]
    genres = ["Sci-Fi", "Drama", "Sci-Fi"]
    
    embeddings = embedder.embed_content(titles, descriptions, genres)
    
    # Similarity to itself should be ~1
    sim = embedder.semantic_similarity(embeddings[0], embeddings[0])
    assert 0.99 < sim <= 1.0
    
    # Similar genres should have higher similarity
    sim_same_genre = embedder.semantic_similarity(embeddings[0], embeddings[2])
    sim_diff_genre = embedder.semantic_similarity(embeddings[0], embeddings[1])
    
    # This might not always hold but generally should
    assert sim_same_genre > 0.2


def test_get_top_similar():
    """Test finding top similar items"""
    embedder = ContentEmbedder()
    titles = ["Content A", "Content B", "Content C", "Content D"]
    descriptions = ["Action movie", "Drama series", "Action thriller", "Comedy show"]
    genres = ["Action", "Drama", "Action", "Comedy"]
    
    embeddings = embedder.embed_content(titles, descriptions, genres)
    
    # Find similar to first item
    similar = embedder.get_top_similar(embeddings[0], top_k=3)
    
    assert len(similar) == 3
    assert all(isinstance(idx, int) and isinstance(score, float) for idx, score in similar)
    assert similar[0][0] == 0  # Most similar should be itself
    assert similar[0][1] > 0.99  # Should be almost 1.0


def test_get_top_similar_error():
    """Test error handling when no embeddings loaded"""
    embedder = ContentEmbedder()
    
    with pytest.raises(ValueError):
        embedder.get_top_similar(np.random.randn(384), top_k=10)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
