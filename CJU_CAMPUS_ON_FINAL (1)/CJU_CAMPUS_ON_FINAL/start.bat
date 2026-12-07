@echo off
cd /d "%~dp0"
py -3.14 -m streamlit run app.py --server.address=0.0.0.0 --server.headless=false
pause