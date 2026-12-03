@echo off
echo ===== Corriendo todas las pruebas =====
python -m pytest -v --cov=server --cov-report=term-missing --cov-report=html
echo ===== Listo. Informe visual en htmlcov\index.html =====
pause