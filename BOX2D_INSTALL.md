# Box2D Installation Guide for Windows

## The Problem

Box2D-kengz requires SWIG (Simplified Wrapper and Interface Generator) to build from source on Windows. This causes installation failures.

## Solutions

### Option 1: Install Pre-built Box2D Wheel (Recommended)

Download a pre-built wheel from Christoph Gohlke's collection:

1. Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pybox2d
2. Download the appropriate `.whl` file for your Python version:
   - For Python 3.13: `Box2D-2.3.10-cp313-cp313-win_amd64.whl`
   - For Python 3.12: `Box2D-2.3.10-cp312-cp312-win_amd64.whl`
   - For Python 3.11: `Box2D-2.3.10-cp311-cp311-win_amd64.whl`
   - For Python 3.10: `Box2D-2.3.10-cp310-cp310-win_amd64.whl`

3. Install the downloaded wheel:
```powershell
cd c:\Users\babaji\Documents\physics-simulation
.\.venv\Scripts\activate
pip install path\to\downloaded\Box2D-2.3.10-cpXXX-cpXXX-win_amd64.whl
```

### Option 2: Use Pymunk Instead (Alternative)

Pymunk is another 2D physics engine that's easier to install on Windows:

```powershell
pip install pymunk
```

We can modify the code to use Pymunk instead of Box2D.

### Option 3: Install SWIG and Build Tools (Advanced)

1. Install Visual Studio Build Tools:
   - Download: https://visualstudio.microsoft.com/downloads/
   - Install "Desktop development with C++" workload

2. Install SWIG:
   - Download: http://www.swig.org/download.html
   - Extract and add to PATH

3. Then install Box2D:
```powershell
pip install Box2D-kengz
```

### Option 4: Use WSL (Windows Subsystem for Linux)

Install Ubuntu on WSL and run the entire project there:
```bash
# In WSL
python3 -m venv .venv
source .venv/bin/activate
pip install Box2D-kengz PyQt5 pyqtgraph numpy python-dateutil
```

## Recommended Approach for This Project

**Use Pymunk** - It's easier to install and provides similar functionality.

I'll create an updated version that works with Pymunk instead.
