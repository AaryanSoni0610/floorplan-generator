# input_parser.py
"""
Parse and validate input data for floorplan generation
"""
import json
import networkx as nx
from typing import Dict, List, Tuple, Any

class InputParser:
    def __init__(self):
        self.graph = None
        self.constraints = {}
        
    def parse_adjacency_matrix(self, matrix: List[List[int]], labels: List[str] = None) -> nx.Graph:
        """Convert adjacency matrix to NetworkX graph"""
        n = len(matrix)
        G = nx.Graph()
        
        if labels is None:
            labels = [str(i) for i in range(n)]
            
        for i in range(n):
            for j in range(i+1, n):
                if matrix[i][j] == 1:
                    G.add_edge(labels[i], labels[j])
        return G
    
    def parse_edge_list(self, edges: List[Tuple[str, str]]) -> nx.Graph:
        """Convert edge list to NetworkX graph"""
        G = nx.Graph()
        G.add_edges_from(edges)
        return G
    
    def parse_adjacency_dict(self, adj_dict: Dict[str, List[str]]) -> nx.Graph:
        """Convert adjacency dictionary to NetworkX graph"""
        G = nx.Graph()
        
        # Add all nodes first
        for node in adj_dict.keys():
            G.add_node(node)
        
        # Add edges from adjacency dictionary
        for node, neighbors in adj_dict.items():
            for neighbor in neighbors:
                # Only add edge if both nodes exist and edge doesn't already exist
                if neighbor in adj_dict and not G.has_edge(node, neighbor):
                    G.add_edge(node, neighbor)
                    
        return G
    
    def parse_json(self, filepath: str) -> Dict[str, Any]:
        """Parse JSON input file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        if 'adjacency_matrix' in data:
            self.graph = self.parse_adjacency_matrix(
                data['adjacency_matrix'], 
                data.get('labels', None)
            )
        elif 'adjacency_dict' in data:
            self.graph = self.parse_adjacency_dict(data['adjacency_dict'])
        elif 'edge_list' in data:
            self.graph = self.parse_edge_list(data['edge_list'])
        else:
            raise ValueError("Input must contain 'adjacency_matrix', 'adjacency_dict', or 'edge_list'")
        
        self.constraints = data.get('constraints', {})
        return {'graph': self.graph, 'constraints': self.constraints}