# visualizer.py
"""
Visualization utilities for graphs and floorplans
"""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import networkx as nx
from typing import Dict, List, Tuple, Any, Set
import numpy as np

class Visualizer:
    def __init__(self, save_dir: str = "visualizations"):
        self.save_dir = save_dir
        self.figure_counter = 0
        import os
        os.makedirs(save_dir, exist_ok=True)
    
    def visualize_graph(self, G: nx.Graph, title: str = "Graph", 
                       highlight_triangles: List[List[str]] = None,
                       highlight_edges: Set[Tuple[str, str]] = None,
                       save_name: str = None):
        """Visualize a graph with optional highlighting"""
        plt.figure(figsize=(12, 8))
        
        # Use spring layout for better visualization
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        
        # Draw all edges first (in gray)
        nx.draw_networkx_edges(G, pos, edge_color='gray', width=1, alpha=0.5)
        
        # Highlight specific edges if provided
        if highlight_edges:
            edge_list = [(u, v) for u, v in highlight_edges if G.has_edge(u, v)]
            if edge_list:
                nx.draw_networkx_edges(G, pos, edgelist=edge_list, 
                                      edge_color='red', width=3)
        
        # Highlight triangles if provided
        if highlight_triangles:
            colors = plt.cm.Set3(np.linspace(0, 1, len(highlight_triangles)))
            for i, triangle in enumerate(highlight_triangles):
                # Draw triangle edges
                triangle_edges = [
                    (triangle[0], triangle[1]),
                    (triangle[1], triangle[2]),
                    (triangle[2], triangle[0])
                ]
                for edge in triangle_edges:
                    if G.has_edge(edge[0], edge[1]):
                        nx.draw_networkx_edges(G, pos, edgelist=[edge],
                                              edge_color=[colors[i]], width=2)
        
        # Draw nodes
        node_colors = []
        for node in G.nodes():
            if 'n' in str(node) and str(node).startswith('n'):
                node_colors.append('lightgreen')  # New vertices from subdivision
            else:
                node_colors.append('lightblue')    # Original vertices
        
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                              node_size=500, alpha=0.9)
        
        # Draw labels
        nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')
        
        plt.title(title, fontsize=14, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        
        if save_name:
            filepath = f"{self.save_dir}/{save_name}.png"
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        plt.close()  # Close the plot instead of showing it
    
    def visualize_alt_graph(self, G_alt: nx.Graph, title: str = "Alternative Graph (Vertex Cover)",
                           vertex_cover: Set = None, save_name: str = None):
        """Visualize the alternative graph for vertex cover problem"""
        plt.figure(figsize=(12, 8))
        
        # Create positions for better visualization
        pos = nx.spring_layout(G_alt, k=3, iterations=50, seed=42)
        
        # Draw edges
        nx.draw_networkx_edges(G_alt, pos, edge_color='gray', width=1, alpha=0.5)
        
        # Draw nodes with different colors for vertex cover
        node_colors = []
        for node in G_alt.nodes():
            if vertex_cover and node in vertex_cover:
                node_colors.append('red')  # Vertex in cover
            else:
                node_colors.append('lightgray')  # Not in cover
        
        nx.draw_networkx_nodes(G_alt, pos, node_color=node_colors,
                              node_size=700, alpha=0.9)
        
        # Draw labels (edge pairs)
        labels = {node: f"{node[0]}-{node[1]}" for node in G_alt.nodes()}
        nx.draw_networkx_labels(G_alt, pos, labels, font_size=8)
        
        plt.title(title, fontsize=14, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        
        if save_name:
            filepath = f"{self.save_dir}/{save_name}.png"
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        plt.close()  # Close the plot instead of showing it
    
    def visualize_rectangles(self, rectangles: Dict, title: str = "Rectangular Dual",
                           merged_rooms: Dict = None, save_name: str = None):
        """Visualize the rectangular dual layout"""
        fig, ax = plt.subplots(1, 1, figsize=(12, 10))
        
        # Color palette
        colors = plt.cm.Set3(np.linspace(0, 1, len(rectangles)))
        color_map = {}
        
        # Find bounds
        min_x = min_y = float('inf')
        max_x = max_y = float('-inf')
        
        for label, rect in rectangles.items():
            min_x = min(min_x, rect.x)
            min_y = min(min_y, rect.y)
            max_x = max(max_x, rect.x + rect.width)
            max_y = max(max_y, rect.y + rect.height)
        
        # Draw rectangles
        for i, (label, rect) in enumerate(rectangles.items()):
            # Determine color based on merging
            if merged_rooms:
                # Find which room this rectangle belongs to
                parent_room = None
                for room_id, room_rects in merged_rooms.items():
                    if any(r.label == label for r in room_rects):
                        parent_room = room_id
                        break
                
                if parent_room not in color_map:
                    color_map[parent_room] = colors[len(color_map) % len(colors)]
                color = color_map[parent_room]
            else:
                color = colors[i % len(colors)]
            
            # Create rectangle patch
            rect_patch = patches.Rectangle(
                (rect.x, rect.y), rect.width, rect.height,
                linewidth=2, edgecolor='black', facecolor=color, alpha=0.6
            )
            ax.add_patch(rect_patch)
            
            # Add label
            cx = rect.x + rect.width / 2
            cy = rect.y + rect.height / 2
            ax.text(cx, cy, label, fontsize=10, fontweight='bold',
                   ha='center', va='center')
        
        # Set axis properties
        ax.set_xlim(min_x - 10, max_x + 10)
        ax.set_ylim(min_y - 10, max_y + 10)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('X coordinate')
        ax.set_ylabel('Y coordinate')
        
        plt.tight_layout()
        
        if save_name:
            filepath = f"{self.save_dir}/{save_name}.png"
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        plt.close()  # Close the plot instead of showing it
    
    def visualize_floorplan(self, merged_rooms: Dict, shape_classifications: Dict,
                          title: str = "Final Floorplan with Shapes", save_name: str = None):
        """Visualize the final floorplan with room shapes"""
        fig, ax = plt.subplots(1, 1, figsize=(14, 10))
        
        # Color map for different shapes
        shape_colors = {
            'RECTANGULAR': 'lightblue',
            'L-SHAPED': 'lightgreen',
            'T-SHAPED': 'lightyellow',
            'F-SHAPED': 'lightcoral',
            'C-SHAPED': 'lightpink',
            'PLUS-SHAPED': 'lightsalmon',
            'STAIR-SHAPED': 'lightgray'
        }
        
        # Find bounds
        min_x = min_y = float('inf')
        max_x = max_y = float('-inf')
        
        for room_id, room_rects in merged_rooms.items():
            for rect in room_rects:
                min_x = min(min_x, rect.x)
                min_y = min(min_y, rect.y)
                max_x = max(max_x, rect.x + rect.width)
                max_y = max(max_y, rect.y + rect.height)
        
        # Draw merged rooms
        for room_id, room_rects in merged_rooms.items():
            shape = shape_classifications.get(room_id, 'UNKNOWN')
            color = shape_colors.get(shape, 'white')
            
            # Draw all rectangles for this room
            for rect in room_rects:
                rect_patch = patches.Rectangle(
                    (rect.x, rect.y), rect.width, rect.height,
                    linewidth=1, edgecolor='black', facecolor=color, alpha=0.7
                )
                ax.add_patch(rect_patch)
            
            # Calculate center of room for label
            if room_rects:
                cx = sum(r.x + r.width/2 for r in room_rects) / len(room_rects)
                cy = sum(r.y + r.height/2 for r in room_rects) / len(room_rects)
                
                # Add room label and shape
                ax.text(cx, cy, f"{room_id}\n({shape})", 
                       fontsize=9, fontweight='bold',
                       ha='center', va='center',
                       bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
        
        # Add legend
        legend_elements = []
        for shape, color in shape_colors.items():
            if shape in shape_classifications.values():
                legend_elements.append(patches.Patch(facecolor=color, 
                                                    edgecolor='black',
                                                    label=shape, alpha=0.7))
        
        ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
        
        # Set axis properties
        ax.set_xlim(min_x - 20, max_x + 20)
        ax.set_ylim(min_y - 20, max_y + 20)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('X coordinate')
        ax.set_ylabel('Y coordinate')
        
        plt.tight_layout()
        
        if save_name:
            filepath = f"{self.save_dir}/{save_name}.png"
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        plt.close()  # Close the plot instead of showing it