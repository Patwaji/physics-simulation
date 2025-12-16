@echo off
REM Quick run script for Physics Simulation Tool

echo Starting Physics Simulation Tool...
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Run the application
python -m src.main

pause
