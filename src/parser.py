"""
Simple natural language parser for physics scenarios.
Converts English descriptions to physics configs.
"""

import re

# Material properties: elasticity, friction, density
MATERIALS = {
    'rubber': {'elasticity': 0.85, 'friction': 0.4, 'density': 1.2},
    'bouncy': {'elasticity': 0.9, 'friction': 0.3, 'density': 1.0},
    'glass': {'elasticity': 0.3, 'friction': 0.2, 'density': 1.5},
    'steel': {'elasticity': 0.5, 'friction': 0.15, 'density': 2.0},
    'wood': {'elasticity': 0.4, 'friction': 0.5, 'density': 1.8},
    'plastic': {'elasticity': 0.6, 'friction': 0.35, 'density': 1.1},
    'foam': {'elasticity': 0.8, 'friction': 0.2, 'density': 0.5},
    'ice': {'elasticity': 0.2, 'friction': 0.02, 'density': 0.9},
}

# Number words
NUMBERS = {
    'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
    'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
}

# Shapes
SHAPES = ['ball', 'sphere', 'marble', 'rock', 'stone', 'pebble', 'circle']

# Sizes
SIZES = {
    'tiny': 0.3, 'small': 0.6, 'medium': 1.0, 'large': 1.5,
    'huge': 2.0, 'giant': 2.5,
}


def parse_number(text):
    """Extract number from text."""
    # Try regex number first
    m = re.search(r'\d+', text)
    if m:
        return int(m.group())
    
    # Try word number
    text_lower = text.lower()
    for word, num in NUMBERS.items():
        if word in text_lower:
            return num
    
    return 1


def parse_prompt(prompt_text):
    """
    Parse natural language prompt into physics config.
    
    Examples:
        "five bouncy balls"
        "three balls and a ramp"
        "ball at 200,100 with velocity 100,0"
        "gravity 500; two rubber balls"
    """
    prompt_text = prompt_text.strip() or "five bouncy balls"
    text_lower = prompt_text.lower()
    
    config = {
        'objects': [],
        'gravity': 900,
    }
    
    # Parse gravity if present
    m = re.search(r'gravity\s*[=:]?\s*(\d+)', text_lower)
    if m:
        config['gravity'] = int(m.group(1))
    
    # Split by semicolon or 'and'
    clauses = re.split(r';|\band\b', prompt_text)
    
    for clause in clauses:
        clause = clause.strip().lower()
        if not clause:
            continue
        
        # Check if it's a ramp
        if any(word in clause for word in ['ramp', 'slope', 'incline']):
            ramp = {
                'type': 'ramp',
                'angle': 30,
                'length': 300,
                'position': [400, 500],
            }
            # Parse angle
            m = re.search(r'(\d+)\s*(?:degree|deg)?', clause)
            if m:
                ramp['angle'] = int(m.group(1))
            config['objects'].append(ramp)
            continue
        
        # It's a ball
        count = parse_number(clause)
        
        # Create ball objects
        for i in range(count):
            ball = {
                'type': 'ball',
                'radius': 35,
                'mass': 2,
                'position': [300 + i * 100, 100],
                'velocity': [0, 0],
                'elasticity': 0.75,
                'friction': 0.4,
            }
            
            # Parse material
            for material, props in MATERIALS.items():
                if material in clause:
                    ball.update(props)
                    break
            
            # Parse size
            for size, mult in SIZES.items():
                if size in clause:
                    ball['radius'] *= mult
                    break
            
            # Parse position
            m = re.search(r'(?:at|position)\s+(\d+)\s*,\s*(\d+)', clause)
            if m:
                ball['position'] = [int(m.group(1)), int(m.group(2))]
            
            # Parse velocity
            m = re.search(r'velocity\s+(\d+)\s*,\s*(\d+)', clause)
            if m:
                ball['velocity'] = [int(m.group(1)), int(m.group(2))]
            
            config['objects'].append(ball)
    
    return config
