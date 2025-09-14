# rectangular_dual.py
"""
Generate rectangular dual with proper adjacency constraints
"""
import networkx as nx
from typing import Dict, Tuple, List
import numpy as np

class Rectangle:
    def __init__(self, x: float, y: float, width: float, height: float, label: str):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.label = label
    
    def __repr__(self):
        return f"Rectangle({self.label}: x={self.x}, y={self.y}, w={self.width}, h={self.height})"
    
    def overlaps(self, other):
        """Check if this rectangle overlaps with another"""
        return not (self.x + self.width <= other.x or 
                   other.x + other.width <= self.x or
                   self.y + self.height <= other.y or
                   other.y + other.height <= self.y)
    
    def is_adjacent(self, other, tolerance=1):
        """Check if rectangles share an edge (are adjacent)"""
        # Check horizontal adjacency
        h_adjacent = (abs((self.x + self.width) - other.x) < tolerance or 
                     abs((other.x + other.width) - self.x) < tolerance)
        h_overlap = not (self.y + self.height <= other.y or other.y + other.height <= self.y)
        
        # Check vertical adjacency  
        v_adjacent = (abs((self.y + self.height) - other.y) < tolerance or
                     abs((other.y + other.height) - self.y) < tolerance)
        v_overlap = not (self.x + self.width <= other.x or other.x + other.width <= self.x)
        
        return (h_adjacent and h_overlap) or (v_adjacent and v_overlap)

class RectangularDualGenerator:
    def generate_rectangular_dual(self, G: nx.Graph) -> Dict[str, Rectangle]:
        """
        Generate rectangular dual with proper adjacency constraints
        """
        rectangles = {}
        nodes = list(G.nodes())
        n = len(nodes)
        
        if n == 0:
            return rectangles
        
        # Use spectral layout for initial positions
        try:
            pos = nx.spectral_layout(G, scale=100)
        except:
            pos = nx.spring_layout(G, scale=100, iterations=100, seed=42)
        
        # Convert positions to rectangles
        for node in nodes:
            x, y = pos[node]
            # Scale and offset positions
            x = (x + 1) * 100
            y = (y + 1) * 100
            rectangles[node] = Rectangle(x, y, 60, 60, node)
        
        # Iteratively adjust rectangles to satisfy constraints
        for iteration in range(50):
            adjustments_made = False
            
            # Check all pairs of rectangles
            for i, node1 in enumerate(nodes):
                for j, node2 in enumerate(nodes[i+1:], i+1):
                    rect1 = rectangles[node1]
                    rect2 = rectangles[node2]
                    
                    should_be_adjacent = G.has_edge(node1, node2)
                    
                    if should_be_adjacent:
                        # They should be adjacent but not overlapping
                        if rect1.overlaps(rect2):
                            # Separate overlapping rectangles
                            self._separate_rectangles(rect1, rect2)
                            adjustments_made = True
                        elif not rect1.is_adjacent(rect2):
                            # Move them closer to be adjacent
                            self._make_adjacent(rect1, rect2)
                            adjustments_made = True
                    else:
                        # They should not overlap
                        if rect1.overlaps(rect2):
                            self._separate_rectangles(rect1, rect2)
                            adjustments_made = True
            
            if not adjustments_made:
                break
        
        # Normalize positions to start from (0, 0)
        if rectangles:
            min_x = min(r.x for r in rectangles.values())
            min_y = min(r.y for r in rectangles.values())
            for rect in rectangles.values():
                rect.x -= min_x - 10
                rect.y -= min_y - 10
        
        return rectangles
    
    def _separate_rectangles(self, rect1: Rectangle, rect2: Rectangle):
        """Separate overlapping rectangles"""
        # Calculate overlap amounts
        overlap_x = min(rect1.x + rect1.width, rect2.x + rect2.width) - max(rect1.x, rect2.x)
        overlap_y = min(rect1.y + rect1.height, rect2.y + rect2.height) - max(rect1.y, rect2.y)
        
        # Separate in the direction with less overlap
        if overlap_x < overlap_y:
            # Separate horizontally
            if rect1.x < rect2.x:
                shift = (overlap_x + 2) / 2
                rect1.x -= shift
                rect2.x += shift
            else:
                shift = (overlap_x + 2) / 2
                rect2.x -= shift
                rect1.x += shift
        else:
            # Separate vertically
            if rect1.y < rect2.y:
                shift = (overlap_y + 2) / 2
                rect1.y -= shift
                rect2.y += shift
            else:
                shift = (overlap_y + 2) / 2
                rect2.y -= shift
                rect1.y += shift
    
    def _make_adjacent(self, rect1: Rectangle, rect2: Rectangle):
        """Move rectangles to be adjacent"""
        # Calculate centers
        cx1, cy1 = rect1.x + rect1.width/2, rect1.y + rect1.height/2
        cx2, cy2 = rect2.x + rect2.width/2, rect2.y + rect2.height/2
        
        # Determine primary direction
        dx = cx2 - cx1
        dy = cy2 - cy1
        
        if abs(dx) > abs(dy):
            # Align horizontally
            if dx > 0:
                # rect2 is to the right
                rect2.x = rect1.x + rect1.width + 1
            else:
                # rect2 is to the left
                rect2.x = rect1.x - rect2.width - 1
            # Align vertical centers
            rect2.y = rect1.y + (rect1.height - rect2.height) / 2
        else:
            # Align vertically
            if dy > 0:
                # rect2 is below
                rect2.y = rect1.y + rect1.height + 1
            else:
                # rect2 is above
                rect2.y = rect1.y - rect2.height - 1
            # Align horizontal centers
            rect2.x = rect1.x + (rect1.width - rect2.width) / 2