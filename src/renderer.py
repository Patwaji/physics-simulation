"""
PyQtGraph-based renderer for physics simulation.
Visualizes Box2D bodies in real-time.
"""

from typing import List, Any, Dict
import math

try:
    import pyqtgraph as pg
    from PyQt5.QtCore import QTimer
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    pg = None


class SimulationRenderer:
    """Renders physics simulation using PyQtGraph."""
    
    def __init__(self, plot_widget):
        """
        Initialize renderer.
        
        Args:
            plot_widget: PyQtGraph PlotWidget instance
        """
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt5 or pyqtgraph not installed")
        
        self.plot_widget = plot_widget
        self.plot_item = plot_widget.plotItem
        
        # Configure plot
        self.plot_item.setAspectLocked(True)
        self.plot_item.setRange(xRange=[-12, 12], yRange=[-10, 10])
        self.plot_item.showGrid(x=True, y=True, alpha=0.3)
        self.plot_item.setLabel('left', 'Y Position (m)')
        self.plot_item.setLabel('bottom', 'X Position (m)')
        
        # Storage for plot items
        self.body_items = {}
        self.boundary_items = []
        
        # Colors for different materials
        self.material_colors = {
            'rubber': (255, 100, 100),
            'bouncy': (100, 255, 100),
            'glass': (150, 150, 255),
            'steel': (180, 180, 180),
            'metal': (180, 180, 180),
            'wood': (139, 90, 43),
            'plastic': (255, 200, 100),
            'foam': (255, 220, 220),
            'ice': (200, 230, 255),
            'stone': (120, 120, 120),
            'concrete': (160, 160, 160),
        }
    
    def render_boundaries(self, bodies: List[Any]):
        """Render static boundaries and slopes."""
        # Clear previous boundary items
        for item in self.boundary_items:
            self.plot_item.removeItem(item)
        self.boundary_items.clear()
        
        for body in bodies:
            if body.userData:
                body_type = body.userData.get('type')
                if body_type == 'boundary':
                    self._render_boundary(body)
                elif body_type == 'slope':
                    self._render_slope(body)
    
    def _render_boundary(self, body: Any):
        """Render a single boundary body."""
        # Only render the ground, skip walls and ceiling for better visualization
        if body.userData and body.userData.get('name') not in ['ground']:
            return  # Skip walls and ceiling
        
        pos = body.position
        
        # Get fixture shape
        fixture = body.fixtures[0]
        shape = fixture.shape
        
        if hasattr(shape, 'box'):
            # Rectangle boundary
            half_width = shape.box[0]
            half_height = shape.box[1]
            
            x = [pos.x - half_width, pos.x + half_width, pos.x + half_width, pos.x - half_width, pos.x - half_width]
            y = [pos.y - half_height, pos.y - half_height, pos.y + half_height, pos.y + half_height, pos.y - half_height]
            
            line = pg.PlotDataItem(x, y, pen=pg.mkPen(color=(100, 100, 100), width=2))
            self.plot_item.addItem(line)
            self.boundary_items.append(line)
    
    def _render_slope(self, body: Any):
        """Render a slope/incline."""
        import math
        
        pos = body.position
        angle = body.angle
        material = body.userData.get('material', 'wood')
        length = body.userData.get('length', 12.0)
        
        # Get fixture shape
        fixture = body.fixtures[0]
        shape = fixture.shape
        
        # Get vertices from the shape - handle both tuples and Box2D vectors
        local_vertices = []
        for v in shape.vertices:
            if hasattr(v, 'x'):
                # Box2D vector
                local_vertices.append((v.x, v.y))
            else:
                # Already a tuple
                local_vertices.append((v[0], v[1]))
        
        # Transform vertices to world coordinates with rotation
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)
        
        world_vertices = []
        for vx, vy in local_vertices:
            wx = pos.x + (vx * cos_angle - vy * sin_angle)
            wy = pos.y + (vx * sin_angle + vy * cos_angle)
            world_vertices.append((wx, wy))
        
        # Close the polygon
        x_coords = [v[0] for v in world_vertices] + [world_vertices[0][0]]
        y_coords = [v[1] for v in world_vertices] + [world_vertices[0][1]]
        
        # Get color based on material
        color = self.material_colors.get(material, (139, 90, 43))
        
        # Create filled polygon for slope
        slope_item = pg.PlotDataItem(
            x_coords, y_coords,
            pen=pg.mkPen(color=(0, 0, 0), width=3),
            fillLevel=0,
            brush=pg.mkBrush(*color, 150)
        )
        self.plot_item.addItem(slope_item)
        self.boundary_items.append(slope_item)
    
    def render_bodies(self, bodies: List[Any]):
        """
        Render dynamic bodies.
        
        Args:
            bodies: List of Box2D body objects
        """
        current_body_ids = set()
        
        for body in bodies:
            if body.userData and body.userData.get('type') == 'object':
                body_id = id(body)
                current_body_ids.add(body_id)
                
                if body_id not in self.body_items:
                    # Create new plot item for this body
                    self.body_items[body_id] = self._create_body_item(body)
                
                # Update position and rotation
                self._update_body_item(body, self.body_items[body_id])
        
        # Remove items for bodies that no longer exist
        removed_ids = set(self.body_items.keys()) - current_body_ids
        for body_id in removed_ids:
            item = self.body_items.pop(body_id)
            self.plot_item.removeItem(item)
    
    def _create_body_item(self, body: Any) -> Any:
        """Create a plot item for a body."""
        shape_type = body.userData.get('shape', 'circle')
        material = body.userData.get('material', 'wood')
        
        # Get color based on material
        color = self.material_colors.get(material, (200, 200, 200))
        
        if shape_type == 'circle':
            return self._create_circle_item(body, color)
        elif shape_type == 'box':
            return self._create_box_item(body, color)
        else:
            return self._create_circle_item(body, color)
    
    def _create_circle_item(self, body: Any, color: tuple) -> Any:
        """Create a circle plot item."""
        fixture = body.fixtures[0]
        radius = fixture.shape.radius
        pos = body.position
        
        # Create circle using scatter plot
        scatter = pg.ScatterPlotItem(
            pos=[(pos.x, pos.y)],
            size=radius * 40,  # Scale for visibility
            brush=pg.mkBrush(*color, 180),
            pen=pg.mkPen(color=(0, 0, 0), width=1)
        )
        self.plot_item.addItem(scatter)
        return scatter
    
    def _create_box_item(self, body: Any, color: tuple) -> Any:
        """Create a box plot item."""
        pos = body.position
        
        # Create rectangle using plot data
        fixture = body.fixtures[0]
        shape = fixture.shape
        
        # Box2D box shape stores vertices - handle both tuples and Box2D vectors
        vertices = []
        for v in shape.vertices:
            if hasattr(v, 'x'):
                vertices.append((v.x, v.y))
            else:
                vertices.append((v[0], v[1]))
        
        # Close the polygon
        x_coords = [v[0] for v in vertices] + [vertices[0][0]]
        y_coords = [v[1] for v in vertices] + [vertices[0][1]]
        
        plot_data = pg.PlotDataItem(
            x_coords, y_coords,
            pen=pg.mkPen(color=(0, 0, 0), width=2),
            fillLevel=0,
            brush=pg.mkBrush(*color, 180)
        )
        self.plot_item.addItem(plot_data)
        return plot_data
    
    def _update_body_item(self, body: Any, item: Any):
        """Update a body's plot item with current position/rotation."""
        pos = body.position
        angle = body.angle
        shape_type = body.userData.get('shape', 'circle')
        
        if shape_type == 'circle':
            # Update scatter plot position
            if hasattr(item, 'setData'):
                item.setData(pos=[(pos.x, pos.y)])
        
        elif shape_type == 'box':
            # Update box vertices with rotation
            fixture = body.fixtures[0]
            shape = fixture.shape
            
            # Get local vertices - handle both tuples and Box2D vectors
            local_vertices = []
            for v in shape.vertices:
                if hasattr(v, 'x'):
                    local_vertices.append((v.x, v.y))
                else:
                    local_vertices.append((v[0], v[1]))
            
            # Transform vertices to world coordinates
            cos_angle = math.cos(angle)
            sin_angle = math.sin(angle)
            
            world_vertices = []
            for vx, vy in local_vertices:
                wx = pos.x + (vx * cos_angle - vy * sin_angle)
                wy = pos.y + (vx * sin_angle + vy * cos_angle)
                world_vertices.append((wx, wy))
            
            # Close the polygon
            x_coords = [v[0] for v in world_vertices] + [world_vertices[0][0]]
            y_coords = [v[1] for v in world_vertices] + [world_vertices[0][1]]
            
            if hasattr(item, 'setData'):
                item.setData(x_coords, y_coords)
    
    def clear(self):
        """Clear all rendered items."""
        # Remove body items
        for item in self.body_items.values():
            self.plot_item.removeItem(item)
        self.body_items.clear()
        
        # Remove boundary items
        for item in self.boundary_items:
            self.plot_item.removeItem(item)
        self.boundary_items.clear()
    
    def update_info_text(self, info_dict: Dict[str, Any]):
        """
        Update information text display.
        
        Args:
            info_dict: Dictionary with simulation information
        """
        # This could be extended to show text overlays
        pass
