"""
Main entry point for the Physics Simulation Tool.
Now using Pygame for better graphics and performance!
"""

import sys
import os

# Add src to path if needed
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Main entry point."""
    try:
        from src.pygame_gui import PhysicsSimulatorApp
        
        # Create and run Pygame application
        app = PhysicsSimulatorApp()
        app.run()
        
    except ImportError as e:
        print(f"Error: Missing required package - {e}")
        print("\nPlease install required packages:")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
