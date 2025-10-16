"""
Graph Analysis of Content Networks

Visualize and analyze how content clusters form based on cannibalization patterns.
"""

import pandas as pd
import numpy as np
import networkx as nx
import json
from typing import Dict, List


class ContentGraphAnalyzer:
    """Analyze content as a network/graph"""
    
    def __init__(self, cannibalization_scores: pd.DataFrame, items_df: pd.DataFrame):
        self.cannibalization_scores = cannibalization_scores
        self.items = items_df
        self.graph = None
    
    def build_network(self, weight_threshold: float = 0.5):
        """Build network where edges = cannibalization relationships"""
        self.graph = nx.Graph()
        
        # Add all items as nodes
        for idx, row in self.items.iterrows():
            self.graph.add_node(idx, genre=row['genre'], views=row['total_views'])
        
        # Add edges for cannibalizing pairs
        for _, row in self.cannibalization_scores.iterrows():
            if row['cannibalization_score'] >= weight_threshold:
                self.graph.add_edge(
                    int(row['item_i']),
                    int(row['item_j']),
                    weight=row['cannibalization_score']
                )
        
        return self.graph
    
    def get_statistics(self) -> Dict:
        """Get graph statistics"""
        if self.graph is None:
            self.build_network()
        
        return {
            'num_nodes': self.graph.number_of_nodes(),
            'num_edges': self.graph.number_of_edges(),
            'avg_degree': np.mean([d for n, d in self.graph.degree()]),
            'density': nx.density(self.graph),
            'num_connected_components': nx.number_connected_components(self.graph),
            'avg_clustering_coefficient': nx.average_clustering(self.graph)
        }
    
    def get_cluster_info(self) -> List[Dict]:
        """Get info about each cluster"""
        if self.graph is None:
            self.build_network()
        
        clusters = []
        for comp_id, component in enumerate(nx.connected_components(self.graph)):
            component_list = list(component)
            genres = [self.items.iloc[i]['genre'] for i in component_list]
            
            clusters.append({
                'cluster_id': comp_id,
                'size': len(component_list),
                'genres': list(set(genres)),
                'total_views': sum([self.items.iloc[i]['total_views'] for i in component_list])
            })
        
        return clusters
    
    def export_to_json(self, filepath: str):
        """Export graph as JSON for visualization"""
        if self.graph is None:
            self.build_network()
        
        data = {
            'nodes': [{'id': n, 'genre': self.graph.nodes[n]['genre']} 
                     for n in self.graph.nodes()],
            'edges': [{'source': u, 'target': v, 'weight': self.graph[u][v]['weight']}
                     for u, v in self.graph.edges()],
            'stats': self.get_statistics(),
            'clusters': self.get_cluster_info()
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
