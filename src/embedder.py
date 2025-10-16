"""Semantic embeddings for content understanding"""

import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple


class ContentEmbedder:
    """Generate semantic embeddings for Netflix content"""
    
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """Initialize embedder with SentenceTransformer"""
        self.model = SentenceTransformer(model_name)
        self.embeddings = None
        self.content_descriptions = None
        self.content_ids = None
    
    def embed_content(self, titles: List[str], descriptions: List[str], 
                     genres: List[str]) -> np.ndarray:
        """
        Embed content using combined text representation
        
        Args:
            titles: List of content titles
            descriptions: List of content descriptions
            genres: List of genres
        
        Returns:
            Embedding matrix (n_items, 384)
        """
        # Combine all text for each item
        combined_texts = [
            f"{title}. {desc}. Genre: {genre}"
            for title, desc, genre in zip(titles, descriptions, genres)
        ]
        
        # Generate embeddings
        embeddings = self.model.encode(combined_texts, show_progress_bar=True)
        
        self.embeddings = embeddings
        self.content_descriptions = combined_texts
        
        return embeddings
    
    def semantic_similarity(self, embedding1: np.ndarray, 
                          embedding2: np.ndarray) -> float:
        """Calculate cosine similarity between two embeddings"""
        from sklearn.metrics.pairwise import cosine_similarity
        sim = cosine_similarity(
            embedding1.reshape(1, -1), 
            embedding2.reshape(1, -1)
        )[0][0]
        return float(sim)
    
    def get_top_similar(self, query_embedding: np.ndarray, 
                       top_k: int = 10) -> List[Tuple[int, float]]:
        """Find top-k most similar items to query embedding"""
        if self.embeddings is None:
            raise ValueError("No embeddings loaded. Call embed_content first.")
        
        from sklearn.metrics.pairwise import cosine_similarity
        similarities = cosine_similarity(
            query_embedding.reshape(1, -1),
            self.embeddings
        )[0]
        
        top_indices = np.argsort(-similarities)[:top_k]
        top_scores = similarities[top_indices]
        
        return list(zip(top_indices.tolist(), top_scores.tolist()))
