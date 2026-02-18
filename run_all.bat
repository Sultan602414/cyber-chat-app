@echo off
echo ===================================================
echo Cyber Chat App - Auto Launcher
echo ===================================================

echo [1/4] Installing/Verifying dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies. 
    echo Please ensure Python is installed and 'python' command works.
    echo You can try: 'py -m pip install -r requirements.txt' or 'python3 -m pip ...'
    pause
    exit /b %errorlevel%
)
echo Dependencies verified.

echo [2/4] Starting Chat Server (Port 65432)...
start "Chat Server" cmd /k "python server.py"

echo [3/4] Starting Sender App (Port 5000)...
start "Sender App" cmd /k "python sender.py"

echo [4/4] Starting Receiver App (Port 5001)...
start "Receiver App" cmd /k "python receiver.py"

echo ===================================================
echo All components executed in separate windows.
echo If any window closes immediately, check its output for errors.
echo NOTE: If ports (65432, 5000, 5001) are already in use, 
echo please close conflicting "python" windows/processes manually.
echo ===================================================
pause
