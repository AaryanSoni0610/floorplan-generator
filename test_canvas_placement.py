#!/usr/bin/env python3
"""
Test script for canvas-based room placement
"""

import networkx as nx
from canvas_placer import CanvasPlacer
from input_parser import InputParser

def test_canvas_placement():
    """Test the canvas-based placement approach"""
    
    # Create a simple test graph
    G = nx.Graph()
    G.add_edges_from([
        ('a', 'b'), ('b', 'c'), ('c', 'd'), 
        ('a', 'g'), ('b', 'g'), ('c', 'g'),
        ('g', 'h'), ('h', 'i')
    ])
    
    print("="*60)
    print("TESTING CANVAS-BASED ROOM PLACEMENT")
    print("="*60)
    print(f"Test graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    print(f"Nodes: {list(G.nodes())}")
    print(f"Edges: {list(G.edges())}")
    
    # Create canvas placer
    canvas_placer = CanvasPlacer(canvas_size=400)
    
    # Place rooms
    room_positions = canvas_placer.place_rooms(G)
    
    # Optimize layout
    canvas_placer.optimize_layout()
    
    # Get stats
    stats = canvas_placer.get_layout_stats()
    
    print(f"\nPlacement Results:")
    print(f"Rooms placed: {stats['total_rooms']}")
    print(f"Canvas coverage: {stats['coverage_percentage']:.1f}%")
    
    print(f"\nRoom positions:")
    for room_id, (x, y, w, h) in room_positions.items():
        print(f"  {room_id}: ({x}, {y}) size {w}x{h}")
    
    # Visualize
    try:
        canvas_placer.visualize_layout(
            title="Test Canvas Layout", 
            save_name="test_canvas_layout"
        )
        print(f"\n✓ Visualization saved as test_canvas_layout.png")
    except Exception as e:
        print(f"\n⚠ Visualization failed: {e}")
    
    return room_positions

def test_with_figure7():
    """Test with Figure 7 input"""
    print("\n" + "="*60)
    print("TESTING WITH FIGURE 7 INPUT")
    print("="*60)
    
    # Load Figure 7 data
    parser = InputParser()
    input_data = parser.parse_json("figure7_input.json")
    G = input_data['graph']
    
    print(f"Figure 7 graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
    # Create canvas placer
    canvas_placer = CanvasPlacer(canvas_size=500)
    
    # Place rooms
    room_positions = canvas_placer.place_rooms(G)
    
    # Optimize layout
    canvas_placer.optimize_layout()
    
    # Get stats
    stats = canvas_placer.get_layout_stats()
    
    print(f"\nFigure 7 Results:")
    print(f"Rooms placed: {stats['total_rooms']}")
    print(f"Canvas coverage: {stats['coverage_percentage']:.1f}%")
    
    # Visualize
    try:
        canvas_placer.visualize_layout(
            title="Figure 7 Canvas Layout", 
            save_name="figure7_canvas_layout"
        )
        print(f"\n✓ Figure 7 visualization saved as figure7_canvas_layout.png")
    except Exception as e:
        print(f"\n⚠ Figure 7 visualization failed: {e}")
    
    return room_positions

if __name__ == "__main__":
    # Test simple graph
    test_canvas_placement()
    
    # Test with Figure 7
    test_with_figure7()
    
    print("\n" + "="*60)
    print("CANVAS PLACEMENT TESTING COMPLETE")
    print("="*60)