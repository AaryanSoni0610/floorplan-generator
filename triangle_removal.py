# triangle_removal.py
"""
Algorithm 3: Remove separating triangles by edge subdivision
"""
import networkx as nx
from typing import Set, Dict, Tuple, List

class TriangleRemover:
    def __init__(self):
        self.parent_child_map = {}
        self.vertex_counter = 0
        
    def subdivide_edge(self, G: nx.Graph, edge: Tuple[str, str]) -> str:
        """Subdivide an edge by inserting a new vertex"""
        u, v = edge
        
        # Create new vertex name
        new_vertex = f"n{self.vertex_counter}"
        self.vertex_counter += 1
        
        # Remove original edge if it exists
        if G.has_edge(u, v):
            G.remove_edge(u, v)
        
            # Add new vertex and edges
            G.add_node(new_vertex)
            G.add_edge(u, new_vertex)
            G.add_edge(new_vertex, v)
            
            # Track parent-child relationship
            self.parent_child_map[new_vertex] = (u, v)
            
            return new_vertex
        return None
    
    def remove_separating_triangles(self, G: nx.Graph, edges_to_subdivide: Set[Tuple[str, str]]) -> nx.Graph:
        """
        Algorithm 3: Remove separating triangles by subdividing edges
        """
        G_modified = G.copy()
        
        for edge in edges_to_subdivide:
            # Edge format from vertex cover is tuple of edges, extract actual vertices
            if isinstance(edge, tuple) and len(edge) == 2:
                self.subdivide_edge(G_modified, edge)
        
        # Triangulate the graph
        G_modified = self.triangulate_graph(G_modified)
        
        return G_modified
    
    def triangulate_graph(self, G: nx.Graph) -> nx.Graph:
        """Ensure the graph is properly triangulated"""
        # For planar graphs, add edges to make all faces triangular
        if not nx.is_connected(G):
            return G
            
        # Check if graph is planar
        is_planar, _ = nx.check_planarity(G)
        if not is_planar:
            return G
        
        # Simple triangulation: add edges between non-adjacent nodes in cycles
        cycles = nx.minimum_cycle_basis(G)
        for cycle in cycles:
            if len(cycle) > 3:
                # Add chord to break larger cycles
                for i in range(len(cycle)):
                    for j in range(i+2, min(i+3, len(cycle))):
                        if j % len(cycle) != (i+1) % len(cycle):
                            if not G.has_edge(cycle[i], cycle[j % len(cycle)]):
                                G.add_edge(cycle[i], cycle[j % len(cycle)])
        
        return G