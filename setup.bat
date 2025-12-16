@echo off
REM Quick setup script for Physics Simulation Tool

echo ============================================
echo Physics Simulation Tool - Setup Script
echo ============================================
echo.

REM Check if virtual environment exists
if not exist ".venv\" (
    echo Creating virtual environment...
    python -m venv .venv
    echo Virtual environment created.
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Upgrade pip, setuptools, and wheel
echo.
echo Upgrading pip, setuptools, and wheel...
python -m pip install --upgrade pip setuptools wheel

REM Install dependencies
echo.
echo Installing dependencies...
echo.

echo [1/5] Installing numpy...
pip install "numpy>=1.24.0"

echo.
echo [2/5] Installing PyQt5...
pip install "PyQt5>=5.15.0"

echo.
echo [3/5] Installing pyqtgraph...
pip install "pyqtgraph>=0.13.0"

echo.
echo [4/5] Installing Box2D...
pip install "box2d>=2.3.10"

echo.
echo [5/5] Installing utilities...
pip install "python-dateutil>=2.8.0"

echo.
echo ============================================
echo Setup complete!
echo ============================================
echo.
echo To run the application:
echo   Run: run.bat
echo   OR
echo   Manual: .venv\Scripts\activate then python -m src.main
echo.

pause
