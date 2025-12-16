"""
Pygame Renderer for Physics Simulation
Beautiful visualization with motion trails and smooth rendering.
"""

import pygame
import math
from typing import List, Tuple, Any
from collections import deque

# Material colors (RGB)
MATERIAL_COLORS = {
    'wood': (139, 90, 43),
    'rubber': (70, 70, 70),
    'metal': (192, 192, 192),
    'stone': (128, 128, 128),
    'ice': (173, 216, 230),
    'bouncy': (255, 100, 100),
    'glass': (200, 230, 255),
    'plastic': (255, 200, 100),
    'concrete': (150, 150, 150),
    'foam': (255, 192, 203),
    'steel': (160, 160, 180),
    'aluminum': (200, 200, 210),
}

# UI Colors
UI_BG_COLOR = (30, 30, 40)
UI_TEXT_COLOR = (220, 220, 220)
UI_BUTTON_COLOR = (60, 60, 80)
UI_BUTTON_HOVER_COLOR = (80, 80, 100)
UI_INPUT_BG_COLOR = (50, 50, 60)
GROUND_COLOR = (100, 80, 60)
GRID_COLOR = (50, 50, 60)

# Colors for special objects
PENDULUM_BOB_COLOR = (220, 180, 50)  # Gold
PENDULUM_ANCHOR_COLOR = (150, 150, 150)  # Gray
CHAIN_SEGMENT_COLOR = (180, 180, 180)  # Light gray
CHAIN_ANCHOR_COLOR = (100, 100, 100)  # Dark gray
CATAPULT_BASE_COLOR = (139, 90, 43)  # Brown
CATAPULT_ARM_COLOR = (160, 110, 60)  # Light brown
CATAPULT_PROJECTILE_COLOR = (128, 128, 128)  # Stone gray


