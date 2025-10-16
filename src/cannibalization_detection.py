"""
Content Cannibalization Detection

Problem: When Netflix shows you "Stranger Things" in recommendations, it reduces 
views of "The Crown", "Ozark", etc. This is content cannibalization.

Solution: Detect which content pairs compete for views, identify "cannibal clusters"
(groups of similar content that hurt each other), and quantify the impact.

Netflix Challenge: Balance engagement maximization with long-tail catalog diversity.
"""

import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx


class CannicalizationDetector:
    """Detect which content competes for viewer attention"""
    
    def __init__(self, interactions_df, items_df):
        """
        Args:
            interactions_df: DataFrame with columns [user_id, item_id, rating, watched_time_seconds]
            items_df: DataFrame with columns [item_id, genre, total_views, release_year]
        """
        self.interactions = interactions_df
        self.items = items_df
        self.similarity_matrix = None
        self.cannibalization_scores = None
        self.cannibal_clusters = None
    
    def build_item_embeddings(self):
        """
        Build item embeddings from:
        - Genre similarity
        - Viewer overlap (users who watched both items)
        - Temporal proximity (released around same time)
        """
        n_items = len(self.items)
        
        # Genre similarity (one-hot encoded, then cosine)
        genres = self.items['genre'].unique()
        genre_vector = np.zeros((n_items, len(genres)))
        for i, genre in enumerate(genres):
            genre_vector[self.items['genre'] == genre, i] = 1
        
        genre_sim = cosine_similarity(genre_vector)
        
        # Viewer overlap similarity
        # Users who watched item A likely to watch item B?
        viewer_overlap = np.zeros((n_items, n_items))
        for i in range(n_items):
            users_i = set(self.interactions[self.interactions['item_id'] == i]['user_id'])
            for j in range(n_items):
                if i != j:
                    users_j = set(self.interactions[self.interactions['item_id'] == j]['user_id'])
                    overlap = len(users_i & users_j)
                    total = len(users_i | users_j)
                    viewer_overlap[i, j] = overlap / total if total > 0 else 0
        
        # Release year proximity
        years = self.items['release_year'].values
        year_diff = np.abs(years[:, None] - years[None, :])
        year_sim = np.exp(-year_diff / 5)  # Items released within 5 years are similar
        
        # Weighted combination
        self.similarity_matrix = (
            genre_sim * 0.4 +
            viewer_overlap * 0.4 +
            year_sim * 0.2
        )
        
        return self.similarity_matrix
    
    def detect_cannibalization(self, similarity_threshold=0.6):
        """
        Identify content pairs that cannibalize each other.
        
        High similarity + high viewer overlap = high cannibalization risk
        """
        if self.similarity_matrix is None:
            self.build_item_embeddings()
        
        cannibalization = []
        n_items = len(self.items)
        
        for i in range(n_items):
            for j in range(i + 1, n_items):
                similarity = self.similarity_matrix[i, j]
                
                if similarity >= similarity_threshold:
                    # Items i and j likely cannibalize each other
                    genre_i = self.items.iloc[i]['genre']
                    genre_j = self.items.iloc[j]['genre']
                    
                    cannibalization.append({
                        'item_i': i,
                        'item_j': j,
                        'genre_i': genre_i,
                        'genre_j': genre_j,
                        'cannibalization_score': similarity,
                        'are_same_genre': genre_i == genre_j
                    })
        
        self.cannibalization_scores = pd.DataFrame(cannibalization)
        return self.cannibalization_scores
    
    def identify_cannibal_clusters(self):
        """
        Find groups of content that mutually cannibalize each other.
        Example: All thriller movies form one cluster - they all hurt each other.
        """
        if self.cannibalization_scores is None:
            self.detect_cannibalization()
        
        # Build graph
        G = nx.Graph()
        G.add_nodes_from(range(len(self.items)))
        
        # Add edges for cannibalizing pairs
        for _, row in self.cannibalization_scores.iterrows():
            G.add_edge(int(row['item_i']), int(row['item_j']), 
                      weight=row['cannibalization_score'])
        
        # Find connected components (clusters)
        clusters = list(nx.connected_components(G))
        
        self.cannibal_clusters = []
        for cluster_id, cluster in enumerate(clusters):
            cluster_items = list(cluster)
            cluster_genres = self.items.iloc[cluster_items]['genre'].unique().tolist()
            cluster_size = len(cluster_items)
            avg_cannibalization = self.cannibalization_scores[
                (self.cannibalization_scores['item_i'].isin(cluster_items)) &
                (self.cannibalization_scores['item_j'].isin(cluster_items))
            ]['cannibalization_score'].mean()
            
            self.cannibal_clusters.append({
                'cluster_id': cluster_id,
                'items': cluster_items,
                'cluster_size': cluster_size,
                'genres': cluster_genres,
                'avg_cannibalization_score': avg_cannibalization if not pd.isna(avg_cannibalization) else 0
            })
        
        return self.cannibal_clusters
    
    def quantify_impact(self):
        """
        Quantify how much cannibalization costs Netflix in lost revenue.
        
        Assumption: Each cannibalizing pair reduces views by 10-20%
        """
        if self.cannibalization_scores is None:
            self.detect_cannibalization()
        
        total_cannibalization_pairs = len(self.cannibalization_scores)
        avg_cannibalization_score = self.cannibalization_scores['cannibalization_score'].mean()
        
        # Estimate: For every high-cannibalization pair, ~15% of potential views are lost
        lost_view_pct = avg_cannibalization_score * 0.15
        
        total_views = self.items['total_views'].sum()
        estimated_lost_views = total_views * lost_view_pct
        
        # Revenue impact: assume $0.10 per view (Netflix ARPU considerations)
        estimated_revenue_loss = estimated_lost_views * 0.0001
        
        return {
            'total_cannibalizing_pairs': total_cannibalization_pairs,
            'avg_cannibalization_score': avg_cannibalization_score,
            'estimated_lost_views_pct': lost_view_pct * 100,
            'estimated_lost_revenue': estimated_revenue_loss,
            'num_clusters': len(self.cannibal_clusters) if self.cannibal_clusters else 0
        }
