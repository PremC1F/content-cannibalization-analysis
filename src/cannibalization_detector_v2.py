"""Enhanced cannibalization detection using semantic embeddings"""

import numpy as np
import networkx as nx
from typing import List, Dict, Tuple
from sklearn.metrics.pairwise import cosine_similarity


class CannicalizationDetectorV2:
    """Detect which content items cannibalize each other using embeddings"""
    
    def __init__(self, embeddings: np.ndarray, 
                 content_metadata: List[Dict]):
        """Initialize detector"""
        self.embeddings = embeddings
        self.content_metadata = content_metadata
        self.similarity_matrix = None
        self.graph = None
        self.clusters = None
    
    def build_similarity_matrix(self, threshold: float = 0.6) -> np.ndarray:
        """Build similarity matrix from embeddings"""
        self.similarity_matrix = cosine_similarity(self.embeddings)
        
        # Zero out diagonal and below threshold
        np.fill_diagonal(self.similarity_matrix, 0)
        self.similarity_matrix[self.similarity_matrix < threshold] = 0
        
        return self.similarity_matrix
    
    def detect_cannibalizing_pairs(self, 
                                   threshold: float = 0.6) -> List[Dict]:
        """Find all cannibalizing content pairs"""
        if self.similarity_matrix is None:
            self.build_similarity_matrix(threshold)
        
        cannibalizing_pairs = []
        n = len(self.embeddings)
        
        for i in range(n):
            for j in range(i+1, n):
                similarity = self.similarity_matrix[i, j]
                if similarity >= threshold:
                    meta_i = self.content_metadata[i]
                    meta_j = self.content_metadata[j]
                    
                    cannibalizing_pairs.append({
                        'item_i': i,
                        'item_j': j,
                        'title_i': meta_i.get('title'),
                        'title_j': meta_j.get('title'),
                        'genre_i': meta_i.get('genre'),
                        'genre_j': meta_j.get('genre'),
                        'cannibalization_score': float(similarity),
                        'are_same_genre': meta_i.get('genre') == meta_j.get('genre')
                    })
        
        return cannibalizing_pairs
    
    def build_cannibalization_graph(self, threshold: float = 0.6):
        """Build graph where edges = cannibalization relationships"""
        if self.similarity_matrix is None:
            self.build_similarity_matrix(threshold)
        
        self.graph = nx.Graph()
        
        # Add nodes
        for i, meta in enumerate(self.content_metadata):
            self.graph.add_node(i, title=meta.get('title'), 
                               genre=meta.get('genre'))
        
        # Add edges
        n = len(self.embeddings)
        for i in range(n):
            for j in range(i+1, n):
                if self.similarity_matrix[i, j] >= threshold:
                    self.graph.add_edge(i, j, 
                                       weight=self.similarity_matrix[i, j])
    
    def identify_cannibal_clusters(self, 
                                   threshold: float = 0.6) -> List[Dict]:
        """Find clusters of mutually cannibalizing content"""
        if self.graph is None:
            self.build_cannibalization_graph(threshold)
        
        clusters = []
        for cluster_id, component in enumerate(
            nx.connected_components(self.graph)
        ):
            cluster_items = list(component)
            cluster_genres = [
                self.content_metadata[i].get('genre') 
                for i in cluster_items
            ]
            
            # Calculate average cannibalization within cluster
            edges_in_cluster = [
                (i, j) for i in cluster_items for j in cluster_items
                if i < j and self.graph.has_edge(i, j)
            ]
            
            avg_cannibalization = np.mean([
                self.graph[i][j]['weight']
                for i, j in edges_in_cluster
            ]) if edges_in_cluster else 0
            
            clusters.append({
                'cluster_id': cluster_id,
                'items': cluster_items,
                'cluster_size': len(cluster_items),
                'genres': list(set(cluster_genres)),
                'avg_cannibalization_score': float(avg_cannibalization)
            })
        
        self.clusters = clusters
        return clusters
    
    def quantify_impact(self) -> Dict:
        """Quantify revenue impact of cannibalization"""
        if self.clusters is None:
            self.identify_cannibal_clusters()
        
        pairs = self.detect_cannibalizing_pairs()
        total_pairs = len(pairs)
        
        # Estimate lost views
        total_items = len(self.content_metadata)
        avg_cannibalization = np.mean([
            c['avg_cannibalization_score'] 
            for c in self.clusters if c['cluster_size'] > 1
        ]) if self.clusters else 0
        
        estimated_lost_views_pct = avg_cannibalization * 0.15
        
        # Calculate total views if available
        total_views = sum([
            meta.get('total_views', 0) 
            for meta in self.content_metadata
        ])
        
        estimated_revenue_loss = estimated_lost_views_pct * total_views * 0.0001
        
        return {
            'total_cannibalizing_pairs': total_pairs,
            'avg_cannibalization_score': float(avg_cannibalization),
            'estimated_lost_views_pct': float(estimated_lost_views_pct * 100),
            'estimated_lost_revenue': float(estimated_revenue_loss),
            'num_clusters': len(self.clusters) if self.clusters else 0
        }
