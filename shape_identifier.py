# shape_identifier.py
"""
Algorithm 4: Identify and classify room shapes
"""
from typing import Dict, List, Tuple
from rectangular_dual import Rectangle

class ShapeIdentifier:
    def identify_shape(self, room_rectangles: List[Rectangle]) -> str:
        """
        Classify room shape based on component rectangles
        """
        if len(room_rectangles) == 1:
            return "RECTANGULAR"
        elif len(room_rectangles) == 2:
            return "L-SHAPED"
        elif len(room_rectangles) == 3:
            return "T-SHAPED"
        elif len(room_rectangles) == 4:
            return "F-SHAPED"
        elif len(room_rectangles) == 5:
            return "C-SHAPED"
        elif len(room_rectangles) >= 6:
            return "PLUS-SHAPED"
        else:
            return "STAIR-SHAPED"
    
    def classify_all_rooms(self, merged_rooms: Dict[str, List[Rectangle]]) -> Dict[str, str]:
        """Classify all rooms in the floorplan"""
        classifications = {}
        for room_id, rectangles in merged_rooms.items():
            classifications[room_id] = self.identify_shape(rectangles)
        return classifications
    
    def classify_rooms_from_positions(self, room_positions: Dict[str, Tuple[int, int, int, int]]) -> Dict[str, str]:
        """
        Classify room shapes based on canvas positions
        For now, simplified classification based on aspect ratio
        """
        classifications = {}
        
        for room_id, (x, y, width, height) in room_positions.items():
            aspect_ratio = width / height if height > 0 else 1.0
            
            # Simple shape classification based on aspect ratio and size
            if 0.8 <= aspect_ratio <= 1.2:
                # Nearly square
                classifications[room_id] = "RECTANGULAR"
            elif aspect_ratio > 2.0 or aspect_ratio < 0.5:
                # Very elongated - could be L-shaped when merged
                classifications[room_id] = "L-SHAPED" 
            elif width * height > 10000:  # Large rooms
                classifications[room_id] = "T-SHAPED"
            else:
                classifications[room_id] = "RECTANGULAR"
        
        return classifications