@echo off
echo.
echo ========================================
echo   NeuroEval - Host Evaluation Session
echo ========================================
echo.
echo Opening host session page...
echo.
start http://localhost:8000/host-session.html
echo.
echo Instructions:
echo 1. Enter your name and session details
echo 2. Click "Create Session & Generate Link"
echo 3. Copy the link and send to candidate
echo 4. Wait for candidate to join
echo 5. Monitor their video in real-time
echo 6. Click "End Session & Analyze" when done
echo.
echo The candidate's video will be recorded and analyzed automatically!
echo.
pause
