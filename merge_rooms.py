# merge_rooms.py
"""
Merge subdivided rectangles into final non-rectangular rooms
"""
from typing import Dict, List, Tuple
from rectangular_dual import Rectangle

class RoomMerger:
    def __init__(self, parent_child_map: Dict[str, Tuple[str, str]]):
        self.parent_child_map = parent_child_map
    
    def merge_rooms(self, rectangles: Dict[str, Rectangle], merge_strategy: str = "UNION") -> Dict[str, List[Rectangle]]:
        """
        Merge child rectangles with parent rectangles
        """
        merged_rooms = {}
        
        # Group rectangles by their parent relationships
        for child, (parent1, parent2) in self.parent_child_map.items():
            if child in rectangles:
                child_rect = rectangles[child]
                
                # Merge with first parent by default
                if parent1 not in merged_rooms:
                    merged_rooms[parent1] = []
                merged_rooms[parent1].append(child_rect)
        
        # Add non-merged rooms
        for node, rect in rectangles.items():
            if node not in self.parent_child_map:
                if node not in merged_rooms:
                    merged_rooms[node] = []
                merged_rooms[node].insert(0, rect)
        
        return merged_rooms