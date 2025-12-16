# Installation and Setup Guide

## Quick Start

Follow these steps to set up and run the Physics Simulation Tool:

### 1. Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Windows 10/11 (or adjust commands for your OS)

### 2. Setup Virtual Environment

```powershell
# Navigate to project directory
cd c:\Users\babaji\Documents\physics-simulation

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# OR for Command Prompt
.\.venv\Scripts\activate.bat
```

If you get an execution policy error in PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 3. Install Dependencies

**Option 1: Automated Setup (Recommended)**
```powershell
# Run the setup script
setup.bat
```

**Option 2: Python Setup Script**
```powershell
.\.venv\Scripts\activate
python setup.py
```

**Option 3: Manual Installation (if automated fails)**
```powershell
# Activate virtual environment first
.\.venv\Scripts\activate

# Upgrade pip and build tools
python -m pip install --upgrade pip setuptools wheel

# Install packages one by one
pip install "numpy>=1.24.0"
pip install "PyQt5>=5.15.0"
pip install "pyqtgraph>=0.13.0"
pip install Box2D-kengz
pip install "python-dateutil>=2.8.0"
```

### 4. Run the Application

```powershell
# Option 1: Quick run
run.bat

# Option 2: Manual
.\.venv\Scripts\activate
python -m src.main

# Option 3: Direct
python src/main.py
```

## Troubleshooting

### Common Issues

#### 1. "Cannot import 'setuptools.build_meta'" Error

**SOLVED!** Use the standard `box2d` package instead:
```powershell
pip install box2d
```

This installs pre-built wheels that work on Windows without build tools!

#### 2. Box2D Installation Issues

**SOLVED!** The standard `box2d` package now works on Windows:

```powershell
pip install box2d
```

No need for Box2D-kengz or build tools anymore!

#### 3. PyQt5 Issues

If PyQt5 doesn't install correctly:
```powershell
pip install PyQt5 --force-reinstall
# OR
pip install PyQt5 --no-cache-dir
```

#### 4. spaCy Model Issues (Optional - Not Required for v1)

spaCy is optional for v1. If you want to install it later:
```powershell
pip install spacy
python -m spacy download en_core_web_sm --direct
```

#### 5. Virtual Environment Activation Issues

**PowerShell Execution Policy Error:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Cannot find activate script:**
Make sure you're in the project directory:
```powershell
cd c:\Users\babaji\Documents\physics-simulation
.\.venv\Scripts\Activate.ps1
```

#### 6. "Module not found" when running

Make sure:
1. Virtual environment is activated (you should see `(.venv)` in your prompt)
2. All packages installed successfully
3. Running from the project root directory

```powershell
# Verify installation
python -c "import Box2D; print('Box2D OK')"
python -c "from PyQt5.QtCore import QT_VERSION_STR; print('PyQt5 OK')"
python -c "import pyqtgraph; print('pyqtgraph OK')"
```

## Verification

To verify everything is installed correctly:

```powershell
python -c "import Box2D; print('Box2D:', Box2D.__version__)"
python -c "from PyQt5.QtCore import QT_VERSION_STR; print('PyQt5:', QT_VERSION_STR)"
python -c "import pyqtgraph; print('pyqtgraph:', pyqtgraph.__version__)"
python -c "import spacy; print('spaCy:', spacy.__version__)"
```

## Development Setup

For development, you may want additional tools:

```powershell
pip install pytest pylint black mypy
```

## Next Steps

Once installed, run the application and try these example prompts:
- "three bouncy balls falling"
- "a steel box sliding on ice"
- "five rubber spheres"
- "two large blocks colliding"
