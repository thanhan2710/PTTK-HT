@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================
echo   KMA-NetInfra - He thong Quan ly Ha tang Mang HV KTMM
echo   Truy cap: http://127.0.0.1:5055
echo ============================================================
python -c "import flask" 2>nul
if errorlevel 1 (
    echo [KMA-NetInfra] Dang cai dat thu vien tu requirements.txt...
    python -m pip install -r requirements.txt
)
python run.py
pause
