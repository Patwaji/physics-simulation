"""
Setup script for Physics Simulation Tool
Alternative to setup.bat - pure Python installation
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and report status."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(cmd, check=True, shell=True, capture_output=False)
        print(f"✓ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} - FAILED")
        print(f"Error: {e}")
        return False

def main():
    print("="*60)
    print("Physics Simulation Tool - Python Setup Script")
    print("="*60)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"Python version: {sys.version}")
    
    # Upgrade pip first
    if not run_command(
        f"{sys.executable} -m pip install --upgrade pip setuptools wheel",
        "Upgrading pip, setuptools, and wheel"
    ):
        print("\nWarning: pip upgrade failed, continuing anyway...")
    
    # Install packages individually
    packages = [
        ("numpy>=1.24.0", "Installing numpy"),
        ("PyQt5>=5.15.0", "Installing PyQt5"),
        ("pyqtgraph>=0.13.0", "Installing pyqtgraph"),
        ("Box2D-kengz", "Installing Box2D"),
        ("python-dateutil>=2.8.0", "Installing utilities"),
    ]
    
    failed_packages = []
    
    for package, description in packages:
        if not run_command(
            f"{sys.executable} -m pip install {package}",
            description
        ):
            failed_packages.append(package)
    
    # Summary
    print("\n" + "="*60)
    print("INSTALLATION SUMMARY")
    print("="*60)
    
    if not failed_packages:
        print("✓ All packages installed successfully!")
        print("\nTo run the application:")
        print(f"  {sys.executable} -m src.main")
    else:
        print("✗ Some packages failed to install:")
        for pkg in failed_packages:
            print(f"  - {pkg}")
        print("\nPlease install failed packages manually:")
        for pkg in failed_packages:
            print(f"  pip install {pkg}")
    
    print("="*60)

if __name__ == "__main__":
    main()
