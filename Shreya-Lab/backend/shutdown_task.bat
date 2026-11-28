
@echo off
cd /d "C:\Users\Computer Lab-1\Downloads\shreya lab2\Shreya-Lab\backend"

"C:\Users\Computer Lab-1\Downloads\shreya lab2\Shreya-Lab\.venv\Scripts\python.exe" shutdown_agent.py >> shutdown_task_test.log 2>&1

echo Exit code: %errorlevel% >> shutdown_task_test.log
