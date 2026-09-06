@echo off
cd /d "%~dp0"
echo Starting local Beer Challenge dashboard...
echo Open http://localhost:8000 in your browser.
python -m http.server 8000
pause
