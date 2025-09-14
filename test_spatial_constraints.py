#!/usr/bin/env python3
"""
Test script for spatial constraints functionality
"""

import json
from input_parser import InputParser
from alt_graph import AltGraphGenerator

def test_spatial_constraints():
    """Test the spatial constraints implementation"""
    
    # Load test data
    with open('figure7_input.json', 'r') as f:
        data = json.load(f)
    
    # Parse input
    parser = InputParser()
    G = parser.parse_adjacency_dict(data['adjacency_dict'])
    constraints = data.get('constraints', {})
    
    print("="*60)
    print("TESTING SPATIAL CONSTRAINTS")
    print("="*60)
    print(f"Input graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    print(f"Spatial constraints: {len(constraints.get('spatial_constraints', []))}")
    
    # Test without constraints
    print("\n--- WITHOUT CONSTRAINTS ---")
    alt_gen1 = AltGraphGenerator()
    triangles1 = alt_gen1.find_separating_triangles(G)
    print(f"Found {len(triangles1)} separating triangles:")
    for i, triangle in enumerate(triangles1):
        print(f"  Triangle {i+1}: {triangle}")
    
    # Test with constraints
    print("\n--- WITH SPATIAL CONSTRAINTS ---")
    alt_gen2 = AltGraphGenerator()
    triangles2 = alt_gen2.find_separating_triangles(G, constraints)
    print(f"Found {len(triangles2)} separating triangles:")
    for i, triangle in enumerate(triangles2):
        print(f"  Triangle {i+1}: {triangle}")
    
    # Check if constraint triangle is prioritized
    constraint_triangle = ['a', 'b', 'g']  # The triangle that should surround room h
    if constraint_triangle in triangles2 or sorted(constraint_triangle) in triangles2:
        print(f"\n✓ SUCCESS: Constraint triangle {constraint_triangle} found in results")
    else:
        print(f"\n✗ WARNING: Constraint triangle {constraint_triangle} not found")
    
    # Show constraint matching triangles
    print(f"\nConstraint triangles found:")
    for constraint in constraints.get('spatial_constraints', []):
        target_room = constraint['room']
        surrounding_rooms = set(constraint['surrounding_rooms'])
        print(f"  Looking for room '{target_room}' surrounded by {surrounding_rooms}")
        
        matching_triangles = []
        for triangle in triangles2:
            triangle_set = set(triangle)
            # For "surrounded_by" constraints, the triangle should exactly match the surrounding rooms
            # The target room should NOT be part of the triangle vertices
            if triangle_set == surrounding_rooms:
                matching_triangles.append(triangle)
        
        print(f"  Found {len(matching_triangles)} matching triangles: {matching_triangles}")

if __name__ == "__main__":
    test_spatial_constraints()