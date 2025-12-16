"""
Box2D Physics Simulation Engine
Manages the physics world and object creation.
"""

from typing import Dict, List, Any, Optional, Tuple
import math

try:
    from Box2D import b2World, b2Vec2, b2PolygonShape, b2CircleShape, b2FixtureDef, b2BodyDef
    BOX2D_AVAILABLE = True
except ImportError:
    BOX2D_AVAILABLE = False
    b2World = None

from .nlp_parser import MATERIALS


class PhysicsSimulation:
    """Box2D-based physics simulation engine."""
    
    def __init__(self, gravity: Tuple[float, float] = (0, -9.81)):
        """
        Initialize physics simulation.
        
        Args:
            gravity: Gravity vector (x, y)
        """
        if not BOX2D_AVAILABLE:
            raise ImportError("Box2D is not installed. Install with: pip install Box2D")
        
        self.world = b2World(gravity=b2Vec2(gravity[0], gravity[1]), doSleep=True)
        self.bodies = []
        self.time_step = 1.0 / 60.0  # 60 Hz
        self.velocity_iterations = 10  # Increased for better accuracy (was 8)
        self.position_iterations = 8   # Increased for better accuracy (was 3)
        self.paused = False
        self.friction_enabled = False  # Default: no friction
        
        # Ground/boundaries
        self.create_boundaries(width=100, height=40)  # Much larger world for projectile motion
    
    def create_boundaries(self, width: float = 100, height: float = 40, friction: float = 0.0):
        """Create static boundaries for the simulation world."""
        # Ground with optional friction
        ground_body = self.world.CreateStaticBody(
            position=(0, -height/2)
        )
        ground_fixture = ground_body.CreateFixture(
            shape=b2PolygonShape(box=(width, 0.5)),
            friction=friction,  # Friction only when enabled
            restitution=0.3  # Some bounciness
        )
        ground_body.userData = {'type': 'boundary', 'name': 'ground'}
        self.bodies.append(ground_body)
        
        # Ceiling
        ceiling_body = self.world.CreateStaticBody(
            position=(0, height/2),
            shapes=b2PolygonShape(box=(width, 0.5))
        )
        ceiling_body.userData = {'type': 'boundary', 'name': 'ceiling'}
        self.bodies.append(ceiling_body)
        
        # Left wall
        left_wall = self.world.CreateStaticBody(
            position=(-width/2, 0),
            shapes=b2PolygonShape(box=(0.5, height))
        )
        left_wall.userData = {'type': 'boundary', 'name': 'left_wall'}
        self.bodies.append(left_wall)
        
        # Right wall
        right_wall = self.world.CreateStaticBody(
            position=(width/2, 0),
            shapes=b2PolygonShape(box=(0.5, height))
        )
        right_wall.userData = {'type': 'boundary', 'name': 'right_wall'}
        self.bodies.append(right_wall)
    
    def create_object(self, obj_config: Dict[str, Any]) -> Any:
        """
        Create a physics object based on configuration.
        
        Args:
            obj_config: Object configuration dictionary
            
        Returns:
            Box2D body object
        """
        shape_type = obj_config.get('shape', 'circle')
        size = obj_config.get('size', 1.0)
        material = obj_config.get('material', 'wood')
        position = obj_config.get('position', (0, 0))
        velocity = obj_config.get('velocity', (0, 0))
        
        # Get material properties
        mat_props = MATERIALS.get(material, MATERIALS['wood'])
        
        # Create body definition
        body_def = b2BodyDef()
        body_def.type = 2  # b2_dynamicBody
        body_def.position = b2Vec2(position[0], position[1])
        body_def.linearVelocity = b2Vec2(velocity[0], velocity[1])
        
        # Apply damping only if friction is enabled
        if self.friction_enabled:
            body_def.angularDamping = 0.5  # Higher angular damping to stop rotation
            body_def.linearDamping = 0.3  # Higher linear damping to slow down motion (air resistance)
        else:
            body_def.angularDamping = 0.0  # No angular damping - will spin forever
            body_def.linearDamping = 0.0  # No linear damping - will move forever
        
        # Create body
        body = self.world.CreateBody(body_def)
        
        # Create shape based on type
        if shape_type == 'circle':
            radius = size * 0.5
            shape = b2CircleShape(radius=radius)
        elif shape_type == 'box':
            half_width = size * 0.5
            half_height = size * 0.5
            shape = b2PolygonShape(box=(half_width, half_height))
        else:
            # Default to circle
            radius = size * 0.5
            shape = b2CircleShape(radius=radius)
        
        # Create fixture definition
        fixture_def = b2FixtureDef()
        fixture_def.shape = shape
        fixture_def.density = mat_props['density']
        fixture_def.friction = mat_props['friction']
        fixture_def.restitution = mat_props['restitution']
        
        # Create fixture
        body.CreateFixture(fixture_def)
        
        # Store metadata
        body.userData = {
            'type': 'object',
            'shape': shape_type,
            'size': size,
            'material': material,
        }
        
        self.bodies.append(body)
        return body
    
    def create_slope(self, slope_config: Dict[str, Any]) -> Any:
        """
        Create a slope/incline object.
        
        Args:
            slope_config: Slope configuration dictionary
            
        Returns:
            Box2D body object
        """
        angle = slope_config.get('angle', 30.0)
        material = slope_config.get('material', 'wood')
        position = slope_config.get('position', (0, -2))
        length = slope_config.get('length', 12.0)
        
        # Get material properties
        mat_props = MATERIALS.get(material, MATERIALS['wood'])
        
        # Convert angle to radians
        angle_rad = math.radians(angle)
        
        # Calculate slope dimensions
        half_length = length / 2
        thickness = 0.5
        
        # Create static body for slope
        body = self.world.CreateStaticBody(
            position=b2Vec2(position[0], position[1]),
            angle=angle_rad
        )
        
        # Create box shape for slope
        shape = b2PolygonShape(box=(half_length, thickness))
        
        # Create fixture
        fixture_def = b2FixtureDef()
        fixture_def.shape = shape
        fixture_def.friction = mat_props['friction']
        fixture_def.restitution = mat_props['restitution']
        
        body.CreateFixture(fixture_def)
        
        # Store metadata
        body.userData = {
            'type': 'slope',
            'angle': angle,
            'material': material,
            'length': length,
        }
        
        self.bodies.append(body)
        return body
    
    def create_pendulum(self, pendulum_config: Dict[str, Any]) -> List[Any]:
        """
        Create a pendulum with revolute joint.
        
        Args:
            pendulum_config: Pendulum configuration dictionary
            
        Returns:
            List of Box2D body objects [anchor, bob(s)]
        """
        position = pendulum_config.get('position', (0, 5))
        length = pendulum_config.get('length', 5.0)
        bob_size = pendulum_config.get('bob_size', 0.5)
        material = pendulum_config.get('material', 'steel')
        double = pendulum_config.get('double', False)
        initial_angle = pendulum_config.get('initial_angle', 45.0)  # degrees
        
        # Get material properties
        mat_props = MATERIALS.get(material, MATERIALS['steel'])
        
        bodies = []
        
        # Create anchor point (static)
        anchor = self.world.CreateStaticBody(
            position=b2Vec2(position[0], position[1])
        )
        anchor.userData = {'type': 'pendulum_anchor', 'name': 'anchor'}
        self.bodies.append(anchor)
        bodies.append(anchor)
        
        # Calculate initial bob position based on angle
        angle_rad = math.radians(initial_angle)
        bob_x = position[0] + length * math.sin(angle_rad)
        bob_y = position[1] - length * math.cos(angle_rad)
        
        # Create first bob with realistic air resistance
        bob1 = self.world.CreateDynamicBody(
            position=b2Vec2(bob_x, bob_y),
            linearDamping=0.05,  # Small air resistance for realistic motion
            angularDamping=0.05
        )
        bob1.CreateFixture(
            shape=b2CircleShape(radius=bob_size),
            density=mat_props['density'],
            friction=mat_props['friction'],
            restitution=mat_props['restitution']
        )
        bob1.userData = {'type': 'pendulum_bob', 'material': material}
        self.bodies.append(bob1)
        bodies.append(bob1)
        
        # Create revolute joint between anchor and bob
        from Box2D import b2RevoluteJointDef
        joint_def = b2RevoluteJointDef()
        joint_def.Initialize(anchor, bob1, anchor.position)
        joint_def.enableLimit = False
        self.world.CreateJoint(joint_def)
        
        # If double pendulum, create second bob
        if double:
            # Second bob hangs straight down from first bob (starts at rest position)
            # This creates the classic double pendulum behavior
            bob2_x = bob_x
            bob2_y = bob_y - length
            
            bob2 = self.world.CreateDynamicBody(
                position=b2Vec2(bob2_x, bob2_y),
                linearDamping=0.05,  # Small air resistance for realistic motion
                angularDamping=0.05
            )
            bob2.CreateFixture(
                shape=b2CircleShape(radius=bob_size),
                density=mat_props['density'],
                friction=mat_props['friction'],
                restitution=mat_props['restitution']
            )
            bob2.userData = {'type': 'pendulum_bob', 'material': material}
            self.bodies.append(bob2)
            bodies.append(bob2)
            
            # Create joint between first and second bob at the first bob's center
            joint_def2 = b2RevoluteJointDef()
            joint_def2.Initialize(bob1, bob2, bob1.position)
            joint_def2.enableLimit = False
            self.world.CreateJoint(joint_def2)
        
        return bodies
    
    def create_chain(self, chain_config: Dict[str, Any]) -> List[Any]:
        """
        Create a chain/rope with connected segments.
        
        Args:
            chain_config: Chain configuration dictionary
            
        Returns:
            List of Box2D body objects (segments)
        """
        start_pos = chain_config.get('start_position', (-5, 5))
        end_pos = chain_config.get('end_position', (5, 5))
        segments = chain_config.get('segments', 10)
        segment_length = chain_config.get('segment_length', None)
        material = chain_config.get('material', 'steel')
        
        # Calculate segment length if not provided
        if segment_length is None:
            total_length = math.sqrt((end_pos[0] - start_pos[0])**2 + (end_pos[1] - start_pos[1])**2)
            segment_length = total_length / segments
        
        # Get material properties
        mat_props = MATERIALS.get(material, MATERIALS['steel'])
        
        bodies = []
        
        # Create anchor points (static)
        start_anchor = self.world.CreateStaticBody(
            position=b2Vec2(start_pos[0], start_pos[1])
        )
        start_anchor.userData = {'type': 'chain_anchor', 'name': 'start'}
        self.bodies.append(start_anchor)
        bodies.append(start_anchor)
        
        end_anchor = self.world.CreateStaticBody(
            position=b2Vec2(end_pos[0], end_pos[1])
        )
        end_anchor.userData = {'type': 'chain_anchor', 'name': 'end'}
        self.bodies.append(end_anchor)
        bodies.append(end_anchor)
        
        # Calculate positions for each segment
        chain_bodies = []
        for i in range(segments):
            t = (i + 1) / (segments + 1)
            x = start_pos[0] + t * (end_pos[0] - start_pos[0])
            y = start_pos[1] + t * (end_pos[1] - start_pos[1]) - 0.5  # Slight sag
            
            # Create segment (small circle or box)
            segment = self.world.CreateDynamicBody(
                position=b2Vec2(x, y)
            )
            segment.CreateFixture(
                shape=b2CircleShape(radius=0.15),
                density=mat_props['density'] * 0.5,  # Lighter for flexibility
                friction=mat_props['friction'],
                restitution=mat_props['restitution']
            )
            segment.userData = {'type': 'chain_segment', 'material': material}
            self.bodies.append(segment)
            chain_bodies.append(segment)
        
        # Create distance joints connecting segments
        from Box2D import b2DistanceJointDef
        
        # Connect start anchor to first segment
        joint_def = b2DistanceJointDef()
        joint_def.Initialize(start_anchor, chain_bodies[0], start_anchor.position, chain_bodies[0].position)
        joint_def.frequencyHz = 4.0
        joint_def.dampingRatio = 0.5
        self.world.CreateJoint(joint_def)
        
        # Connect segments to each other
        for i in range(len(chain_bodies) - 1):
            joint_def = b2DistanceJointDef()
            joint_def.Initialize(chain_bodies[i], chain_bodies[i+1], chain_bodies[i].position, chain_bodies[i+1].position)
            joint_def.frequencyHz = 4.0
            joint_def.dampingRatio = 0.5
            self.world.CreateJoint(joint_def)
        
        # Connect last segment to end anchor
        joint_def = b2DistanceJointDef()
        joint_def.Initialize(chain_bodies[-1], end_anchor, chain_bodies[-1].position, end_anchor.position)
        joint_def.frequencyHz = 4.0
        joint_def.dampingRatio = 0.5
        self.world.CreateJoint(joint_def)
        
        bodies.extend(chain_bodies)
        return bodies
    
    def create_catapult(self, catapult_config: Dict[str, Any]) -> List[Any]:
        """
        Create a catapult with rotating arm and projectile.
        
        Args:
            catapult_config: Catapult configuration dictionary
            
        Returns:
            List of Box2D body objects [base, arm, projectile]
        """
        position = catapult_config.get('position', (0, -19.0))  # On ground
        arm_length = catapult_config.get('arm_length', 4.0)
        material = catapult_config.get('material', 'wood')
        projectile_material = catapult_config.get('projectile_material', 'stone')
        initial_angle = catapult_config.get('initial_angle', -60.0)  # degrees (negative = pulled back)
        
        # Get material properties
        mat_props = MATERIALS.get(material, MATERIALS['wood'])
        proj_props = MATERIALS.get(projectile_material, MATERIALS['stone'])
        
        bodies = []
        
        # Create base (static) - sitting ON the ground
        base_y = position[1] + 0.5  # Raise by base height so it sits on ground
        base = self.world.CreateStaticBody(
            position=b2Vec2(position[0], base_y)
        )
        base.CreateFixture(
            shape=b2PolygonShape(box=(1.0, 0.5)),
            friction=0.8
        )
        base.userData = {'type': 'catapult_base'}
        self.bodies.append(base)
        bodies.append(base)
        
        # Create rotating arm - pivot at top of base
        pivot_y = base_y + 0.5  # Top of base
        angle_rad = math.radians(initial_angle)
        arm_center_x = position[0] + (arm_length/2) * math.cos(angle_rad)
        arm_center_y = pivot_y + (arm_length/2) * math.sin(angle_rad)
        
        arm = self.world.CreateDynamicBody(
            position=b2Vec2(arm_center_x, arm_center_y),
            angle=angle_rad
        )
        arm.CreateFixture(
            shape=b2PolygonShape(box=(arm_length/2, 0.15)),
            density=mat_props['density'],
            friction=mat_props['friction']
        )
        arm.userData = {'type': 'catapult_arm', 'material': material}
        self.bodies.append(arm)
        bodies.append(arm)
        
        # Create revolute joint for arm rotation at pivot point (top of base)
        from Box2D import b2RevoluteJointDef
        pivot_point = b2Vec2(position[0], pivot_y)
        joint_def = b2RevoluteJointDef()
        joint_def.Initialize(base, arm, pivot_point)
        joint_def.enableLimit = True
        joint_def.lowerAngle = math.radians(-90)
        joint_def.upperAngle = math.radians(90)
        joint_def.enableMotor = True
        joint_def.maxMotorTorque = 20000.0  # Increased torque for better launch
        joint_def.motorSpeed = 20.0  # Faster rotation for stronger launch
        joint = self.world.CreateJoint(joint_def)
        
        # Create projectile at end of arm
        proj_x = position[0] + arm_length * math.cos(angle_rad)
        proj_y = pivot_y + arm_length * math.sin(angle_rad)
        
        projectile = self.world.CreateDynamicBody(
            position=b2Vec2(proj_x, proj_y)
        )
        projectile.CreateFixture(
            shape=b2CircleShape(radius=0.4),  # Slightly larger
            density=proj_props['density'],
            friction=proj_props['friction'],
            restitution=proj_props['restitution']
        )
        projectile.userData = {'type': 'catapult_projectile', 'material': projectile_material}
        self.bodies.append(projectile)
        bodies.append(projectile)
        
        # Weld projectile to arm temporarily (will break when launched)
        from Box2D import b2WeldJointDef
        weld_def = b2WeldJointDef()
        weld_def.Initialize(arm, projectile, projectile.position)
        weld_def.referenceAngle = 0
        self.world.CreateJoint(weld_def)
        
        return bodies
    
    def step(self):
        """Advance the simulation by one time step."""
        if not self.paused:
            self.world.Step(self.time_step, self.velocity_iterations, self.position_iterations)
            self.world.ClearForces()
    
    def pause(self):
        """Pause the simulation."""
        self.paused = True
    
    def resume(self):
        """Resume the simulation."""
        self.paused = False
    
    def toggle_pause(self):
        """Toggle pause state."""
        self.paused = not self.paused
    
    def reset(self):
        """Reset the simulation by clearing all dynamic bodies."""
        # Keep only boundary bodies
        bodies_to_destroy = [b for b in self.bodies if b.userData.get('type') != 'boundary']
        for body in bodies_to_destroy:
            self.world.DestroyBody(body)
            self.bodies.remove(body)
    
    def clear_all(self):
        """Clear all bodies including boundaries."""
        for body in self.bodies:
            self.world.DestroyBody(body)
        self.bodies.clear()
    
    def get_bodies(self) -> List[Any]:
        """Get all bodies in the simulation."""
        return [b for b in self.bodies if b.userData.get('type') == 'object']
    
    def get_body_info(self, body: Any) -> Dict[str, Any]:
        """
        Get information about a body.
        
        Args:
            body: Box2D body object
            
        Returns:
            Dictionary with body information
        """
        position = body.position
        velocity = body.linearVelocity
        angle = body.angle
        angular_vel = body.angularVelocity
        
        # Calculate kinetic energy
        mass = body.mass
        ke_linear = 0.5 * mass * (velocity.x**2 + velocity.y**2)
        ke_angular = 0.5 * body.inertia * angular_vel**2
        
        # Calculate potential energy (relative to ground at y=-7.5)
        pe = mass * 9.81 * (position.y + 7.5)
        
        return {
            'position': (position.x, position.y),
            'velocity': (velocity.x, velocity.y),
            'angle': angle,
            'angular_velocity': angular_vel,
            'mass': mass,
            'kinetic_energy': ke_linear + ke_angular,
            'potential_energy': max(0, pe),
            'total_energy': ke_linear + ke_angular + max(0, pe),
        }
    
    def get_total_energy(self) -> float:
        """Calculate total energy in the system."""
        total_energy = 0
        for body in self.get_bodies():
            info = self.get_body_info(body)
            total_energy += info['total_energy']
        return total_energy


