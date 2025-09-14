# main.py
"""
Main pipeline with corrected vertex cover logic - Memory optimized for all alt graphs
"""
import json
import sys
import gc
from typing import Dict, Any
import networkx as nx
import matplotlib.pyplot as plt

from input_parser import InputParser
from alt_graph import AltGraphGenerator
from vertex_cover import VertexCoverSolver
from triangle_removal import TriangleRemover
from canvas_placer import CanvasPlacer
from shape_identifier import ShapeIdentifier
from visualizer import Visualizer

class FloorplanGenerator:
    def __init__(self, visualize: bool = True):
        self.parser = InputParser()
        self.alt_gen = AltGraphGenerator()
        self.vc_solver = VertexCoverSolver()
        self.canvas_placer = CanvasPlacer()
        self.shape_id = ShapeIdentifier()
        self.visualizer = Visualizer() if visualize else None
        self.visualize = visualize
    
    def generate_floorplan(self, input_data: Dict[str, Any], output_file: str = "floorplan_results.json") -> Dict[str, Any]:
        """
        Complete pipeline for floorplan generation with memory optimization for all alt graphs
        """
        # Step 1: Get input graph
        G = input_data['graph']
        print(f"\n{'='*60}")
        print(f"STARTING FLOORPLAN GENERATION PIPELINE")
        print(f"{'='*60}")
        print(f"Input graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
        
        # Visualize input graph
        if self.visualize:
            self.visualizer.visualize_graph(
                G, 
                title="Step 1: Input Graph (Figure 7)",
                save_name="01_input_graph"
            )
        
        # Step 2: Find separating triangles
        print(f"\n{'='*60}")
        print(f"STEP 2: FINDING SEPARATING TRIANGLES")
        print(f"{'='*60}")
        
        # Get the count of alternative graphs first (pass constraints for optimized counting)
        user_constraints = input_data.get('constraints', {})
        alt_graph_count = self.alt_gen.count_alt_graphs(G, user_constraints)
        
        print(f"Separating triangles found: {len(self.alt_gen.separating_triangles)}")
        for i, triangle in enumerate(self.alt_gen.separating_triangles):
            print(f"  Triangle {i+1}: {triangle}")
        
        print(f"\nWill generate {alt_graph_count} different alternative graphs")
        
        # Visualize input graph with highlighted triangles
        if self.visualize:
            self.visualizer.visualize_graph(
                G,
                title="Step 2a: Input Graph with Separating Triangles",
                highlight_triangles=self.alt_gen.separating_triangles,
                save_name="02a_graph_with_triangles"
            )
        
        # Initialize results file with metadata
        metadata = {
            'input_graph': {
                'nodes': list(G.nodes()),
                'edges': list(G.edges())
            },
            'separating_triangles': self.alt_gen.separating_triangles,
            'num_alt_graphs': alt_graph_count,
            'results': []
        }
        
        # Write initial metadata
        with open(output_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        solution_counter = 0
        
        # Process each alternative graph using generator (memory efficient)
        for alt_idx, G_alt in enumerate(self.alt_gen.generate_alt_graphs_generator(G, user_constraints)):
            print(f"\n{'='*60}")
            print(f"PROCESSING ALTERNATIVE GRAPH {alt_idx+1}/{alt_graph_count}")
            print(f"{'='*60}")
            print(f"Alternative graph {alt_idx+1}: {G_alt.number_of_nodes()} vertices, {G_alt.number_of_edges()} edges")
            
            try:
                # Process this alternative graph
                result = self._process_single_alt_graph(G, G_alt, alt_idx, solution_counter)
                
                if result:
                    solution_counter += 1
                    
                    # Append result to file immediately (streaming approach)
                    self._append_result_to_file(output_file, result)
                    
                    # Print progress
                    if solution_counter % 10 == 0:
                        print(f"✓ Processed {solution_counter} solutions so far...")
                
            except Exception as e:
                print(f"❌ Error processing alt graph {alt_idx+1}: {e}")
                continue
            
            finally:
                # Force cleanup after each iteration
                del G_alt
                gc.collect()
                
                # Clear matplotlib figures periodically
                if self.visualize and alt_idx % 5 == 0:
                    plt.close('all')
                    plt.clf()
                    plt.cla()
        
        print(f"\n{'='*60}")
        print(f"PROCESSING COMPLETE")
        print(f"{'='*60}")
        print(f"Total solutions generated: {solution_counter}")
        
        # Final cleanup
        gc.collect()
        
        return {
            'total_solutions': solution_counter,
            'output_file': output_file
        }
    
    def _process_single_alt_graph(self, G_original, G_alt, alt_idx, solution_counter):
        """Process a single alternative graph and return result using canvas-based placement"""
        
        # Visualize this alternative graph (limit visualizations)
        if self.visualize and alt_idx < 20:  # Only visualize first 20
            self.visualizer.visualize_alt_graph(
                G_alt,
                title=f"Alternative Graph {alt_idx+1}",
                save_name=f"02b_alt_graph_{alt_idx+1}"
            )
        
        # Step 3: Find vertex cover
        v_cover = self.vc_solver.find_vertex_cover(G_alt)
        print(f"Vertex cover size: {len(v_cover)}")
        
        # Step 4: Remove separating triangles to get simplified graph
        tri_remover = TriangleRemover()
        G_simplified = tri_remover.remove_separating_triangles(G_original, v_cover)
        print(f"Simplified graph: {G_simplified.number_of_nodes()} nodes, {G_simplified.number_of_edges()} edges")
        
        # Step 5: Use canvas-based placement instead of rectangular dual
        room_positions = self.canvas_placer.place_rooms(G_simplified)
        print(f"Placed {len(room_positions)} rooms on canvas")
        
        # Step 6: Optimize layout to reduce white space
        self.canvas_placer.optimize_layout()
        layout_stats = self.canvas_placer.get_layout_stats()
        print(f"Canvas coverage: {layout_stats['coverage_percentage']:.1f}%")
        
        # Step 7: Identify room shapes from their canvas positions
        shape_classifications = self.shape_id.classify_rooms_from_positions(room_positions)
        
        # Visualize final floorplan (limit visualizations)
        if self.visualize and alt_idx < 10:  # Only visualize first 10 final results
            self.canvas_placer.visualize_layout(
                title=f"Final Floorplan (Alt {alt_idx+1})",
                save_name=f"07_final_floorplan_alt_{alt_idx+1}"
            )
        
        # Create result object
        result = {
            'solution_id': solution_counter + 1,
            'alt_graph_id': alt_idx + 1,
            'vertex_cover_size': len(v_cover),
            'num_rooms': len(room_positions),
            'canvas_coverage': layout_stats['coverage_percentage'],
            'room_positions': room_positions,
            'shape_classifications': shape_classifications,
            'shape_summary': self._get_shape_summary(shape_classifications)
        }
        
        # Clean up large objects immediately
        del tri_remover, G_simplified, room_positions, v_cover
        gc.collect()
        
        return result
    
    def _get_shape_summary(self, shape_classifications):
        """Get summary of shapes for this solution"""
        shape_counts = {}
        for shape in shape_classifications.values():
            shape_counts[shape] = shape_counts.get(shape, 0) + 1
        return shape_counts
    
    def _append_result_to_file(self, output_file, result):
        """Append a single result to the JSON file"""
        # Read current data
        with open(output_file, 'r') as f:
            data = json.load(f)
        
        # Append new result
        data['results'].append(result)
        
        # Write back
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def run_from_file(self, filepath: str, output_file: str = "floorplan_results.json"):
        """Run the complete pipeline from input file"""
        # Parse input
        input_data = self.parser.parse_json(filepath)
        
        # Generate floorplan with memory optimization
        results = self.generate_floorplan(input_data, output_file)
        
        print(f"\n{'='*60}")
        print(f"PIPELINE COMPLETE")
        print(f"{'='*60}")
        print(f"Results saved to {output_file}")
        print(f"Total solutions processed: {results['total_solutions']}")
        
        if self.visualize:
            print(f"Visualizations saved to visualizations/ directory")
        
        # Analyze final results
        self._analyze_results(output_file)
        
        return results
    
    def _analyze_results(self, output_file):
        """Analyze the final results file"""
        with open(output_file, 'r') as f:
            data = json.load(f)
        
        results = data['results']
        
        print(f"\n{'='*60}")
        print(f"FINAL ANALYSIS")
        print(f"{'='*60}")
        print(f"Input: {len(data['input_graph']['nodes'])} nodes, {len(data['input_graph']['edges'])} edges")
        print(f"Separating triangles: {len(data['separating_triangles'])}")
        print(f"Alternative graphs generated: {data['num_alt_graphs']}")
        print(f"Valid solutions: {len(results)}")
        
        if not results:
            print("No valid solutions found!")
            return
        
        # Analyze shape distribution
        all_shapes = {}
        for result in results:
            for shape, count in result['shape_summary'].items():
                all_shapes[shape] = all_shapes.get(shape, 0) + count
        
        print(f"\nShape distribution across all solutions:")
        for shape, count in sorted(all_shapes.items()):
            print(f"  {shape}: {count}")
        
        # Find best solutions
        best_non_rect = max(results, key=lambda x: sum(count for shape, count in x['shape_summary'].items() if shape != 'RECTANGULAR'))
        best_coverage = max(results, key=lambda x: x['canvas_coverage'])
        
        print(f"\nBest solution (most non-rectangular): #{best_non_rect['solution_id']}")
        print(f"  Non-rectangular rooms: {sum(count for shape, count in best_non_rect['shape_summary'].items() if shape != 'RECTANGULAR')}")
        
        print(f"\nBest coverage solution: #{best_coverage['solution_id']}")
        print(f"  Canvas coverage: {best_coverage['canvas_coverage']:.1f}%")
        print(f"  Total rooms: {best_coverage['num_rooms']}")

def create_example_input():
    """Create example input based on Figure 7 from the paper"""
    example = {
        "adjacency_dict": {
            "a": ["b", "g", "h"],
            "b": ["a", "g", "c"],
            "c": ["b", "g", "d"],
            "d": ["c", "g", "k", "f", "e", "j"],
            "e": ["d", "f", "j"],
            "f": ["d", "e", "j", "k"],
            "g": ["a", "b", "c", "d", "h", "k"],
            "h": ["a", "g", "i", "k"],
            "i": ["h", "k", "j"],
            "j": ["d", "e", "f", "i", "k"],
            "k": ["d", "f", "g", "h", "i", "j"]
        },
        "constraints": {
            "desired_shapes": ["L-SHAPED", "T-SHAPED", "F-SHAPED"],
            "room_sizes": {}
        }
    }
    
    with open("example_input.json", "w") as f:
        json.dump(example, f, indent=2)
    
    print("Created example_input.json based on Figure 7 from the paper")
    return "example_input.json"

if __name__ == "__main__":
    # Create example input if no file provided
    if len(sys.argv) < 2:
        print("No input file provided. Creating example from Figure 7...")
        input_file = create_example_input()
    else:
        input_file = sys.argv[1]
    
    # Check for --no-viz flag
    visualize = "--no-viz" not in sys.argv
    
    # Run the generator
    generator = FloorplanGenerator(visualize=visualize)
    generator.run_from_file(input_file)
    
    if visualize:
        print("\n" + "="*60)
        print("All visualizations have been generated and saved!")
        print("Check the 'visualizations' directory for all images.")
        print("="*60)