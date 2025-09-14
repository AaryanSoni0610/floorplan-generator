# vertex_cover.py
"""
Algorithm 2: Find vertex cover for each alternative graph
"""
import networkx as nx
import random
from typing import Set, Tuple, List

class VertexCoverSolver:
    def find_vertex_cover(self, G: nx.Graph) -> Set[Tuple[str, str]]:
        """
        Algorithm 2: 2-approximation algorithm for vertex cover
        """
        G_copy = G.copy()
        V_cover = set()
        
        while G_copy.number_of_edges() > 0:
            # Line 4: Select random edge
            edges = list(G_copy.edges())
            if not edges:
                break
            u, v = random.choice(edges)
            
            # Line 5: Add both vertices to cover
            V_cover.add(u)
            V_cover.add(v)
            
            # Lines 6-10: Remove all incident edges
            edges_to_remove = []
            for edge in G_copy.edges():
                if u in edge or v in edge:
                    edges_to_remove.append(edge)
            
            G_copy.remove_edges_from(edges_to_remove)
        
        return V_cover