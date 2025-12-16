# Physics Simulation Tool - Architecture Documentation

## Project Overview

A natural language-driven physics simulation tool that allows users to describe mechanics scenarios in plain English and visualize them in real-time using a professional physics engine.

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     PyQt5 GUI (gui.py)                      │
│  - User Input Interface                                      │
│  - Control Buttons (Pause, Reset, Cancel)                   │
│  - Information Display                                       │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ├──► NLP Parser (nlp_parser.py)
                 │    - Natural Language Processing
                 │    - Extract: objects, materials, shapes, 
                 │      positions, velocities, gravity
                 │
                 ├──► Physics Simulation (simulation.py)
                 │    - Box2D World Management
                 │    - Object Creation & Physics
                 │    - Energy Calculations
                 │
                 └──► Renderer (renderer.py)
                      - PyQtGraph Visualization
                      - Real-time Updates
                      - Material-based Coloring
```

## Module Descriptions

### 1. nlp_parser.py - Natural Language Parser

**Purpose:** Convert natural language descriptions into structured simulation configurations.

**Key Features:**
- Parse object counts (numeric and word forms)
- Extract materials and their physical properties
- Identify shapes (circles, boxes)
- Determine sizes, positions, and velocities
- Support gravity variations

**Data Structures:**
```python
MATERIALS = {
    'material_name': {
        'restitution': float,  # Bounciness (0-1)
        'friction': float,     # Surface friction
        'density': float       # Mass per unit area
    }
}
```

**Example Usage:**
```python
from src.nlp_parser import parse_prompt

config = parse_prompt("three bouncy balls falling")
# Returns:
# {
#     'objects': [
#         {'shape': 'circle', 'material': 'bouncy', 'size': 1.0, ...},
#         {'shape': 'circle', 'material': 'bouncy', 'size': 1.0, ...},
#         {'shape': 'circle', 'material': 'bouncy', 'size': 1.0, ...}
#     ],
#     'gravity': (0, -9.81),
#     'world_bounds': {'width': 20, 'height': 15}
# }
```

### 2. simulation.py - Physics Engine

**Purpose:** Manage Box2D physics world and simulate object interactions.

**Key Components:**

- **PhysicsSimulation Class:**
  - World management (gravity, time step)
  - Boundary creation (ground, walls, ceiling)
  - Dynamic object creation
  - Energy calculations
  - Pause/resume functionality

**Physical Properties:**
- Restitution (bounciness): 0.0 (no bounce) to 1.0 (perfect bounce)
- Friction: Surface interaction coefficient
- Density: Mass distribution
- Damping: Energy loss over time

**Example Usage:**
```python
from src.simulation import create_simulation

config = parse_prompt("five rubber balls")
sim = create_simulation(config)

# Simulation loop
for _ in range(100):
    sim.step()
    bodies = sim.get_bodies()
    # Process bodies...
```

### 3. renderer.py - Visualization

**Purpose:** Render physics simulation using PyQtGraph for real-time visualization.

**Key Features:**
- Material-based color coding
- Real-time position and rotation updates
- Boundary visualization
- Support for circles and boxes

**Rendering Pipeline:**
1. Create plot items for new bodies
2. Update positions/rotations each frame
3. Remove items for destroyed bodies
4. Apply transformations for rotated objects

### 4. gui.py - User Interface

**Purpose:** Provide interactive GUI for simulation control.

**Main Components:**

1. **Prompt Input Section:**
   - Text input for natural language
   - Simulate button
   - Example prompts

2. **Visualization Section:**
   - PyQtGraph plot widget
   - Real-time physics rendering

3. **Information Panel:**
   - Object count
   - Total energy
   - Individual object details

4. **Control Buttons:**
   - Pause/Resume
   - Reset
   - Cancel

**Event Flow:**
```
User Input → Parse Prompt → Create Simulation → Start Timer
                                    ↓
