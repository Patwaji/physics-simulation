"""
Natural Language Parser for Physics Scenarios
Uses spaCy to parse natural language descriptions into simulation configurations.
"""

import re
from typing import Dict, List, Any, Optional

# Try to import spaCy, fall back to basic parsing if not available
try:
    import spacy
    NLP = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except (ImportError, OSError):
    SPACY_AVAILABLE = False
    NLP = None


# Material properties: restitution (bounciness), friction, density
MATERIALS = {
    'rubber': {'restitution': 0.85, 'friction': 0.8, 'density': 1.2},
    'bouncy': {'restitution': 0.95, 'friction': 0.3, 'density': 1.0},
    'glass': {'restitution': 0.3, 'friction': 0.2, 'density': 2.5},
    'steel': {'restitution': 0.5, 'friction': 0.15, 'density': 7.8},
    'metal': {'restitution': 0.5, 'friction': 0.15, 'density': 7.8},
    'wood': {'restitution': 0.4, 'friction': 0.5, 'density': 0.7},
    'plastic': {'restitution': 0.6, 'friction': 0.35, 'density': 1.1},
    'foam': {'restitution': 0.8, 'friction': 0.4, 'density': 0.2},
    'ice': {'restitution': 0.2, 'friction': 0.02, 'density': 0.92},
    'stone': {'restitution': 0.3, 'friction': 0.6, 'density': 2.5},
    'concrete': {'restitution': 0.2, 'friction': 0.7, 'density': 2.3},
}

# Number words mapping
NUMBER_WORDS = {
    'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
    'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
    'eleven': 11, 'twelve': 12, 'dozen': 12, 'twenty': 20,
    'hundred': 100, 'a': 1, 'an': 1,
}

# Shape keywords and their Box2D types
SHAPE_KEYWORDS = {
    'ball': 'circle',
    'sphere': 'circle',
    'circle': 'circle',
    'marble': 'circle',
    'disc': 'circle',
    'box': 'box',
    'block': 'box',
    'cube': 'box',
    'rectangle': 'box',
    'square': 'box',
    'crate': 'box',
}

# Size modifiers (relative scale)
SIZE_MODIFIERS = {
    'tiny': 0.3,
    'small': 0.6,
    'medium': 1.0,
    'large': 1.5,
    'big': 1.5,
    'huge': 2.5,
    'giant': 3.0,
    'massive': 4.0,
}

# Position keywords
POSITION_KEYWORDS = {
    'top': (0, 8),
    'bottom': (0, -8),
    'left': (-8, 0),
    'right': (8, 0),
    'center': (0, 0),
    'middle': (0, 0),
}

# Velocity/motion keywords
MOTION_KEYWORDS = {
    'stationary': (0, 0),
    'still': (0, 0),
    'falling': (0, -5),
    'dropping': (0, -5),
    'rising': (0, 5),
    'moving left': (-5, 0),
    'moving right': (5, 0),
    'fast': 2.0,  # multiplier
    'slow': 0.5,  # multiplier
    'quickly': 2.0,
    'slowly': 0.5,
}