def create_simulation(config: Dict[str, Any]) -> PhysicsSimulation:
    """
    Create a simulation from configuration.
    
    Args:
        config: Configuration dictionary from parser
        
    Returns:
        PhysicsSimulation instance
    """
    gravity = config.get('gravity', (0, -9.81))
    sim = PhysicsSimulation(gravity=gravity)
    
    # Set friction based on configuration
    friction_enabled = config.get('friction_enabled', False)
    sim.friction_enabled = friction_enabled
    
    # Recreate boundaries with proper friction
    # Clear existing boundaries
    for body in list(sim.bodies):
        if body.userData and body.userData.get('type') == 'boundary':
            sim.world.DestroyBody(body)
            sim.bodies.remove(body)
    
    # Create boundaries with friction if enabled
    friction_value = 0.8 if friction_enabled else 0.0
    sim.create_boundaries(width=100, height=40, friction=friction_value)
    
    # Create slopes first (they're static)
    for slope_config in config.get('slopes', []):
        sim.create_slope(slope_config)
    
    # Create pendulums
    for pendulum_config in config.get('pendulums', []):
        sim.create_pendulum(pendulum_config)
    
    # Create chains/ropes
    for chain_config in config.get('chains', []):
        sim.create_chain(chain_config)
    
    # Create catapults
    for catapult_config in config.get('catapults', []):
        sim.create_catapult(catapult_config)
    
    # Create objects
    for obj_config in config.get('objects', []):
        sim.create_object(obj_config)
    
    return sim