Timer Tick → Step Physics → Update Rendering → Update Info
                                    ↓
                            (Repeat 60 FPS)
```

## Data Flow

### Simulation Creation Flow

```
1. User enters prompt: "three bouncy balls"
2. GUI captures input
3. NLP Parser processes text:
   - Count: 3
   - Material: bouncy (restitution=0.95, friction=0.3, density=1.0)
   - Shape: circle
   - Position: top (0, 8)
   - Velocity: (0, 0)
4. Configuration created:
   {
     'objects': [obj1, obj2, obj3],
     'gravity': (0, -9.81)
   }
5. Simulation engine creates Box2D world
6. Objects added to world with physics properties
7. Renderer initializes visualization
8. Timer starts (60 FPS)
9. Each frame:
   - Physics step
   - Render update
   - Info display update
```

## Key Design Decisions

### 1. Modular Architecture
- Separation of concerns: parsing, physics, rendering, GUI
- Easy to extend or replace components

### 2. Natural Language Processing
- Flexible keyword matching (no strict syntax)
- Fallback to defaults when unclear
- Support for common physics terms

### 3. Physics Accuracy
- Box2D provides realistic collision and dynamics
- Material properties based on real-world values
- Energy calculations for validation

### 4. User Experience
- Real-time feedback
- Intuitive controls
- Visual energy/state information

## Extensibility

### Adding New Materials

```python
# In nlp_parser.py
MATERIALS['neodymium'] = {
    'restitution': 0.3,
    'friction': 0.5,
    'density': 7.3
}
```

### Adding New Shapes

```python
# In nlp_parser.py
SHAPE_KEYWORDS['triangle'] = 'polygon'

# In simulation.py (create_object method)
elif shape_type == 'polygon':
    vertices = [(-0.5, -0.5), (0.5, -0.5), (0, 0.5)]
    shape = b2PolygonShape(vertices=vertices)
```

### Adding Forces

```python
# In simulation.py
def apply_wind(self, direction: tuple):
    for body in self.get_bodies():
        body.ApplyForce(b2Vec2(direction[0], direction[1]), 
                        body.worldCenter, True)
```

## Performance Considerations

- **Frame Rate:** Target 60 FPS
- **Time Step:** 1/60 second per physics step
- **Iterations:** 8 velocity, 3 position (adjustable for accuracy)
- **Object Limit:** ~100 objects for smooth performance
- **Info Update:** Every 10 frames to reduce overhead

## Future Enhancements

1. **3D Support:**
   - Switch to PyBullet or Panda3D
   - Extend parser for 3D descriptions

2. **Advanced NLP:**
   - Use spaCy's full capabilities
   - Support complex multi-sentence scenarios
   - Named entity recognition for specific objects

3. **Additional Physics:**
   - Fluids (SPH simulation)
   - Soft bodies
   - Constraints (springs, joints)
   - Thermodynamics

4. **Save/Load:**
   - Export configurations
   - Save animations
   - Import predefined scenarios

5. **Analysis Tools:**
   - Trajectory plotting
   - Energy graphs over time
   - Collision detection visualization

## Testing Strategy

### Unit Tests
- Parser: Test prompt parsing with various inputs
- Simulation: Test object creation and physics
- Renderer: Test visualization updates

### Integration Tests
- Full workflow: prompt → simulation → rendering
- Edge cases: empty prompts, invalid materials

### Performance Tests
- Frame rate with varying object counts
- Memory usage over time

## Dependencies

```
Box2D==2.3.10           # Physics engine
PyQt5==5.15.10          # GUI framework
pyqtgraph==0.13.3       # Visualization
spacy==3.7.2            # NLP (future use)
numpy==1.24.3           # Numerical operations
```

## Conclusion

This architecture provides a solid foundation for a natural language-driven physics simulation tool. The modular design allows for easy extension while maintaining clean separation between parsing, physics, rendering, and user interface concerns.