class PhysicsParser:
    """Parser for natural language physics descriptions."""
    
    def __init__(self):
        self.nlp = NLP if SPACY_AVAILABLE else None
    
    def parse(self, text: str) -> Dict[str, Any]:
        """
        Parse natural language text into simulation configuration.
        
        Args:
            text: Natural language description of physics scenario
            
        Returns:
            Dictionary with simulation configuration
        """
        text = text.lower().strip()
        
        config = {
            'objects': [],
            'gravity': self._extract_gravity(text),
            'world_bounds': {'width': 20, 'height': 15},
            'slopes': [],
            'pendulums': [],
            'chains': [],
            'catapults': [],
            'friction_enabled': self._extract_friction(text),
        }
        
        # Check for pendulum scenario
        if any(word in text for word in ['pendulum', 'swinging', 'swing']):
            pendulum_config = self._extract_pendulum(text)
            if pendulum_config:
                config['pendulums'].append(pendulum_config)
        
        # Check for chain/rope scenario
        if any(word in text for word in ['chain', 'rope', 'hanging', 'bridge', 'cable']):
            chain_config = self._extract_chain(text)
            if chain_config:
                config['chains'].append(chain_config)
        
        # Check for catapult scenario
        if any(word in text for word in ['catapult', 'trebuchet', 'launcher', 'sling']):
            catapult_config = self._extract_catapult(text)
            if catapult_config:
                config['catapults'].append(catapult_config)
        
        # Check if this is a slope scenario
        if any(word in text for word in ['slope', 'incline', 'ramp', 'down']):
            slope_config = self._extract_slope(text)
            if slope_config:
                config['slopes'].append(slope_config)
        
        # Extract objects from the description
        objects = self._extract_objects(text)
        config['objects'] = objects
        
        # If no objects found and no special structures, create a default one
        if not objects and not config['pendulums'] and not config['chains'] and not config['catapults']:
            config['objects'].append(self._create_default_object())
        
        return config
    
    def _extract_objects(self, text: str) -> List[Dict[str, Any]]:
        """Extract object descriptions from text."""
        import re
        objects = []
        
        # Skip object extraction if this is a special structure scenario
        if any(word in text for word in ['catapult', 'trebuchet', 'launcher', 'sling', 
                                          'pendulum', 'swinging', 'swing',
                                          'chain', 'rope', 'hanging', 'bridge', 'cable']):
            # Only extract objects if explicitly mentioned (e.g., "a ball on a catapult")
            if not any(word in text for word in ['ball', 'block', 'cube', 'sphere', 'box']):
                return objects
        
        # Extract count
        count = self._extract_count(text)
        
        # Extract material
        material = self._extract_material(text)
        
        # Extract shape
        shape = self._extract_shape(text)
        
        # Extract size
        size = self._extract_size(text)
        
        # Extract position
        position = self._extract_position(text)
        
        # Extract velocity
        velocity = self._extract_velocity(text)
        
        # Special handling for collision scenarios
        is_collision = any(word in text for word in ['collid', 'crash', 'impact', 'hit each other'])
        
        if is_collision and count >= 2:
            # Extract speed for collision
            speed = 5.0  # default collision speed
            speed_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:m/s|mps)', text, re.IGNORECASE)
            if speed_match:
                speed = float(speed_match.group(1))
            
            # Create objects moving toward each other
            for i in range(count):
                if i < count / 2:
                    # Left half: moving right, ON the ground
                    # Ground surface at -19.5, ball center at -19.0
                    obj_velocity = (speed, 0)
                    obj_position = (-5 - i * 2, -19.0)
                else:
                    # Right half: moving left, ON the ground
                    obj_velocity = (-speed, 0)
                    obj_position = (5 + (i - count/2) * 2, -19.0)
                
                obj = {
                    'shape': shape,
                    'size': size,
                    'material': material,
                    'position': obj_position,
                    'velocity': obj_velocity,
                }
                objects.append(obj)
        else:
            # Normal behavior: create objects with same velocity
            for i in range(count):
                obj = {
                    'shape': shape,
                    'size': size,
                    'material': material,
                    'position': self._offset_position(position, i, count),
                    'velocity': velocity,
                }
                objects.append(obj)
        
        return objects
    
    def _extract_count(self, text: str) -> int:
        """Extract object count from text."""
        # Check if this is about a slope/incline (avoid treating angles as counts)
        if any(word in text for word in ['slope', 'incline', 'ramp', 'angle', 'degrees', 'down']):
            # Look for explicit count words before treating numbers as counts
            for word, num in NUMBER_WORDS.items():
                if word in text.split() and word in ['one', 'two', 'three', 'four', 'five', 
                                                       'six', 'seven', 'eight', 'nine', 'ten', 'a']:
                    return num
            # If no explicit count word, default to 1 for slope scenarios
            return 1
        
        # Try to find numeric digits
        match = re.search(r'\b(\d+)\b', text)
        if match:
            return int(match.group(1))
        
        # Try to find number words
        for word, num in NUMBER_WORDS.items():
            if word in text.split():
                return num
        
        return 1
    
    def _extract_material(self, text: str) -> str:
        """Extract material from text."""
        for material in MATERIALS.keys():
            if material in text:
                return material
        return 'wood'  # default material
    
    def _extract_shape(self, text: str) -> str:
        """Extract shape from text."""
        for keyword, shape in SHAPE_KEYWORDS.items():
            if keyword in text:
                return shape
        return 'circle'  # default shape
    
    def _extract_size(self, text: str) -> float:
        """Extract size modifier from text."""
        for modifier, scale in SIZE_MODIFIERS.items():
            if modifier in text:
                return scale
        return 1.0  # default size
    
    def _extract_position(self, text: str) -> tuple:
        """Extract initial position from text."""
        import re
        
        # Check for running/rolling on ground - should be ON ground regardless of left/right direction
        if any(word in text for word in ['running', 'rolling', 'rolling on', 'moving on', 'sliding']):
            # For running/rolling, position on ground but vary x based on direction
            x_position = 0
            if 'left' in text:
                x_position = -8  # Start from right side if rolling left
            elif 'right' in text:
                x_position = 8  # Start from left side if rolling right
            # Ground surface at -19.5, ball center at -19.0
            return (x_position, -19.0)
        
        # Check for height specification like "10m above the ground" or "5 meters above ground"
        height_match = re.search(r'(\d+(?:\.\d+)?)\s*m(?:eters?)?\s+above\s+(?:the\s+)?ground', text, re.IGNORECASE)
        if height_match:
            height = float(height_match.group(1))
            ground_surface_y = -19.5  # Ground surface in physics world (box at -20 with half-height 0.5)
            y_position = ground_surface_y + height + 0.5  # Add height and ball radius (0.5)
            
            # Check for horizontal position
            x_position = 0
            if 'left' in text:
                x_position = -8
            elif 'right' in text:
                x_position = 8
            
            return (x_position, y_position)
        
        # Special handling for projectile motion - start from ground level
        if any(word in text for word in ['thrown', 'throw', 'shot', 'launched', 'fired', 'projected']):
            # Check if there's a height specification
            height = -19.0  # Default ON ground (ground surface at -19.5 + ball radius 0.5)
            height_num_match = re.search(r'(\d+(?:\.\d+)?)\s*m(?:eters?)?\s+(?:high|up|above)', text, re.IGNORECASE)
            if height_num_match:
                height_val = float(height_num_match.group(1))
                height = -19.5 + height_val + 0.5  # Ground surface is at -19.5, add height and ball radius
            
            return (-8, height)  # Left side
        
        # Special handling for slope scenarios - position at top of slope
        if any(word in text for word in ['slope', 'incline', 'ramp', 'down']):
            # Extract angle to calculate proper starting position
            angle = 30.0
            angle_match = re.search(r'(\d+)\s*degrees?', text)
            if angle_match:
                angle = float(angle_match.group(1))
            
            # Calculate position at the top of the slope
            # Slope is centered at (0,0) with length 14.0, rotated by angle
            # For a positive angle, the RIGHT end is higher (positive x direction)
            # We want to place the ball ON TOP of the slope surface at the higher end
            import math
            angle_rad = math.radians(angle)
            half_length = 7.0  # Half of slope length (14.0 / 2)
            thickness = 0.5  # Slope thickness
            ball_radius = 0.5  # Approximate ball radius
            
            # Right end of slope centerline (this is the higher end)
            end_x = half_length * math.cos(angle_rad)
            end_y = half_length * math.sin(angle_rad)
            
            # Move perpendicular to the slope surface (upward from the surface)
            # Perpendicular direction is 90 degrees from the slope angle
            perp_angle = angle_rad + math.pi / 2
            offset_distance = thickness + ball_radius
            
            start_x = end_x + offset_distance * math.cos(perp_angle)
            start_y = end_y + offset_distance * math.sin(perp_angle)
            
            return (start_x, start_y)
        
        for keyword, pos in POSITION_KEYWORDS.items():
            if keyword in text:
                return pos
        
        # Default: objects should start ON the ground
        # Ground box is at -20 with half-height 0.5, so top surface is at -19.5
        # Ball center should be at -19.5 + ball_radius (0.5) = -19.0
        if any(word in text for word in ['fall', 'drop', 'descend']):
            return (0, 8)  # High up for falling
        return (0, -19.0)  # ON the ground (ground surface at -19.5 + ball radius 0.5)
    
    def _extract_velocity(self, text: str) -> tuple:
        """Extract initial velocity from text."""
        import math
        import re
        
        # Check for running/rolling on ground (horizontal motion)
        if any(word in text for word in ['running', 'rolling', 'rolling on', 'moving on', 'sliding']):
            # Extract speed if specified
            speed = 5.0  # default running speed in m/s
            speed_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:km/h|kmph|kph|m/s|mps)', text, re.IGNORECASE)
            if speed_match:
                speed_value = float(speed_match.group(1))
                speed_unit = speed_match.group(0).split()[-1].lower()
                
                # Convert to m/s if needed
                if 'km' in speed_unit:
                    speed = speed_value / 3.6  # km/h to m/s
                else:
                    speed = speed_value
            
            # Determine direction
            direction = 1.0  # default right
            if 'left' in text:
                direction = -1.0
            elif 'right' in text:
                direction = 1.0
            
            return (speed * direction, 0)  # Horizontal motion only
        
        # Check for projectile motion (thrown/shot with speed and angle)
        if any(word in text for word in ['thrown', 'throw', 'shot', 'launched', 'fired', 'projected']):
            # Extract speed (could be in km/h, m/s, etc.)
            speed = 10.0  # default speed in m/s
            speed_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:km/h|kmph|kph|m/s|mps)', text, re.IGNORECASE)
            if speed_match:
                speed_value = float(speed_match.group(1))
                speed_unit = speed_match.group(0).split()[-1].lower()
                
                # Convert to m/s if needed
                if 'km' in speed_unit:
                    speed = speed_value / 3.6  # km/h to m/s
                else:
                    speed = speed_value
            
            # Extract angle
            angle = 45.0  # default angle
            angle_match = re.search(r'(\d+(?:\.\d+)?)\s*degree', text)
            if angle_match:
                angle = float(angle_match.group(1))
            
            # Calculate velocity components
            angle_rad = math.radians(angle)
            vx = speed * math.cos(angle_rad)
            vy = speed * math.sin(angle_rad)
            
            return (vx, vy)
        
        # Check for motion keywords (existing behavior)
        base_velocity = (0, 0)
        multiplier = 1.0
        
        for keyword, value in MOTION_KEYWORDS.items():
            if keyword in text:
                if isinstance(value, tuple):
                    base_velocity = value
                else:
                    multiplier = value
        
        return (base_velocity[0] * multiplier, base_velocity[1] * multiplier)
    
    def _extract_gravity(self, text: str) -> tuple:
        """Extract gravity settings from text."""
        # Check for zero/no gravity
        if any(word in text for word in ['zero gravity', 'no gravity', 'space', 'weightless']):
            return (0, 0)
        
        # Check for low gravity
        if any(word in text for word in ['low gravity', 'moon', 'lunar']):
            return (0, -1.62)
        
        # Check for high gravity
        if any(word in text for word in ['high gravity', 'jupiter']):
            return (0, -24.79)
        
        # Default Earth gravity
        return (0, -9.81)
    
    def _offset_position(self, base_position: tuple, index: int, total: int) -> tuple:
        """Offset position for multiple objects to avoid overlap."""
        if total == 1:
            return base_position
        
        # Spread objects horizontally
        spacing = 2.0
        offset = (index - (total - 1) / 2) * spacing
        return (base_position[0] + offset, base_position[1])
    
    def _create_default_object(self) -> Dict[str, Any]:
        """Create a default object when parsing fails."""
        return {
            'shape': 'circle',
            'size': 1.0,
            'material': 'wood',
            'position': (0, 5),
            'velocity': (0, 0),
        }
    
    def _extract_friction(self, text: str) -> bool:
        """Check if friction is mentioned in the text."""
        # Check for negation first - if "no friction" or "without friction", return False
        negation_patterns = [
            'no friction', 'without friction', 'frictionless',
            'no resistance', 'without resistance', 'no drag', 'without drag'
        ]
        if any(pattern in text for pattern in negation_patterns):
            return False
        
        # Check for friction keywords
        friction_keywords = [
            'friction', 'frictional', 'with friction', 
            'rough', 'resistance', 'drag'
        ]
        return any(keyword in text for keyword in friction_keywords)
    
    def _extract_slope(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract slope/incline information from text."""
        # Extract angle
        angle = 30.0  # default angle
        
        # Look for degree measurements
        angle_match = re.search(r'(\d+)\s*degrees?', text)
        if angle_match:
            angle = float(angle_match.group(1))
        
        # Look for slope material
        material = 'wood'  # default slope material
        for mat in MATERIALS.keys():
            if mat in text and mat != self._extract_material(text):
                material = mat
                break
        
        return {
            'angle': angle,
            'material': material,
            'position': (0, 0),  # Center position at origin
            'length': 14.0,  # Length of the slope
        }
    
    def _extract_pendulum(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract pendulum information from text."""
        # Check if double pendulum
        double = 'double' in text or 'two' in text
        
        # Extract length
        length = 5.0  # default
        length_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:m|meter|metre)', text)
        if length_match:
            length = float(length_match.group(1))
        
        # Extract material
        material = self._extract_material(text)
        
        # Extract initial angle
        angle = 45.0  # default
        angle_match = re.search(r'(\d+)\s*degrees?', text)
        if angle_match:
            angle = float(angle_match.group(1))
        
        return {
            'position': (0, 5),
            'length': length,
            'bob_size': 0.5,
            'material': material,
            'double': double,
            'initial_angle': angle
        }
    
    def _extract_chain(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract chain/rope information from text."""
        # Extract material
        material = self._extract_material(text)
        if material == 'wood':  # Default to steel for chains
            material = 'steel'
        
        # Extract number of segments
        segments = 10  # default
        segment_match = re.search(r'(\d+)\s*(?:segment|link|piece)', text)
        if segment_match:
            segments = int(segment_match.group(1))
        
        # Check if it's a bridge (horizontal)
        is_bridge = 'bridge' in text
        
        if is_bridge:
            return {
                'start_position': (-8, 3),
                'end_position': (8, 3),
                'segments': segments,
                'material': material
            }
        else:
            # Hanging chain/rope
            return {
                'start_position': (-5, 5),
                'end_position': (5, 5),
                'segments': segments,
                'material': material
            }
    
    def _extract_catapult(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract catapult information from text."""
        # Extract material
        material = self._extract_material(text)
        
        # Extract projectile material
        projectile_material = 'stone'  # default
        if 'steel' in text or 'metal' in text:
            projectile_material = 'steel'
        elif 'rubber' in text:
            projectile_material = 'rubber'
        
        # Extract arm length
        arm_length = 4.0  # default (shorter for better visibility)
        length_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:m|meter|metre)', text)
        if length_match:
            arm_length = float(length_match.group(1))
        
        return {
            'position': (0, -19.0),  # On the ground (ground surface at -19.5, base height 0.5)
            'arm_length': arm_length,
            'material': material,
            'projectile_material': projectile_material,
            'initial_angle': -60.0  # More pulled back for better launch
        }


def parse_prompt(text: str) -> Dict[str, Any]:
    """
    Convenience function to parse a prompt.
    
    Args:
        text: Natural language description
        
    Returns:
        Simulation configuration dictionary
    """
    parser = PhysicsParser()
    return parser.parse(text)
