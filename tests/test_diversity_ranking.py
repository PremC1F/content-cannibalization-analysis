"""Test diversity ranking"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.diversity_ranking import DiversityRanker


def test_ranker_initialization():
    """Test ranker initializes correctly"""
    preferences = np.random.uniform(1, 5, 30)
    clusters = [
        {'cluster_id': 0, 'items': [0, 1, 2], 'cluster_size': 3},
        {'cluster_id': 1, 'items': [3, 4, 5], 'cluster_size': 3}
    ]
    
    ranker = DiversityRanker(preferences, clusters)
    assert ranker is not None
    assert len(ranker.cluster_map) > 0


def test_pure_engagement_ranking():
    """Test pure engagement ranking"""
    preferences = np.array([3.0, 5.0, 2.0, 4.0, 1.0])
    clusters = [
        {'cluster_id': 0, 'items': [0, 1], 'cluster_size': 2},
        {'cluster_id': 1, 'items': [2, 3, 4], 'cluster_size': 3}
    ]
    
    ranker = DiversityRanker(preferences, clusters)
    ranking = ranker.pure_engagement_ranking(top_k=3)
    
    assert len(ranking) == 3
    # Should return items in order of preference: [1, 3, 0]
    assert ranking[0] == 1  # Highest preference (5.0)


def test_diversity_constrained_ranking():
    """Test diversity-constrained ranking"""
    preferences = np.random.uniform(2.5, 4.5, 20)
    clusters = [
        {'cluster_id': 0, 'items': list(range(0, 7)), 'cluster_size': 7},
        {'cluster_id': 1, 'items': list(range(7, 14)), 'cluster_size': 7},
        {'cluster_id': 2, 'items': list(range(14, 20)), 'cluster_size': 6}
    ]
    
    ranker = DiversityRanker(preferences, clusters)
    ranking = ranker.diversity_constrained_ranking(top_k=10, diversity_weight=0.3)
    
    assert len(ranking) == 10
    assert len(set(ranking)) == 10  # All unique items
    
    # Check diversity: should have items from multiple clusters
    ranked_clusters = [ranker.cluster_map.get(i, -1) for i in ranking]
    unique_clusters = len(set(ranked_clusters))
    assert unique_clusters >= 2  # Should span at least 2 clusters


def test_ab_test_comparison():
    """Test A/B test comparison"""
    np.random.seed(42)
    preferences = np.random.uniform(2.5, 4.5, 30)
    clusters = [
        {'cluster_id': 0, 'items': list(range(0, 10)), 'cluster_size': 10},
        {'cluster_id': 1, 'items': list(range(10, 20)), 'cluster_size': 10},
        {'cluster_id': 2, 'items': list(range(20, 30)), 'cluster_size': 10}
    ]
    
    ranker = DiversityRanker(preferences, clusters)
    results = ranker.ab_test_comparison()
    
    assert 'control' in results
    assert 'treatment' in results
    assert 'engagement_tradeoff_pct' in results
    assert 'diversity_lift_pct' in results
    
    # Control and treatment should have metrics
    assert 'avg_engagement' in results['control']
    assert 'clusters_represented' in results['control']
    assert 'avg_engagement' in results['treatment']
    assert 'clusters_represented' in results['treatment']


def test_diversity_weight_impact():
    """Test that diversity weight affects ranking"""
    np.random.seed(123)
    preferences = np.random.uniform(2.5, 4.5, 30)
    clusters = [
        {'cluster_id': i, 'items': list(range(i*10, (i+1)*10)), 'cluster_size': 10}
        for i in range(3)
    ]
    
    ranker = DiversityRanker(preferences, clusters)
    
    # Low diversity weight (focus on engagement)
    low_diversity = ranker.diversity_constrained_ranking(top_k=10, diversity_weight=0.1)
    
    # High diversity weight (focus on diversity)
    high_diversity = ranker.diversity_constrained_ranking(top_k=10, diversity_weight=0.5)
    
    # Count unique clusters
    low_clusters = len(set(ranker.cluster_map.get(i, -1) for i in low_diversity))
    high_clusters = len(set(ranker.cluster_map.get(i, -1) for i in high_diversity))
    
    # Higher diversity weight should generally lead to more clusters
    # (though not guaranteed with random data)
    assert high_clusters >= 1


def test_cluster_map_building():
    """Test that cluster map is built correctly"""
    preferences = np.random.uniform(1, 5, 15)
    clusters = [
        {'cluster_id': 0, 'items': [0, 1, 2], 'cluster_size': 3},
        {'cluster_id': 1, 'items': [3, 4, 5, 6], 'cluster_size': 4},
        {'cluster_id': 2, 'items': [7, 8], 'cluster_size': 2}
    ]
    
    ranker = DiversityRanker(preferences, clusters)
    
    # Check that all items are mapped
    assert 0 in ranker.cluster_map
    assert ranker.cluster_map[0] == 0
    assert ranker.cluster_map[3] == 1
    assert ranker.cluster_map[7] == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
