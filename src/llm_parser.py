"""
LLM-based Natural Language Parser using Google Gemini
Provides more intelligent and flexible parsing of physics scenarios.
"""

import json
import os
from typing import Dict, Any, Optional
import google.generativeai as genai

# Fallback to regex parser if needed
from .nlp_parser import PhysicsParser as RegexParser


class GeminiParser:
    """Parser using Google Gemini API for natural language understanding."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini parser.
        
        Args:
            api_key: Google Gemini API key. If None, reads from GEMINI_API_KEY env variable.
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.regex_parser = RegexParser()  # Fallback parser
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            self.enabled = True
        else:
            self.model = None
            self.enabled = False
            print("Warning: No Gemini API key found. Using regex parser as fallback.")
    
    def parse(self, text: str) -> Dict[str, Any]:
        """
        Parse natural language text into simulation configuration.
        
        Args:
            text: Natural language description of physics scenario
            
        Returns:
            Dictionary with simulation configuration
        """
        if not self.enabled:
            # Fallback to regex parser
            return self.regex_parser.parse(text)
        
        try:
            # Use Gemini to parse the prompt
            config = self._parse_with_gemini(text)
            return config
        except Exception as e:
            print(f"Gemini parsing failed: {e}. Falling back to regex parser.")
            return self.regex_parser.parse(text)
    
    def _parse_with_gemini(self, text: str) -> Dict[str, Any]:
        """Use Gemini API to parse the text into configuration."""
        
        prompt = f"""You are a physics simulation parser. Convert the following natural language description into a JSON configuration for a physics simulation.

The JSON should have this structure:
{{
    "objects": [
        {{
            "shape": "circle" or "box",
            "size": float (default 1.0, can be 0.3 for tiny, 0.6 for small, 1.5 for large, etc.),
            "material": "wood", "rubber", "steel", "glass", "bouncy", "plastic", "foam", "ice", "stone", "concrete", or "metal",
            "position": [x, y] where y=-19.0 means on the ground, y=0 is center, positive y is up,
            "velocity": [vx, vy] in m/s (horizontal, vertical)
        }}
    ],
    "slopes": [
        {{
            "angle": float (degrees),
            "material": string (same as object materials),
            "position": [x, y],
            "length": float (default 14.0)
        }}
    ],
    "gravity": [gx, gy] (default [0, -9.81]),
    "friction_enabled": boolean (true if friction/rough/resistance mentioned, false if "no friction"/"frictionless"/"smooth" mentioned)
}}

Important rules:
1. Ground is at y=-20, so objects ON the ground should be at y=-19.0 (accounting for 0.5m radius)
2. If "no friction" or "frictionless" is mentioned, set friction_enabled to false
3. If "friction" or "rough" or "resistance" is mentioned, set friction_enabled to true
4. Default friction_enabled is false (frictionless)
5. For "rolling" or "running" motion, position should be y=-19.0 (on ground)
6. For projectile motion (thrown/launched), calculate velocity components from speed and angle
7. Convert units: 1 km/h = 0.278 m/s, 1 mph = 0.447 m/s
8. For collision scenarios, create objects moving toward each other with opposing velocities
9. For slopes, place ball at the top of the slope (calculate position based on angle)

User prompt: "{text}"

Return ONLY the JSON configuration, no explanations or markdown formatting. Just pure JSON."""

        response = self.model.generate_content(prompt)
        
        # Extract JSON from response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1])
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        # Parse JSON
        config = json.loads(response_text)
        
        # Validate and fix common issues
        config = self._validate_config(config)
        
        return config
    
    def _validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and fix the configuration."""
        
        # Ensure required keys exist
        if 'objects' not in config:
            config['objects'] = []
        if 'slopes' not in config:
            config['slopes'] = []
        if 'gravity' not in config:
            config['gravity'] = [0, -9.81]
        if 'friction_enabled' not in config:
            config['friction_enabled'] = False
        
        # Validate objects
        for obj in config['objects']:
            if 'shape' not in obj:
                obj['shape'] = 'circle'
            if 'size' not in obj:
                obj['size'] = 1.0
            if 'material' not in obj:
                obj['material'] = 'wood'
            if 'position' not in obj:
                obj['position'] = [0, -19.0]
            if 'velocity' not in obj:
                obj['velocity'] = [0, 0]
            
            # Ensure position and velocity are tuples
            if isinstance(obj['position'], list):
                obj['position'] = tuple(obj['position'])
            if isinstance(obj['velocity'], list):
                obj['velocity'] = tuple(obj['velocity'])
        
        # Validate slopes
        for slope in config['slopes']:
            if 'angle' not in slope:
                slope['angle'] = 30.0
            if 'material' not in slope:
                slope['material'] = 'wood'
            if 'position' not in slope:
                slope['position'] = [0, 0]
            if 'length' not in slope:
                slope['length'] = 14.0
            
            # Ensure position is tuple
            if isinstance(slope['position'], list):
                slope['position'] = tuple(slope['position'])
        
        # Ensure gravity is tuple
        if isinstance(config['gravity'], list):
            config['gravity'] = tuple(config['gravity'])
        
        return config


def parse_prompt(text: str, api_key: Optional[str] = None) -> Dict[str, Any]:
    """
    Convenience function to parse a prompt using Gemini.
    
    Args:
        text: Natural language description
        api_key: Optional Gemini API key (reads from env if not provided)
        
    Returns:
        Configuration dictionary
    """
    parser = GeminiParser(api_key=api_key)
    return parser.parse(text)
