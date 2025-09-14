# canvas_placer.py
"""
Canvas-based room placement algorithm
Places rooms on a square canvas based on adjacency relationships
"""
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import Dict, List, Tuple, Set
import random

class CanvasPlacer:
    def __init__(self, canvas_size: int = 400):
        self.canvas_size = canvas_size
        self.room_positions = {}  # room_id -> (x, y, width, height)
        self.occupied_areas = []  # List of (x, y, width, height) rectangles
        
    def place_rooms(self, G: nx.Graph) -> Dict[str, Tuple[int, int, int, int]]:
        """
        Place all rooms on the canvas based on adjacency relationships with full area utilization
        Returns: Dict mapping room_id to (x, y, width, height)
        """
        print(f"Placing {G.number_of_nodes()} rooms on {self.canvas_size}x{self.canvas_size} canvas")
        
        # Reset state
        self.room_positions = {}
        self.occupied_areas = []
        
        # Calculate target room areas for better space utilization
        total_area = self.canvas_size * self.canvas_size
        num_rooms = G.number_of_nodes()
        target_area_per_room = total_area // num_rooms
        base_room_size = int(target_area_per_room ** 0.5)  # Square root for square rooms
        
        print(f"Target area per room: {target_area_per_room}, base size: {base_room_size}")
        
        # Step 1: Find a good starting room (corner room with ≤ 2 neighbors)
        start_room = self._find_corner_room(G)
        print(f"Starting with room '{start_room}' at corner")
        
        # Step 2: Place the first room at corner - larger initial size
        self._place_first_room(start_room, base_room_size)
        placed_rooms = {start_room}
        
        # Step 3: Place remaining rooms using adjacency-guided placement
        remaining_rooms = set(G.nodes()) - placed_rooms
        placement_queue = [(start_room, neighbor) for neighbor in G.neighbors(start_room)]
        
        while placement_queue and remaining_rooms:
            parent_room, next_room = placement_queue.pop(0)
            
            if next_room not in remaining_rooms:
                continue
                
            print(f"Placing room '{next_room}' adjacent to '{parent_room}'")
            
            # Try to place the room adjacent to its parent
            if self._place_adjacent_room(parent_room, next_room, G, base_room_size):
                placed_rooms.add(next_room)
                remaining_rooms.remove(next_room)
                
                # Add neighbors of newly placed room to queue
                for neighbor in G.neighbors(next_room):
                    if neighbor in remaining_rooms:
                        placement_queue.append((next_room, neighbor))
            else:
                # If placement fails, try alternative placement strategies
                if self._place_room_anywhere(next_room, G, placed_rooms, base_room_size):
                    placed_rooms.add(next_room)
                    remaining_rooms.remove(next_room)
        
        # Step 4: Place any remaining unplaced rooms
        for room in remaining_rooms:
            print(f"Force placing remaining room '{room}'")
            self._place_room_anywhere(room, G, placed_rooms, base_room_size)
            placed_rooms.add(room)
        
        # Step 5: Optimize layout to fill available space better
        self.optimize_layout()
        
        print(f"Placement complete: {len(self.room_positions)} rooms placed")
        return self.room_positions.copy()
    
    def _find_corner_room(self, G: nx.Graph) -> str:
        """Find a suitable room to start at corner (preferably with ≤ 2 neighbors)"""
        # Prefer rooms with fewer neighbors (corner/edge rooms)
        rooms_by_degree = sorted(G.nodes(), key=lambda x: G.degree(x))
        
        # Return the room with minimum degree
        corner_room = rooms_by_degree[0]
        print(f"Room '{corner_room}' has {G.degree(corner_room)} neighbors - good for corner")
        return corner_room
    
    def _place_first_room(self, room_id: str, base_size: int):
        """Place the first room at a corner with calculated size for better space utilization"""
        # Start with a larger initial room that scales with total rooms
        initial_width = max(base_size, self.canvas_size // 4)  # At least 1/4 of canvas
        initial_height = max(base_size, self.canvas_size // 4)
        
        self.room_positions[room_id] = (0, self.canvas_size - initial_height, initial_width, initial_height)
        self.occupied_areas.append((0, self.canvas_size - initial_height, initial_width, initial_height))
        
        print(f"Placed '{room_id}' at (0, {self.canvas_size - initial_height}) with size {initial_width}x{initial_height}")
    
    def _place_adjacent_room(self, parent_room: str, new_room: str, G: nx.Graph, base_size: int) -> bool:
        """Place a new room adjacent to an existing parent room with better space utilization"""
        if parent_room not in self.room_positions:
            return False
        
        parent_x, parent_y, parent_w, parent_h = self.room_positions[parent_room]
        
        # Calculate room size - be more aggressive about space usage
        new_neighbors = len([n for n in G.neighbors(new_room) if n not in self.room_positions])
        # Use larger minimum size and scale based on available space
        min_size = max(base_size // 2, self.canvas_size // 10)
        room_width = min_size + (new_neighbors * 15)  # Scale with neighbors
        room_height = min_size + (new_neighbors * 15)
        
        # Try different adjacent positions with priority on space utilization
        positions_to_try = [
            # Right of parent - extend to available space
            (parent_x + parent_w, parent_y, 
             min(room_width, self.canvas_size - (parent_x + parent_w)), 
             min(room_height, parent_h)),
            # Below parent - extend to available space
            (parent_x, parent_y - room_height, 
             min(room_width, parent_w), 
             min(room_height, parent_y)),
            # Above parent - extend to available space
            (parent_x, parent_y + parent_h, 
             min(room_width, parent_w), 
             min(room_height, self.canvas_size - (parent_y + parent_h))),
            # Left of parent - if there's space
            (max(0, parent_x - room_width), parent_y, 
             min(room_width, parent_x), 
             min(room_height, parent_h))
        ]
        
        for x, y, w, h in positions_to_try:
            # Ensure within canvas bounds and minimum size
            if (x < 0 or y < 0 or x + w > self.canvas_size or y + h > self.canvas_size or 
                w < min_size or h < min_size):
                continue
                
            # Check if position is free
            if not self._is_position_occupied(x, y, w, h):
                self.room_positions[new_room] = (x, y, w, h)
                self.occupied_areas.append((x, y, w, h))
                print(f"Placed '{new_room}' at ({x}, {y}) with size {w}x{h}")
                return True
        
        return False
    
    def _place_room_anywhere(self, room_id: str, G: nx.Graph, placed_rooms: Set[str], base_size: int) -> bool:
        """Place room in any available space on canvas with better space utilization"""
        # Try to find space near already placed neighbors
        neighbor_positions = []
        for neighbor in G.neighbors(room_id):
            if neighbor in placed_rooms:
                neighbor_positions.append(self.room_positions[neighbor])
        
        # Use the calculated base size, but allow for larger rooms
        room_size = max(base_size // 2, self.canvas_size // 8)
        
        # Try positions in a grid pattern, starting from areas near neighbors
        step = max(10, room_size // 4)
        for y in range(0, self.canvas_size - room_size, step):
            for x in range(0, self.canvas_size - room_size, step):
                if not self._is_position_occupied(x, y, room_size, room_size):
                    self.room_positions[room_id] = (x, y, room_size, room_size)
                    self.occupied_areas.append((x, y, room_size, room_size))
                    print(f"Placed '{room_id}' anywhere at ({x}, {y}) with size {room_size}x{room_size}")
                    return True
        
        # If no space found, place with overlap (better than not placing)
        x = random.randint(0, max(1, self.canvas_size - room_size))
        y = random.randint(0, max(1, self.canvas_size - room_size))
        self.room_positions[room_id] = (x, y, room_size, room_size)
        self.occupied_areas.append((x, y, room_size, room_size))
        print(f"Force placed '{room_id}' with potential overlap at ({x}, {y})")
        return True
    
    def _is_position_occupied(self, x: int, y: int, width: int, height: int) -> bool:
        """Check if a position overlaps with any occupied area"""
        new_rect = (x, y, width, height)
        
        for occupied_x, occupied_y, occupied_w, occupied_h in self.occupied_areas:
            if self._rectangles_overlap(new_rect, (occupied_x, occupied_y, occupied_w, occupied_h)):
                return True
        return False
    
    def _rectangles_overlap(self, rect1: Tuple[int, int, int, int], rect2: Tuple[int, int, int, int]) -> bool:
        """Check if two rectangles overlap"""
        x1, y1, w1, h1 = rect1
        x2, y2, w2, h2 = rect2
        
        return not (x1 + w1 <= x2 or x2 + w2 <= x1 or y1 + h1 <= y2 or y2 + h2 <= y1)
    
    def optimize_layout(self):
        """Optimize the layout to fill the canvas while preventing overlaps"""
        print("Optimizing layout for maximum space utilization (no overlaps)...")
        
        # Debug: Print initial positions
        print("Initial positions before optimization:")
        for room_id, (x, y, w, h) in self.room_positions.items():
            print(f"  {room_id}: ({x}, {y}) size {w}x{h}")
        
        max_iterations = 3
        for iteration in range(max_iterations):
            print(f"Optimization iteration {iteration + 1}")
            improvements_made = False
            
            # Sort rooms by current size (smallest first for better expansion opportunities)
            room_size_list = [(room_id, x, y, w, h, w*h) 
                             for room_id, (x, y, w, h) in self.room_positions.items()]
            room_size_list.sort(key=lambda x: x[5])  # Sort by area
            
            for room_id, x, y, w, h, area in room_size_list:
                original_area = w * h
                
                # Try expansion in each direction with overlap checking
                
                # 1. Try expanding rightward
                max_expansion_right = self._find_max_expansion_right(room_id, x, y, w, h)
                if max_expansion_right > 0:
                    new_width = w + max_expansion_right
                    print(f"  Rightward: max_expansion={max_expansion_right}, new_width={new_width}")
                    self._update_room_position(room_id, x, y, new_width, h)
                    print(f"Expanded '{room_id}' rightward from {w} to {new_width}")
                    improvements_made = True
                    w = new_width  # Update for next expansions
                
                # 2. Try expanding upward
                max_expansion_up = self._find_max_expansion_up(room_id, x, y, w, h)
                if max_expansion_up > 0:
                    new_height = h + max_expansion_up
                    self._update_room_position(room_id, x, y, w, new_height)
                    print(f"Expanded '{room_id}' upward from {h} to {new_height}")
                    improvements_made = True
                    h = new_height
                
                # 3. Try expanding downward (towards y=0)
                max_expansion_down = self._find_max_expansion_down(room_id, x, y, w, h)
                if max_expansion_down > 0:
                    new_y = y - max_expansion_down
                    new_height = h + max_expansion_down
                    self._update_room_position(room_id, x, new_y, w, new_height)
                    print(f"Expanded '{room_id}' downward from {h} to {new_height}")
                    improvements_made = True
                    h = new_height
                    y = new_y
                
                # 4. Try expanding leftward (less common but possible)
                max_expansion_left = self._find_max_expansion_left(room_id, x, y, w, h)
                if max_expansion_left > 0:
                    new_x = x - max_expansion_left
                    new_width = w + max_expansion_left
                    self._update_room_position(room_id, new_x, y, new_width, h)
                    print(f"Expanded '{room_id}' leftward from {w} to {new_width}")
                    improvements_made = True
                
                final_area = self.room_positions[room_id][2] * self.room_positions[room_id][3]
                if final_area > original_area:
                    print(f"Room '{room_id}' area increased from {original_area} to {final_area}")
            
            if not improvements_made:
                print(f"No improvements made in iteration {iteration + 1}, stopping optimization")
                break
        
        # Calculate final space utilization
        total_room_area = sum(w * h for _, _, w, h in self.room_positions.values())
        total_canvas_area = self.canvas_size * self.canvas_size
        utilization = (total_room_area / total_canvas_area) * 100
        print(f"Final space utilization: {utilization:.1f}% ({total_room_area}/{total_canvas_area})")
        
        # Validate no overlaps
        self._validate_no_overlaps()
    
    def _find_max_expansion_right(self, room_id: str, x: int, y: int, w: int, h: int) -> int:
        """Find maximum safe expansion rightward without overlaps"""
        max_expansion = self.canvas_size - (x + w)  # Canvas boundary limit
        
        # Check against all other rooms to avoid overlaps
        for other_room_id, (other_x, other_y, other_w, other_h) in self.room_positions.items():
            if other_room_id == room_id:
                continue
            
            # If other room overlaps vertically with current room
            if other_y < y + h and other_y + other_h > y:
                # If other room is to the right, limit expansion to not overlap
                if other_x >= x + w:
                    max_expansion = min(max_expansion, other_x - (x + w))
        
        return max(0, max_expansion)
    
    def _find_max_expansion_up(self, room_id: str, x: int, y: int, w: int, h: int) -> int:
        """Find maximum safe expansion upward without overlaps"""
        max_expansion = self.canvas_size - (y + h)  # Canvas boundary limit
        
        # Check against all other rooms to avoid overlaps
        for other_room_id, (other_x, other_y, other_w, other_h) in self.room_positions.items():
            if other_room_id == room_id:
                continue
            
            # If other room overlaps horizontally with current room
            if other_x < x + w and other_x + other_w > x:
                # If other room is above, limit expansion to not overlap
                if other_y >= y + h:
                    max_expansion = min(max_expansion, other_y - (y + h))
        
        return max(0, max_expansion)
    
    def _find_max_expansion_down(self, room_id: str, x: int, y: int, w: int, h: int) -> int:
        """Find maximum safe expansion downward without overlaps"""
        max_expansion = y  # Can expand down to y=0
        
        # Check against all other rooms to avoid overlaps
        for other_room_id, (other_x, other_y, other_w, other_h) in self.room_positions.items():
            if other_room_id == room_id:
                continue
            
            # If other room overlaps horizontally with current room
            if other_x < x + w and other_x + other_w > x:
                # If other room is below, limit expansion to not overlap
                if other_y + other_h <= y:
                    max_expansion = min(max_expansion, y - (other_y + other_h))
        
        return max(0, max_expansion)
    
    def _find_max_expansion_left(self, room_id: str, x: int, y: int, w: int, h: int) -> int:
        """Find maximum safe expansion leftward without overlaps"""
        max_expansion = x  # Can expand left to x=0
        
        # Check against all other rooms to avoid overlaps
        for other_room_id, (other_x, other_y, other_w, other_h) in self.room_positions.items():
            if other_room_id == room_id:
                continue
            
            # If other room overlaps vertically with current room
            if other_y < y + h and other_y + other_h > y:
                # If other room is to the left, limit expansion to not overlap
                if other_x + other_w <= x:
                    max_expansion = min(max_expansion, x - (other_x + other_w))
        
        return max(0, max_expansion)
    
    def _update_room_position(self, room_id: str, x: int, y: int, w: int, h: int):
        """Update room position and occupied areas"""
        # Remove old occupied area
        old_x, old_y, old_w, old_h = self.room_positions[room_id]
        self.occupied_areas = [area for area in self.occupied_areas if area != (old_x, old_y, old_w, old_h)]
        
        # Update room position
        self.room_positions[room_id] = (x, y, w, h)
        
        # Add new occupied area
        self.occupied_areas.append((x, y, w, h))
    
    def _validate_no_overlaps(self):
        """Validate that no rooms overlap"""
        rooms = list(self.room_positions.items())
        overlaps_found = False
        
        for i, (room1_id, (x1, y1, w1, h1)) in enumerate(rooms):
            for j, (room2_id, (x2, y2, w2, h2)) in enumerate(rooms[i+1:], i+1):
                if self._rectangles_overlap((x1, y1, w1, h1), (x2, y2, w2, h2)):
                    print(f"WARNING: Overlap detected between '{room1_id}' and '{room2_id}'")
                    overlaps_found = True
        
        if not overlaps_found:
            print("✓ Validation passed: No overlaps detected")
        else:
            print("X Validation failed: Overlaps detected")
    
    def visualize_layout(self, title: str = "Canvas Room Layout", save_name: str = None):
        """Visualize the room layout on canvas"""
        fig, ax = plt.subplots(1, 1, figsize=(12, 12))
        
        # Draw canvas boundary
        canvas_rect = patches.Rectangle((0, 0), self.canvas_size, self.canvas_size, 
                                      linewidth=2, edgecolor='black', facecolor='white')
        ax.add_patch(canvas_rect)
        
        # Color palette for rooms
        colors = plt.cm.Set3(range(len(self.room_positions)))
        
        # Draw each room
        for i, (room_id, (x, y, width, height)) in enumerate(self.room_positions.items()):
            # Draw room rectangle
            room_rect = patches.Rectangle((x, y), width, height,
                                        linewidth=2, edgecolor='black', 
                                        facecolor=colors[i], alpha=0.7)
            ax.add_patch(room_rect)
            
            # Add room label
            label_x = x + width / 2
            label_y = y + height / 2
            ax.text(label_x, label_y, room_id, ha='center', va='center', 
                   fontsize=12, fontweight='bold')
        
        ax.set_xlim(-10, self.canvas_size + 10)
        ax.set_ylim(-10, self.canvas_size + 10)
        ax.set_aspect('equal')
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        if save_name:
            plt.savefig(f"visualizations/{save_name}.png", dpi=300, bbox_inches='tight')
            print(f"Saved layout visualization as {save_name}.png")
        
        plt.close()  # Close the plot instead of showing it
        return fig, ax
    
    def get_layout_stats(self) -> Dict:
        """Get statistics about the current layout"""
        total_room_area = sum(w * h for _, _, w, h in self.room_positions.values())
        canvas_area = self.canvas_size * self.canvas_size
        coverage = (total_room_area / canvas_area) * 100
        
        return {
            'total_rooms': len(self.room_positions),
            'canvas_size': self.canvas_size,
            'total_room_area': total_room_area,
            'canvas_area': canvas_area,
            'coverage_percentage': coverage,
            'room_positions': self.room_positions.copy()
        }
