@echo off
echo ========================================
echo   Button Test Page Launcher
echo ========================================
echo.
echo Opening test page in your browser...
echo.
echo This page will help diagnose the button issue.
echo.
start http://localhost:8000/test-button.html
echo.
echo If the page doesn't open, make sure:
echo 1. Frontend server is running on port 8000
echo 2. Backend server is running on port 5050
echo.
echo Press any key to exit...
pause >nul
