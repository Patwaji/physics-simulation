"""
Installation verification script
Run this to check if all dependencies are installed correctly
"""

import sys

def check_import(module_name, import_statement, display_name=None):
    """Check if a module can be imported."""
    if display_name is None:
        display_name = module_name
    
    try:
        exec(import_statement)
        print(f"✓ {display_name} - OK")
        return True
    except ImportError as e:
        print(f"✗ {display_name} - FAILED")
        print(f"  Error: {e}")
        return False

def main():
    print("="*60)
    print("Physics Simulation Tool - Installation Verification")
    print("="*60)
    print()
    
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    print()
    
    print("Checking dependencies...")
    print("-"*60)
    
    results = []
    
    # Check core dependencies
    results.append(check_import("numpy", "import numpy"))
    results.append(check_import("PyQt5", "from PyQt5.QtCore import QT_VERSION_STR"))
    results.append(check_import("pyqtgraph", "import pyqtgraph"))
    results.append(check_import("Box2D", "import Box2D"))
    results.append(check_import("dateutil", "import dateutil", "python-dateutil"))
    
    print()
    print("-"*60)
    
    # Optional dependencies
    print("\nOptional dependencies (not required for v1):")
    print("-"*60)
    check_import("spacy", "import spacy", "spaCy (optional)")
    
    print()
    print("="*60)
    
    # Summary
    if all(results):
        print("SUCCESS! All required dependencies are installed.")
        print()
        print("You can now run the application:")
        print("  python -m src.main")
        print("  OR")
        print("  run.bat")
    else:
        print("FAILED! Some dependencies are missing.")
        print()
        print("Please install missing dependencies:")
        print("  pip install Box2D-kengz PyQt5 pyqtgraph numpy python-dateutil")
    
    print("="*60)

if __name__ == "__main__":
    main()
