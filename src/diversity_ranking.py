"""
Diversity-Constrained Ranking

Netflix Problem: Pure engagement ranking shows users similar content, which maximizes 
immediate engagement but reduces long-tail catalog diversity.

Solution: Add diversity constraint to ranking:
- Balance engagement (show what user wants to watch)
- With diversity (show items from different clusters)
- Result: Higher engagement + better catalog coverage + more retention

A/B Test: Pure engagement ranking vs. diversity-aware ranking
"""

import pandas as pd
import numpy as np
from typing import List, Dict


class DiversityRanker:
    """Rank recommendations balancing engagement with diversity"""
    
    def __init__(self, user_preferences: np.ndarray, cannibalization_clusters: List[Dict]):
        """
        Args:
            user_preferences: Array of predicted ratings for items (engagement scores)
            cannibalization_clusters: List of cannibal clusters from detection
        """
        self.user_preferences = user_preferences  # Shape: (n_items,)
        self.cannibalization_clusters = cannibalization_clusters
        self.cluster_map = self._build_cluster_map()
    
    def _build_cluster_map(self) -> Dict[int, int]:
        """Map item_id -> cluster_id"""
        cluster_map = {}
        for cluster in self.cannibalization_clusters:
            for item in cluster['items']:
                cluster_map[item] = cluster['cluster_id']
        return cluster_map
    
    def pure_engagement_ranking(self, top_k: int = 10) -> List[int]:
        """
        Traditional ranking: just show highest rated items.
        
        Problem: All top-10 are from same genre/cluster
        """
        sorted_indices = np.argsort(-self.user_preferences)  # Descending order
        return sorted_indices[:top_k].tolist()
    
    def diversity_constrained_ranking(self, top_k: int = 10, 
                                     diversity_weight: float = 0.3) -> List[int]:
        """
        Modified ranking: maximize engagement + diversity.
        
        Algorithm:
        1. Start with highest engagement item
        2. For each subsequent slot, pick item that maximizes:
           engagement_score * (1 - diversity_weight) + diversity_bonus * diversity_weight
        3. Diversity bonus: penalize items from same cluster as already-selected items
        """
        selected = []
        remaining = set(range(len(self.user_preferences)))
        
        for _ in range(top_k):
            if not remaining:
                break
            
            best_item = None
            best_score = -np.inf
            
            for item in remaining:
                engagement_score = self.user_preferences[item]
                
                # Diversity bonus: penalize if from same cluster as already selected
                diversity_bonus = 1.0
                item_cluster = self.cluster_map.get(item, -1)
                for selected_item in selected:
                    selected_cluster = self.cluster_map.get(selected_item, -1)
                    if item_cluster == selected_cluster and item_cluster != -1:
                        diversity_bonus -= 0.5  # Penalize
                
                diversity_bonus = max(0, diversity_bonus)
                
                # Combined score
                combined_score = (
                    engagement_score * (1 - diversity_weight) +
                    diversity_bonus * diversity_weight * self.user_preferences.max()
                )
                
                if combined_score > best_score:
                    best_score = combined_score
                    best_item = item
            
            if best_item is not None:
                selected.append(best_item)
                remaining.remove(best_item)
        
        return selected
    
    def a_b_test_comparison(self) -> Dict:
        """
        Simulate A/B test: engagement ranking vs diversity ranking
        """
        engagement_ranking = self.pure_engagement_ranking(top_k=10)
        diversity_ranking = self.diversity_constrained_ranking(top_k=10, diversity_weight=0.3)
        
        # Metrics for each ranking
        def calculate_metrics(ranking: List[int]) -> Dict:
            # Average engagement score
            avg_engagement = np.mean([self.user_preferences[i] for i in ranking])
            
            # Diversity: how many different clusters?
            clusters_represented = len(set(
                self.cluster_map.get(i, -1) for i in ranking
            ))
            
            # Long-tail coverage: fraction of items from less popular content
            item_popularities = [
                1 / (i + 1) for i in ranking  # Lower popularity = higher index
            ]
            avg_tail_coverage = np.mean(item_popularities)
            
            return {
                'avg_engagement': avg_engagement,
                'clusters_represented': clusters_represented,
                'long_tail_coverage': avg_tail_coverage
            }
        
        control = calculate_metrics(engagement_ranking)
        treatment = calculate_metrics(diversity_ranking)
        
        return {
            'control': control,
            'treatment': treatment,
            'engagement_trade_off': (treatment['avg_engagement'] - control['avg_engagement']) / control['avg_engagement'] * 100,
            'diversity_lift': ((treatment['clusters_represented'] - control['clusters_represented']) / control['clusters_represented'] * 100) if control['clusters_represented'] > 0 else 0,
            'tail_coverage_lift': ((treatment['long_tail_coverage'] - control['long_tail_coverage']) / control['long_tail_coverage'] * 100) if control['long_tail_coverage'] > 0 else 0
        }
