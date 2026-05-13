@echo off
REM Script para iniciar ambos servidores (Backend + Frontend)
REM Windows

echo ========================================
echo Sistema de Gestion de Ventas e Inventario
echo ========================================
echo.

REM Backend
cd backend
echo Iniciando servidor Backend en puerto 8000...
start /B python manage.py runserver 0.0.0.0:8000

REM Frontend
cd ..\frontend
echo Iniciando servidor Frontend en puerto 3000...
start /B python server.py

REM Esperar un poco
timeout /t 3 /nobreak

REM Abrir navegador
echo.
echo Abriendo navegador en http://localhost:3000
start http://localhost:3000

echo.
echo Servidores iniciados:
echo - Backend:  http://localhost:8000/api
echo - Admin:    http://localhost:8000/admin
echo - Frontend: http://localhost:3000
echo.
echo Usuario Admin: admin / admin123
echo.
pause
