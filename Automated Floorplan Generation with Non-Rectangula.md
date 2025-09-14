<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Automated Floorplan Generation with Non-Rectangular Rooms

## Project Overview

This project implements a complete **graph-theoretic approach for automatically generating architectural floorplans with non-rectangular room shapes** based on the research paper by Shekhawat et al., 2023. Unlike existing approaches that only generate rectangular rooms, this system can create floorplans containing **L-shaped, T-shaped, F-shaped, C-shaped, stair-shaped, and plus-shaped rooms** while maintaining specified adjacency relationships between rooms.

## What We're Trying to Achieve

**Primary Goals:**

- **Input**: An adjacency graph specifying which rooms should be adjacent to each other
- **Output**: A complete floorplan layout with rooms of desired non-rectangular shapes
- **Constraint Satisfaction**: Preserve all specified room adjacencies while generating specified room shapes
- **Architectural Relevance**: Create realistic floorplans suitable for architectural design

**Key Innovation:**
The system manipulates **separating triangles** in planar graphs - geometric structures that prevent purely rectangular layouts. By strategically subdividing edges and merging rooms, it transforms these constraints into opportunities to create non-rectangular room shapes.

***

## File-by-File Breakdown

### 1. `__init__.py`

**Purpose**: Package initialization file
**Function**: Makes the directory a Python package, allows importing modules
**Output**: Enables `from floorplan_generator import module_name` syntax

### 2. `input_parser.py`

**Purpose**: Parse and validate user input data
**Function**:

- Reads JSON files containing adjacency graphs, shape constraints, and dimensional requirements
- Converts adjacency lists into NetworkX graph objects
- Validates input data integrity
- Handles different input formats (edge lists, adjacency matrices)

**Input**: JSON file with adjacency graph and constraints
**Output**: Structured data objects (NetworkX graph, constraint dictionaries)

### 3. `alt_graph.py` - Algorithm 1: ALTGRAPHGENERATION

**Purpose**: Transform the adjacency graph into a vertex cover problem
**Function**:

- Identifies separating triangles in the input graph
- Creates an alternative graph where original edges become vertices
- Separating triangles become edges in the new graph
- Transforms edge selection problem into vertex cover problem

**Input**: Original adjacency graph
**Output**: Alternative graph G_alt for vertex cover computation

### 4. `vertex_cover.py` - Algorithm 2: VERTEXCOVERALG

**Purpose**: Find approximate vertex cover solution
**Function**:

- Implements polynomial-time 2-approximation algorithm for vertex cover
- Selects edges to subdivide for separating triangle removal
- Uses greedy edge selection with incident edge removal
- Guarantees covering all separating triangles

**Input**: Alternative graph from Algorithm 1
**Output**: Set of edges to subdivide (vertex cover)

### 5. `triangle_removal.py` - Algorithm 3: SEPTRIREMOVAL

**Purpose**: Remove separating triangles by edge subdivision
**Function**:

- Subdivides selected edges by inserting new vertices
- Transforms 3-cycles (separating triangles) into 4-cycles
- Maintains graph planarity through proper triangulation
- Creates parent-child relationships for later room merging

**Input**: Original graph + edges to subdivide
**Output**: Modified graph without separating triangles + vertex mapping

### 6. `triangulation.py`

**Purpose**: Ensure graph remains properly triangulated
**Function**:

- Maintains planar triangulation after edge subdivisions
- Uses NetworkX algorithms for triangulation
- Handles edge cases in graph connectivity
- Prepares graph for rectangular dual generation

**Input**: Modified graph from triangle removal
**Output**: Properly triangulated planar graph

### 7. `rectangular_dual.py` - Kant-He Algorithm

**Purpose**: Generate rectangular dual representation
**Function**:

- Implements Kant-He linear-time algorithm
- Converts triangulated planar graph to rectangular layout
- Each vertex becomes a rectangle with proper adjacencies
- Computes coordinates, dimensions, and positioning

**Input**: Triangulated planar graph
**Output**: Dictionary of Rectangle objects with coordinates and dimensions

### 8. `merge_rooms.py`

**Purpose**: Merge subdivided rectangles into final non-rectangular rooms
**Function**:

- Uses parent-child relationships from triangle removal
- Merges child rectangles with parent rectangles
- Supports multiple merging strategies (UNION, SHAPED, COMPACT)
- Computes final room geometries and boundaries

**Input**: Rectangle objects + vertex mapping relationships
**Output**: Final merged room geometries with complex shapes

### 9. `shape_identifier.py` - Algorithm 4: ROOMSHAPE

**Purpose**: Identify and classify room shapes
**Function**:

- Analyzes wall coordinates and child room counts
- Uses pattern matching with transformation invariance
- Classifies rooms as L-shape, T-shape, F-shape, C-shape, etc.
- Filters floorplans based on required shapes

**Input**: Merged room geometries
**Output**: Shape classifications for each room

### 10. `main.py`

**Purpose**: End-to-end pipeline orchestration
**Function**:

- Coordinates execution of all algorithms in sequence
- Handles command-line arguments and configuration
- Manages error handling and logging
- Generates output files and visualizations
- Provides user interface for the complete system

**Input**: Command-line arguments + input JSON file
**Output**: Complete floorplan results + visualizations + statistics

***

## Complete Workflow

```
Input Graph → Alt Graph → Vertex Cover → Triangle Removal → 
Triangulation → Rectangular Dual → Room Merging → Shape ID → Final Floorplan
```


## Expected Outputs

### 1. **JSON Results File** (`floorplan_results.json`)

- Complete pipeline execution data
- Room coordinates and dimensions
- Shape classifications
- Adjacency preservation statistics


### 2. **Visual Outputs**

- **Merged Rooms Visualization**: PNG showing final floorplan with labeled room shapes
- **Rectangular Dual Visualization**: PNG showing intermediate rectangular layout
- **SVG Export**: Scalable vector graphics of the floorplan


### 3. **Room Shape Inventory**

- L-shaped rooms: Single child merged with parent
- T-shaped rooms: Perpendicular extensions
- F-shaped rooms: Two arms on same side
- C-shaped rooms: Two opposite arms
- Stair-shaped rooms: Step-like configurations
- Plus-shaped rooms: Four-way extensions


### 4. **Statistics and Metadata**

- Execution time and performance metrics
- Room count and total area calculations
- Shape distribution analysis
- Algorithm success rates


## Real-World Applications

- **Architectural Design**: Generate initial floorplan concepts with specific room shapes
- **Space Planning**: Create layouts satisfying both adjacency and shape requirements
- **Design Automation**: Rapidly explore multiple floorplan alternatives
- **Research Tool**: Study relationships between graph theory and architectural layouts

This complete system transforms abstract adjacency requirements into concrete, geometrically valid floorplans with architecturally meaningful room shapes, bridging the gap between graph theory and practical architectural design.
