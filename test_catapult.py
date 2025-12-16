from src.simulation import PhysicsSimulation
from src.nlp_parser import parse_prompt

config = parse_prompt('a catapult')
print("Config:", config)
print("\nCatapult config:", config['catapults'][0])

sim = PhysicsSimulation()
catapult_config = config['catapults'][0]
print("\nCreating catapult...")
bodies = sim.create_catapult(catapult_config)
print(f"Created {len(bodies)} bodies:")
for b in bodies:
    user_data = b.userData if hasattr(b, 'userData') else 'no data'
    pos = b.position if hasattr(b, 'position') else 'no pos'
    print(f"  - {user_data} at {pos}")
