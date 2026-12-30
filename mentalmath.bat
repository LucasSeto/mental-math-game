@echo off
py -3 "%~dp0mentalmath.py"
if errorlevel 1 (
    echo.
    echo Could not start Mental Math. Install Python 3 and make sure the "py" launcher is available.
    pause
)
