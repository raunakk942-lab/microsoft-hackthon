@echo off
echo ======================================
echo   Pushing to GitHub Repository
echo ======================================
echo.

cd /d "%~dp0"

echo Initializing Git repository...
git init

echo Adding remote repository...
git remote add origin https://github.com/raunakk942-lab/microsoft-hackthon.git 2>nul
if errorlevel 1 (
    echo Remote already exists, updating...
    git remote set-url origin https://github.com/raunakk942-lab/microsoft-hackthon.git
)

echo.
echo Adding all files...
git add .

echo.
echo Creating commit...
git commit -m "Add mantraGuru loan platform with Yoursaathi AI assistant"

echo.
echo Setting main branch...
git branch -M main

echo.
echo Pushing to GitHub...
git push -u origin main --force

echo.
echo ======================================
echo   Push Complete!
echo ======================================
echo.
pause
