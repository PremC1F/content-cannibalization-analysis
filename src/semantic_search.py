"""Semantic search using vector similarity"""

import numpy as np
from typing import List, Tuple, Dict
from sklearn.metrics.pairwise import cosine_similarity


class SemanticSearchEngine:
    """Search for similar content using embeddings"""
    
    def __init__(self, embeddings: np.ndarray, 
                 content_metadata: List[Dict]):
        """
        Initialize search engine
        
        Args:
            embeddings: Embedding matrix (n_items, 384)
            content_metadata: List of dicts with 'title', 'genre', 'views'
        """
        self.embeddings = embeddings
        self.content_metadata = content_metadata
    
    def search_similar(self, query_embedding: np.ndarray, 
                      top_k: int = 10) -> List[Dict]:
        """Find similar content"""
        similarities = cosine_similarity(
            query_embedding.reshape(1, -1),
            self.embeddings
        )[0]
        
        top_indices = np.argsort(-similarities)[:top_k]
        
        results = []
        for idx in top_indices:
            results.append({
                'content_id': int(idx),
                'similarity': float(similarities[idx]),
                'metadata': self.content_metadata[idx]
            })
        
        return results
    
    def search_by_theme(self, theme: str, top_k: int = 10) -> List[Dict]:
        """Find content by theme"""
        matching = []
        for i, meta in enumerate(self.content_metadata):
            if theme.lower() in str(meta.get('genre', '')).lower():
                matching.append({
                    'content_id': i,
                    'metadata': meta
                })
        
        return matching[:top_k]
    
    def find_competitors(self, content_id: int, 
                        top_k: int = 10) -> List[Dict]:
        """Find competing content"""
        query_embedding = self.embeddings[content_id]
        similar = self.search_similar(query_embedding, top_k=top_k+1)
        
        # Exclude the query content itself
        return [s for s in similar if s['content_id'] != content_id][:top_k]