class PygameRenderer:
    """Pygame-based renderer for physics simulation with trails and effects."""
    
    def __init__(self, width: int = 1400, height: int = 900, pixels_per_meter: float = 15):
        """
        Initialize the Pygame renderer.
        
        Args:
            width: Window width in pixels
            height: Window height in pixels
            pixels_per_meter: Scale factor (pixels per meter in physics world)
        """
        pygame.init()
        
        self.width = width
        self.height = height
        self.pixels_per_meter = pixels_per_meter
        
        # Create window
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Physics Simulation - Natural Language Interface")
        
        # Clock for frame rate
        self.clock = pygame.time.Clock()
        self.fps = 60
        
        # Fonts
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.title_font = pygame.font.Font(None, 36)
        
        # Simulation area (leave space for UI at bottom)
        self.sim_area_height = height - 150
        
        # Motion trails (store position history for each body)
        self.trails = {}  # body_id -> deque of positions
        self.max_trail_length = 50
        
        # Camera offset for centering (ground at center of view)
        self.camera_x = width // 2
        # Position camera so ground (-20m in physics) is at 70% down the screen
        self.ground_y = -20.0  # Physics world ground position
        self.camera_y = int(self.sim_area_height * 0.7 + self.ground_y * pixels_per_meter)
        
    def world_to_screen(self, x: float, y: float) -> Tuple[int, int]:
        """Convert physics world coordinates to screen coordinates."""
        screen_x = int(self.camera_x + x * self.pixels_per_meter)
        screen_y = int(self.camera_y - y * self.pixels_per_meter)  # Flip Y axis
        return (screen_x, screen_y)
    
    def draw_grid(self):
        """Draw background grid for reference."""
        grid_spacing = 1 * self.pixels_per_meter  # 1 meter grid
        
        # Vertical lines
        start_x = self.camera_x % grid_spacing
        for x in range(int(start_x), self.width, int(grid_spacing)):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, self.sim_area_height), 1)
        
        # Horizontal lines
        start_y = self.camera_y % grid_spacing
        for y in range(int(start_y), self.sim_area_height, int(grid_spacing)):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (self.width, y), 1)
    
    def draw_ground(self, ground_y: float = -20):
        """Draw the ground line."""
        screen_y = self.world_to_screen(0, ground_y)[1]
        pygame.draw.line(self.screen, GROUND_COLOR, (0, screen_y), (self.width, screen_y), 4)
    
    def draw_trail(self, body_id: int):
        """Draw motion trail for a body."""
        if body_id not in self.trails or len(self.trails[body_id]) < 2:
            return
        
        trail = list(self.trails[body_id])
        for i in range(len(trail) - 1):
            alpha = int(255 * (i / len(trail)))  # Fade out older positions
            color = (100, 100, 200, alpha)
            
            start_pos = self.world_to_screen(trail[i][0], trail[i][1])
            end_pos = self.world_to_screen(trail[i + 1][0], trail[i + 1][1])
            
            # Draw trail segment
            if alpha > 30:  # Skip very faint segments
                pygame.draw.line(self.screen, color[:3], start_pos, end_pos, 2)
    
    def draw_circle(self, x: float, y: float, radius: float, color: Tuple[int, int, int], 
                    velocity: Tuple[float, float] = (0, 0)):
        """Draw a circle with velocity indicator."""
        screen_pos = self.world_to_screen(x, y)
        screen_radius = int(radius * self.pixels_per_meter)
        
        # Draw main circle
        pygame.draw.circle(self.screen, color, screen_pos, screen_radius)
        pygame.draw.circle(self.screen, (255, 255, 255), screen_pos, screen_radius, 2)
        
        # Draw velocity vector
        if velocity[0] != 0 or velocity[1] != 0:
            vel_length = math.sqrt(velocity[0]**2 + velocity[1]**2)
            if vel_length > 0.1:
                arrow_length = min(vel_length * self.pixels_per_meter * 0.3, screen_radius * 3)
                end_x = screen_pos[0] + int(velocity[0] / vel_length * arrow_length)
                end_y = screen_pos[1] - int(velocity[1] / vel_length * arrow_length)
                pygame.draw.line(self.screen, (255, 255, 0), screen_pos, (end_x, end_y), 2)
                # Arrow head
                pygame.draw.circle(self.screen, (255, 255, 0), (end_x, end_y), 3)
    
    def draw_box(self, x: float, y: float, width: float, height: float, angle: float, 
                 color: Tuple[int, int, int]):
        """Draw a rotated rectangle."""
        # Calculate corner points
        w_half = width / 2
        h_half = height / 2
        corners = [
            (-w_half, -h_half),
            (w_half, -h_half),
            (w_half, h_half),
            (-w_half, h_half)
        ]
        
        # Rotate and translate corners
        rotated_corners = []
        for cx, cy in corners:
            rx = cx * math.cos(angle) - cy * math.sin(angle) + x
            ry = cx * math.sin(angle) + cy * math.cos(angle) + y
            rotated_corners.append(self.world_to_screen(rx, ry))
        
        # Draw polygon
        pygame.draw.polygon(self.screen, color, rotated_corners)
        pygame.draw.polygon(self.screen, (255, 255, 255), rotated_corners, 2)
    
    def draw_slope(self, x: float, y: float, length: float, thickness: float, 
                   angle: float, color: Tuple[int, int, int]):
        """Draw a slope/incline."""
        self.draw_box(x, y, length, thickness, angle, color)
    
    def render_bodies(self, bodies: List[Any], show_trails: bool = True):
        """Render all physics bodies."""
        for i, body in enumerate(bodies):
            if not hasattr(body, 'userData') or body.userData is None:
                continue
            
            body_type = body.userData.get('type', 'unknown')
            
            if body_type == 'boundary':
                name = body.userData.get('name', '')
                if name == 'ground':
                    # Ground is drawn separately
                    pass
            elif body_type == 'slope':
                # Draw slope
                angle = body.userData.get('angle', 0)
                material = body.userData.get('material', 'wood')
                length = body.userData.get('length', 14.0)
                color = MATERIAL_COLORS.get(material, (139, 90, 43))
                self.draw_slope(body.position.x, body.position.y, length, 0.5, body.angle, color)
            elif body_type == 'pendulum_anchor':
                # Draw small anchor point
                pos = (body.position.x, body.position.y)
                self.draw_circle(pos[0], pos[1], 0.3, PENDULUM_ANCHOR_COLOR, (0, 0))
            elif body_type == 'pendulum_bob':
                # Draw pendulum bob with trail
                pos = (body.position.x, body.position.y)
                vel = (body.linearVelocity.x, body.linearVelocity.y)
                
                # Update trail
                body_id = id(body)
                if body_id not in self.trails:
                    self.trails[body_id] = deque(maxlen=self.max_trail_length)
                self.trails[body_id].append(pos)
                
                if show_trails:
                    self.draw_trail(body_id)
                
                fixture = body.fixtures[0]
                radius = fixture.shape.radius
                self.draw_circle(pos[0], pos[1], radius, PENDULUM_BOB_COLOR, vel)
            elif body_type == 'chain_anchor':
                # Draw chain anchor
                pos = (body.position.x, body.position.y)
                self.draw_circle(pos[0], pos[1], 0.25, CHAIN_ANCHOR_COLOR, (0, 0))
            elif body_type == 'chain_segment':
                # Draw chain segment
                pos = (body.position.x, body.position.y)
                fixture = body.fixtures[0]
                radius = fixture.shape.radius
                self.draw_circle(pos[0], pos[1], radius, CHAIN_SEGMENT_COLOR, (0, 0))
            elif body_type == 'catapult_base':
                # Draw catapult base
                pos = (body.position.x, body.position.y)
                self.draw_box(pos[0], pos[1], 2.0, 1.0, body.angle, CATAPULT_BASE_COLOR)
            elif body_type == 'catapult_arm':
                # Draw catapult arm
                pos = (body.position.x, body.position.y)
                fixture = body.fixtures[0]
                if hasattr(fixture.shape, 'box'):
                    w = fixture.shape.box[0] * 2
                    h = fixture.shape.box[1] * 2
                    self.draw_box(pos[0], pos[1], w, h, body.angle, CATAPULT_ARM_COLOR)
            elif body_type == 'catapult_projectile':
                # Draw projectile
                pos = (body.position.x, body.position.y)
                vel = (body.linearVelocity.x, body.linearVelocity.y)
                
                # Update trail
                body_id = id(body)
                if body_id not in self.trails:
                    self.trails[body_id] = deque(maxlen=self.max_trail_length)
                self.trails[body_id].append(pos)
                
                if show_trails:
                    self.draw_trail(body_id)
                
                fixture = body.fixtures[0]
                radius = fixture.shape.radius
                self.draw_circle(pos[0], pos[1], radius, CATAPULT_PROJECTILE_COLOR, vel)
            else:
                # Regular physics object
                pos = (body.position.x, body.position.y)
                vel = (body.linearVelocity.x, body.linearVelocity.y)
                
                # Update trail
                body_id = id(body)
                if body_id not in self.trails:
                    self.trails[body_id] = deque(maxlen=self.max_trail_length)
                self.trails[body_id].append(pos)
                
                # Draw trail
                if show_trails:
                    self.draw_trail(body_id)
                
                # Get material and color
                material = body.userData.get('material', 'wood')
                color = MATERIAL_COLORS.get(material, (139, 90, 43))
                
                # Draw shape
                shape = body.userData.get('shape', 'circle')
                if shape == 'circle':
                    fixture = body.fixtures[0]
                    radius = fixture.shape.radius
                    self.draw_circle(pos[0], pos[1], radius, color, vel)
                else:
                    # Box shape
                    fixture = body.fixtures[0]
                    if hasattr(fixture.shape, 'box'):
                        w = fixture.shape.box[0] * 2
                        h = fixture.shape.box[1] * 2
                        self.draw_box(pos[0], pos[1], w, h, body.angle, color)
    
    def clear_trails(self):
        """Clear all motion trails."""
        self.trails.clear()
    
    def get_fps(self) -> int:
        """Get current FPS."""
        return int(self.clock.get_fps())
