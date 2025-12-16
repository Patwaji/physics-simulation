"""
Physics Simulation Tool Package
Natural language-driven physics simulation with Box2D and PyQt.
"""

__version__ = "1.0.0"

from .nlp_parser import parse_prompt, PhysicsParser
from .simulation import PhysicsSimulation, create_simulation
from .renderer import SimulationRenderer
from .gui import PhysicsSimulatorGUI, run_gui

__all__ = [
    'parse_prompt',
    'PhysicsParser',
    'PhysicsSimulation',
    'create_simulation',
    'SimulationRenderer',
    'PhysicsSimulatorGUI',
    'run_gui',
]
