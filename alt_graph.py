# alt_graph.py
"""
Algorithm 1: Transform adjacency graph into vertex cover problem
CORRECTED: Generate all possible alternative graphs
"""
import networkx as nx
import gc
from itertools import combinations, product
from typing import Set, List, Tuple, Dict, Optional

class AltGraphGenerator:
    def __init__(self):
        self.separating_triangles = []
        
    def find_separating_triangles(self, G: nx.Graph, user_constraints: Optional[Dict] = None) -> List[List[str]]:
        """
        Find all separating triangles in the graph.
        A triangle is separating if removing its vertices increases the number of connected components.
        Memory optimized version with set-based deduplication and spatial constraint support.
        """
        all_triangles_set = set()
        
        # Step 1: Find all 3-cycles (triangles) in the graph using sets for deduplication.
        for node in G.nodes():
            neighbors = list(G.neighbors(node))
            if len(neighbors) < 2:
                continue
            for i in range(len(neighbors)):
                for j in range(i + 1, len(neighbors)):
                    neighbor1 = neighbors[i]
                    neighbor2 = neighbors[j]
                    if G.has_edge(neighbor1, neighbor2):
                        # Use frozenset for hashable triangle representation
                        triangle_set = frozenset([node, neighbor1, neighbor2])
                        all_triangles_set.add(triangle_set)
        
        # Convert back to sorted lists for consistent representation
        all_triangles = [sorted(list(triangle)) for triangle in all_triangles_set]
        
        print(f"Found {len(all_triangles)} unique triangles, checking which are separating...")
        
        # Filter for user constraints if provided
        if user_constraints and 'spatial_constraints' in user_constraints:
            filtered_triangles = self._identify_user_required_triangles(all_triangles, user_constraints['spatial_constraints'])
            # Use only the constraint-compliant triangles
            all_triangles = filtered_triangles
            print(f"Filtered triangles based on spatial constraints: {len(all_triangles)} remaining")
        
        # Step 2: Check which of these triangles are "separating".
        
        # Get the initial number of connected components in the original graph.
        initial_components = nx.number_connected_components(G)
        
        separating_triangles_list = []
        
        # Memory optimization: Process triangles in batches and limit total checks
        max_triangles_to_check = len(all_triangles)  # Reduced limit for constraint-aware processing
        
        # Iterate through each found triangle to test if it's a separating one.
        for idx, triangle in enumerate(all_triangles[:max_triangles_to_check]):
            # Create a temporary copy of the graph to avoid modifying the original.
            G_temp = G.copy()
            
            # Remove the three vertices of the current triangle from the temporary graph.
            G_temp.remove_nodes_from(triangle)
            
            # A triangle cannot be separating if removing it leaves an empty graph.
            if G_temp.number_of_nodes() == 0:
                continue
            
            # Calculate the number of connected components after removing the triangle's vertices.
            components_after_removal = nx.number_connected_components(G_temp)
            
            # According to the definition, if the number of components has increased,
            # then the triangle is a separating triangle.
            if components_after_removal > initial_components:
                separating_triangles_list.append(triangle)
                
                # Apply constraint filtering if user constraints exist
                if user_constraints and 'spatial_constraints' in user_constraints:
                    if self._triangle_satisfies_constraints(triangle, user_constraints['spatial_constraints']):
                        print(f"Found constrainted separating triangle: {triangle}")
                        # If we found a triangle that satisfies constraints, we might want to prioritize it
                        # For now, we continue to find all separating triangles
            
            # Clean up temporary graph immediately
            del G_temp
            
            # Progress reporting for large numbers of triangles
            if (idx + 1) % 5 == 0:
                print(f"Checked {idx + 1}/{max_triangles_to_check} triangles, found {len(separating_triangles_list)} separating...")
                gc.collect()  # Force garbage collection every 5 triangles
                
        if len(all_triangles) > max_triangles_to_check:
            print(f"Limited triangle checking to first {max_triangles_to_check} out of {len(all_triangles)} total triangles")
                
        self.separating_triangles = separating_triangles_list
        print(f"Final result: {len(separating_triangles_list)} separating triangles found")
        return separating_triangles_list
    
    def generate_all_alt_graphs(self, G: nx.Graph, user_constraints: Optional[Dict] = None) -> List[nx.Graph]:
        """
        Generate ALL possible alternative graphs for vertex cover problem
        Each triangle can have different edge selections (at least 2 edges)
        """
        sep_tri = self.find_separating_triangles(G, user_constraints)
        
        if not sep_tri:
            return []
        
        # For each triangle, generate possible edge selections (at least 2 edges)
        triangle_edge_options = []
        
        for triangle in sep_tri:
            edges = [
                tuple(sorted([triangle[0], triangle[1]])),
                tuple(sorted([triangle[1], triangle[2]])),
                tuple(sorted([triangle[2], triangle[0]]))
            ]
            
            # Each triangle must have at least 2 edges selected
            # Options: select 2 edges or all 3 edges
            options = []
            # All combinations of 2 edges
            for combo in combinations(edges, 2):
                options.append(list(combo))
            # All 3 edges
            options.append(edges)
            
            triangle_edge_options.append(options)
        
        # Generate all combinations of edge selections across triangles
        all_combinations = list(product(*triangle_edge_options))
        
        # Create alternative graphs for each combination
        alt_graphs = []
        
        for combination in all_combinations:
            V_prime = set()
            
            # Add all selected edges to V_prime
            for edge_set in combination:
                for edge in edge_set:
                    V_prime.add(edge)
            
            # Create G_alt with these vertices
            G_alt = nx.Graph()
            G_alt.add_nodes_from(V_prime)
            
            # Add edges between vertices in same triangle
            for i, triangle in enumerate(sep_tri):
                triangle_vertices = combination[i]
                # Connect all pairs within this triangle's selected edges
                for v1 in triangle_vertices:
                    for v2 in triangle_vertices:
                        if v1 != v2 and v1 in V_prime and v2 in V_prime:
                            # Check if they share a vertex (are in same triangle)
                            if set(v1) & set(v2):  # They share a common vertex
                                G_alt.add_edge(v1, v2)
            
            alt_graphs.append(G_alt)
        
        # Remove duplicates (graphs with same structure)
        unique_graphs = []
        for g in alt_graphs:
            is_duplicate = False
            for existing in unique_graphs:
                if nx.is_isomorphic(g, existing):
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_graphs.append(g)
        
        return unique_graphs
    
    def count_alt_graphs(self, G: nx.Graph, user_constraints: Optional[Dict] = None) -> int:
        """Count total number of alternative graphs without generating them"""
        self.separating_triangles = self.find_separating_triangles(G, user_constraints)
        
        if not self.separating_triangles:
            return 1
        
        # Limit the number of triangles to prevent exponential explosion
        # For practical purposes, limit to first 8 triangles (4^8 = 65,536 max)
        # If we have more than 10 separating triangles, further limit to 6 (4^6 = 4,096)
        if len(self.separating_triangles) > 10:
            limited_triangles = min(len(self.separating_triangles), 6)
            print(f"High number of separating triangles ({len(self.separating_triangles)}), limiting to {limited_triangles} for memory safety")
        else:
            limited_triangles = min(len(self.separating_triangles), 8)
        
        # For each triangle, we have options for which edges to include in V'
        # Each triangle must have at least 2 edges, so we have combinations:
        # - Choose 2 out of 3 edges: C(3,2) = 3 ways
        # - Choose all 3 edges: 1 way
        # Total per triangle: 4 ways
        total_graphs = 4 ** limited_triangles
        
        # Additional safety check: if still too many, cap at reasonable limit
        if total_graphs > 100000:  # 100k graphs max
            limited_triangles = 5  # 4^5 = 1,024 graphs
            total_graphs = 4 ** limited_triangles
            print(f"Capping at {limited_triangles} triangles for {total_graphs} graphs to prevent memory issues")
        
        return total_graphs
    
    def generate_alt_graphs_generator(self, G: nx.Graph, user_constraints: Optional[Dict] = None):
        """Generate all possible alternative graphs using proper Algorithm 1 logic"""
        sep_tri = self.find_separating_triangles(G, user_constraints)
        
        if not sep_tri:
            # If no separating triangles, return the original graph logic
            yield self._create_basic_alt_graph(G)
            return
        
        # Apply the same limiting logic as count_alt_graphs
        if len(sep_tri) > 10:
            limited_triangles = min(len(sep_tri), 6)
            print(f"High number of separating triangles ({len(sep_tri)}), limiting to {limited_triangles} for memory safety")
        else:
            limited_triangles = min(len(sep_tri), 8)
        
        # Additional safety check
        if 4 ** limited_triangles > 100000:
            limited_triangles = 5
            print(f"Capping at {limited_triangles} triangles for memory safety")
        
        # Limit to the calculated number of triangles
        sep_tri = sep_tri[:limited_triangles]
        print(f"Processing {len(sep_tri)} triangles (limited from {len(self.separating_triangles)} total)")
        
        # Generate all combinations of edge selections for each triangle
        triangle_edge_options = []
        
        for triangle in sep_tri:
            edges = [
                tuple(sorted([triangle[0], triangle[1]])),
                tuple(sorted([triangle[1], triangle[2]])),
                tuple(sorted([triangle[2], triangle[0]]))
            ]
            
            # Each triangle must have at least 2 edges selected
            options = []
            # All combinations of 2 edges
            for combo in combinations(edges, 2):
                options.append(list(combo))
            # All 3 edges
            options.append(edges)
            
            triangle_edge_options.append(options)
        
        # Generate all combinations of edge selections across triangles
        combination_count = 0
        for combination in product(*triangle_edge_options):
            yield self._create_alt_graph_from_combination(G, sep_tri, combination)
            combination_count += 1
            
            # Progress reporting for large numbers
            if combination_count % 1000 == 0:
                print(f"Generated {combination_count} alternative graphs...")
                
            # Additional safety break (should not be needed with limits above)
            if combination_count >= 100000:
                print(f"Reached safety limit of {combination_count} graphs, stopping generation")
                break
    
    def _create_basic_alt_graph(self, G: nx.Graph):
        """Create basic alternative graph when no separating triangles exist"""
        G_alt = nx.Graph()
        # Add all edges as vertices
        for edge in G.edges():
            G_alt.add_node(tuple(sorted(edge)))
        return G_alt
    
    def _create_alt_graph_from_combination(self, G: nx.Graph, sep_tri: List[List[str]], combination):
        """Create alternative graph from a specific edge combination"""
        V_prime = set()
        
        # Step 1: Add edges that appear in multiple triangles
        edge_triangle_count = {}
        for triangle in sep_tri:
            edges = [
                tuple(sorted([triangle[0], triangle[1]])),
                tuple(sorted([triangle[1], triangle[2]])),
                tuple(sorted([triangle[2], triangle[0]]))
            ]
            for edge in edges:
                edge_triangle_count[edge] = edge_triangle_count.get(edge, 0) + 1
        
        for edge, count in edge_triangle_count.items():
            if count > 1:
                V_prime.add(edge)
        
        # Step 2: Add selected edges from the combination
        for edge_set in combination:
            for edge in edge_set:
                V_prime.add(edge)
        
        # Step 3: Create the alternative graph
        G_alt = nx.Graph()
        G_alt.add_nodes_from(V_prime)
        
        # Step 4: Add edges between vertices that are in the same triangle
        for i, triangle in enumerate(sep_tri):
            triangle_vertices = combination[i]
            # Connect all pairs within this triangle's selected edges
            for v1 in triangle_vertices:
                for v2 in triangle_vertices:
                    if v1 != v2 and v1 in V_prime and v2 in V_prime:
                        # Check if they share a vertex (are in same triangle)
                        if set(v1) & set(v2):  # They share a common vertex
                            G_alt.add_edge(v1, v2)
        
        return G_alt
    
    def _identify_user_required_triangles(self, all_triangles: List, spatial_constraints: List[Dict]) -> List:
        """
        Identify triangles that are required to satisfy user spatial constraints.
        Only exact matches to the constraint specification are considered.
        """
        priority_triangles = []
        constrained_rooms = set()  # Track rooms that have explicit constraints
        
        for constraint in spatial_constraints:
            if constraint['type'] == 'surrounded_by':
                target_room = constraint['room']
                constrained_rooms.add(target_room)
                surrounding_rooms = set(constraint['surrounding_rooms'])
                
                print(f"Processing constraint for room '{target_room}': must be surrounded by {sorted(surrounding_rooms)}")
                
                # Find triangles that EXACTLY match the constraint specification
                for triangle in all_triangles:
                    triangle_set = set(triangle)
                    # Exact match: triangle must be exactly the surrounding rooms specified
                    if triangle_set == surrounding_rooms:
                        priority_triangles.append(triangle)
                        print(f"Found exact constraint triangle {triangle} for room {target_room}")
                        break  # Only one exact match possible per constraint
        
        # Filter out any triangles that contain constrained rooms but don't match their constraints
        filtered_triangles = []
        for triangle in all_triangles:
            triangle_set = set(triangle)
            # Check if this triangle contains any constrained room
            conflicting_rooms = triangle_set & constrained_rooms
            if conflicting_rooms:
                # This triangle contains a constrained room - only include if it's a priority triangle
                if triangle in priority_triangles:
                    filtered_triangles.append(triangle)
                else:
                    print(f"Filtering out triangle {triangle} - contains constrained room(s) {conflicting_rooms} but doesn't match constraint")
            else:
                # This triangle doesn't involve any constrained rooms - include it
                filtered_triangles.append(triangle)
        
        # Return priority triangles first, then non-conflicting triangles
        return priority_triangles + [t for t in filtered_triangles if t not in priority_triangles]
    
    def _triangle_satisfies_constraints(self, triangle: List, spatial_constraints: List[Dict]) -> bool:
        """
        Check if a triangle exactly satisfies any of the user's spatial constraints.
        """
        triangle_set = set(triangle)
        
        for constraint in spatial_constraints:
            if constraint['type'] == 'surrounded_by':
                surrounding_rooms = set(constraint['surrounding_rooms'])
                
                # Check if this triangle exactly matches the constraint specification
                if triangle_set == surrounding_rooms:
                    return True
        
        return False