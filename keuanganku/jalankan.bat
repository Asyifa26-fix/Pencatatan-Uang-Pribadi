@echo off
REM ============================================================
REM  JALANKAN.BAT - Menjalankan aplikasi Catatan Keuanganku
REM  Cara pakai: klik dua kali berkas ini, ATAU di terminal
REM  VS Code ketik:  .\jalankan.bat   lalu Enter
REM ============================================================
title Catatan Keuanganku

REM Pindah ke folder tempat berkas ini berada (folder proyek),
REM jadi tidak masalah terminal sedang berada di folder mana.
cd /d "%~dp0"

echo.
echo [1/3] Mencari Python...
set "PY="
py --version >nul 2>nul && set "PY=py"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY goto tidak_ada_python
%PY% --version

echo.
echo [2/3] Memasang library Flask dan pytest...
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto pip_gagal

echo.
echo [3/3] Menjalankan aplikasi...
echo Browser akan terbuka otomatis ke http://127.0.0.1:5000
echo Untuk berhenti, tekan Ctrl + C di jendela ini.
echo.
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
%PY% app.py
pause
exit /b 0

:tidak_ada_python
echo.
echo [GAGAL] Python belum terpasang atau belum masuk PATH.
echo 1. Unduh Python dari https://www.python.org/downloads/
echo 2. Saat memasang, CENTANG "Add python.exe to PATH".
echo 3. Tutup lalu buka lagi VS Code, kemudian jalankan berkas ini lagi.
pause
exit /b 1

:pip_gagal
echo.
echo [GAGAL] Library tidak berhasil dipasang.
echo Pastikan internet menyala, lalu jalankan berkas ini lagi.
pause
exit /b 1
