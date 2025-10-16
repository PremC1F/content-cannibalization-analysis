"""Unit tests for cannibalization detection"""

import unittest
import pandas as pd
import numpy as np
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.cannibalization_detection import CannicalizationDetector


class TestCannicalizationDetector(unittest.TestCase):
    
    def setUp(self):
        """Create sample data"""
        # Sample interactions
        self.interactions = pd.DataFrame({
            'user_id': [0, 0, 1, 1, 2, 2],
            'item_id': [0, 1, 0, 2, 1, 2],
            'rating': [5, 4, 4, 5, 5, 3],
            'watched_time_seconds': [2400, 1800, 2000, 3000, 2500, 1200]
        })
        
        # Sample items
        self.items = pd.DataFrame({
            'item_id': [0, 1, 2],
            'genre': ['Drama', 'Drama', 'Comedy'],
            'total_views': [10000, 12000, 5000],
            'release_year': [2020, 2021, 2022]
        })
    
    def test_initialization(self):
        """Test detector initializes properly"""
        detector = CannicalizationDetector(self.interactions, self.items)
        self.assertIsNotNone(detector)
        self.assertEqual(len(detector.items), 3)
        self.assertEqual(len(detector.interactions), 6)
    
    def test_build_embeddings(self):
        """Test embeddings are built"""
        detector = CannicalizationDetector(self.interactions, self.items)
        sim_matrix = detector.build_item_embeddings()
        self.assertEqual(sim_matrix.shape, (3, 3))
        # Matrix should be non-negative
        self.assertTrue(np.all(sim_matrix >= 0))
        # Matrix should be symmetric
        self.assertTrue(np.allclose(sim_matrix, sim_matrix.T))
    
    def test_detect_cannibalization(self):
        """Test cannibalization detection"""
        detector = CannicalizationDetector(self.interactions, self.items)
        scores = detector.detect_cannibalization(similarity_threshold=0.3)
        self.assertIsNotNone(scores)
        self.assertGreater(len(scores), 0)
        # Check that scores have required columns
        self.assertIn('item_i', scores.columns)
        self.assertIn('item_j', scores.columns)
        self.assertIn('cannibalization_score', scores.columns)
    
    def test_identify_clusters(self):
        """Test cluster identification"""
        detector = CannicalizationDetector(self.interactions, self.items)
        clusters = detector.identify_cannibal_clusters()
        self.assertIsNotNone(clusters)
        self.assertGreater(len(clusters), 0)
        # Each cluster should have required fields
        for cluster in clusters:
            self.assertIn('cluster_id', cluster)
            self.assertIn('items', cluster)
            self.assertIn('cluster_size', cluster)
    
    def test_quantify_impact(self):
        """Test impact quantification"""
        detector = CannicalizationDetector(self.interactions, self.items)
        impact = detector.quantify_impact()
        self.assertIsNotNone(impact)
        # Check that all metrics are present
        self.assertIn('total_cannibalizing_pairs', impact)
        self.assertIn('avg_cannibalization_score', impact)
        self.assertIn('estimated_lost_views_pct', impact)
        self.assertIn('estimated_lost_revenue', impact)


if __name__ == '__main__':
    unittest.main()
