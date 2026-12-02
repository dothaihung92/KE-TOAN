@echo off
REM Chuyen ve DUNG thu muc chua file start.bat nay — khi chay bang "Run as
REM administrator", Windows co the tu doi thu muc lam viec ve System32,
REM khien cac lenh phia duoi (pip install -r requirements.txt, python
REM server.py...) tim nham file/thu muc va bao loi "khong tim thay".
cd /d "%~dp0"
chcp 65001 >nul
title Phan mem Quan ly Hoa don dien tu
color 0A
echo ============================================================
echo    PHAN MEM QUAN LY HOA DON DIEN TU - DA CONG TY
echo ============================================================
echo.

REM ====== Canh bao neu dang chay TRONG file .zip (Windows giai nen tam vao Temp -> mat du lieu) ======
echo %~dp0| findstr /i /l "\Temp\ .zip" >nul 2>&1
if not errorlevel 1 (
    echo [!] CANH BAO: Ban dang mo phan mem TRUC TIEP trong file nen ^(.zip^) hoac thu muc tam.
    echo     Hay GIAI NEN ra 1 thu muc rieng ^(chuot phai - Extract All^) roi chay start.bat o do,
    echo     neu khong du lieu co the bi mat khi dong cua so.
    echo.
)

REM ====== Tu dong do lenh Python: thu python, py, python3, roi quet cac thu muc cai dat thuong gap ======
REM Truong hop Python da cai nhung chua vao PATH, hoac bi Windows chan bang App execution aliases,
REM se duoc tu tim ra o buoc quet thu muc - khong can nguoi dung lam gi.
set PYEXE=
call :TRYPY python
if not defined PYEXE call :TRYPY py
if not defined PYEXE call :TRYPY python3
if not defined PYEXE call :FINDPY

REM ====== Neu chua co Python phu hop - hoac qua cu duoi 3.9 - TU DONG tai va cai dat tu python.org ======
if defined PYEXE goto :PYOK

echo [!] Khong tim thay Python phu hop tren may - dang TU DONG tai va cai dat Python.
echo     (Can ket noi Internet, vui long cho vai phut - khong can thao tac gi.)
echo.
REM Dung Python 3.11.9: on dinh, co san wheel cai dat nhanh cho tat ca thu vien
REM (ddddocr/onnxruntime/numpy...) nen cai xong chay ngay, khong phai build.
set "PYVER=3.11.9"
set "PYINST=%TEMP%\python-%PYVER%-amd64.exe"
set "PYURL=https://www.python.org/ftp/python/%PYVER%/python-%PYVER%-amd64.exe"
if exist "%PYINST%" del "%PYINST%" >nul 2>&1

echo [*] Dang tai Python %PYVER% tu python.org ...
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; try{ Invoke-WebRequest -UseBasicParsing -Uri '%PYURL%' -OutFile '%PYINST%' }catch{ exit 1 }" >nul 2>&1
call :CHECKSIZE
if not exist "%PYINST%" (
    echo [*] Thu cach tai khac ^(curl^) ...
    curl.exe -L --retry 3 -o "%PYINST%" "%PYURL%" >nul 2>&1
    call :CHECKSIZE
)
if not exist "%PYINST%" (
    echo [*] Thu cach tai khac ^(bitsadmin^) ...
    bitsadmin /transfer pyget /download /priority foreground "%PYURL%" "%PYINST%" >nul 2>&1
    call :CHECKSIZE
)
if not exist "%PYINST%" (
    echo.
    echo [LOI] Tai Python that bai. Kiem tra ket noi mang roi chay lai start.bat,
    echo       hoac tai thu cong tai: https://www.python.org/downloads/
    echo       ^(nho TICK "Add Python to PATH" khi cai^), cai xong chay lai start.bat.
    echo.
    pause
    exit /b
)

echo [*] Dang cai dat Python ^(im lang, khong can bam gi^)...
REM Cai theo NGUOI DUNG hien tai: khong can quyen Admin, khong hien hop thoai UAC.
REM PrependPath=1 tu them Python vao PATH cho lan sau.
"%PYINST%" /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_launcher=0 Include_test=0 Include_doc=0 Shortcuts=0 AssociateFiles=0
del "%PYINST%" >nul 2>&1

REM ====== Do lai Python vua cai - PATH chua cap nhat trong phien CMD nay ======
set PYEXE=
call :FINDPY
if not defined PYEXE call :TRYPY py
if not defined PYEXE call :TRYPY python
if not defined PYEXE (
    echo.
    echo [LOI] Da cai Python nhung chua nhan dien ngay duoc.
    echo       Vui long DONG cua so nay va mo lai start.bat mot lan nua
    echo       ^(hoac khoi dong lai may^) roi chay tiep - lan sau se chay binh thuong.
    echo.
    pause
    exit /b
)
echo [OK] Da cai dat Python xong!
echo.

:PYOK
echo [OK] Da tim thay Python: %PYEXE%
"%PYEXE%" --version
echo.

REM ====== Tu dong cap nhat phan mem tu GitHub (neu co ban moi) ======
REM Truoc het LAM MOI update.py bang curl.exe/PowerShell (dung kho chung chi cua Windows). May cu hay bi loi SSL
REM "CERTIFICATE_VERIFY_FAILED" khi update.py cu tai bang Python -> khong bao gio cap nhat duoc; buoc nay tu go vong luan quan do.
call :LAMMOI_UPDATE
if exist "update.py" (
    echo [*] Dang kiem tra cap nhat phan mem...
    "%PYEXE%" update.py
    if errorlevel 10 (
        echo [*] Da cap nhat trinh khoi dong - khoi dong lai...
        start "" "%~f0"
        exit /b
    )
    echo.
)

REM ====== Kiem tra thu vien da cai DAY DU chua ======
REM Kiem tra bang cach THU TIM tung module (find_spec) - tin cay hon file
REM .installed vi .installed co the bi COPY theo khi mang thu muc sang may khac,
REM khien may moi tuong da cai roi nhung thuc te CHUA co thu vien -> loi
REM "ModuleNotFoundError: No module named 'requests'".
set NEEDINSTALL=
"%PYEXE%" -c "import importlib.util as u,sys; m=['requests','fastapi','uvicorn','openpyxl','multipart','ddddocr','PIL','svglib','reportlab','curl_cffi','selenium']; sys.exit(0 if all(u.find_spec(x) for x in m) else 1)" >nul 2>&1
if errorlevel 1 set NEEDINSTALL=1

REM requirements.txt moi hon .installed -> co the co thu vien moi -> cai lai
if not defined NEEDINSTALL (
    "%PYEXE%" -c "import os,sys; sys.exit(0 if os.path.exists('.installed') and os.path.getmtime('.installed')>=os.path.getmtime('requirements.txt') else 1)" >nul 2>&1
    if errorlevel 1 set NEEDINSTALL=1
)

if defined NEEDINSTALL (
    echo [*] Dang cai/cap nhat thu vien can thiet...
    echo     (Chi cham lan nay, cac lan sau se mo nhanh^)
    echo.
    "%PYEXE%" -m pip install --upgrade pip >nul 2>&1
    "%PYEXE%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo [!] Cai tron bo that bai - thu cai TUNG thu vien ^(thu vien phu loi se duoc bo qua^)...
        for /f "usebackq eol=# tokens=1 delims=; " %%L in ("requirements.txt") do (
            "%PYEXE%" -m pip install %%L >nul 2>&1
            if errorlevel 1 echo     [!] Khong cai duoc: %%L
        )
        REM Chi DUNG neu thieu thu vien BAT BUOC de chay phan mem - thu vien phu nhu pywinauto/pyodbc/ddddocr thieu thi chi mat tinh nang rieng
        "%PYEXE%" -c "import importlib.util as u,sys; m=['requests','fastapi','uvicorn','openpyxl','multipart']; sys.exit(0 if all(u.find_spec(x) for x in m) else 1)" >nul 2>&1
        if errorlevel 1 (
            echo.
            echo [LOI] Cai thu vien that bai. Kiem tra ket noi mang roi chay lai.
            pause
            exit /b
        )
    )
    echo. > .installed
    echo.
    echo [OK] Da cai xong thu vien!
    echo.
)

REM ====== Kiem tra bo giai captcha (ddddocr) co CHAY duoc khong ======
REM ddddocr dung onnxruntime -> can 'Microsoft Visual C++ Redistributable'.
REM May moi thuong THIEU goi nay -> ddddocr khong nap duoc -> tu dang nhap
REM (OCR) that bai voi ma rong. Neu phat hien loi -> tu tai & cai VC++ Redist.
REM Chi kiem tra khi VUA cai thu vien (may moi) - tranh cham moi lan khoi dong.
if not defined NEEDINSTALL goto :OCROK
"%PYEXE%" -c "import ddddocr; ddddocr.DdddOcr(show_ad=False)" >nul 2>&1
if not errorlevel 1 goto :OCROK
echo [!] Bo giai captcha chua chay duoc - co the may thieu Visual C++ Redistributable.
echo [*] Dang tai va cai 'Microsoft Visual C++ Redistributable (x64)' ...
set "VCINST=%TEMP%\vc_redist.x64.exe"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; try{ Invoke-WebRequest -Uri 'https://aka.ms/vs/17/release/vc_redist.x64.exe' -OutFile '%VCINST%' }catch{ exit 1 }"
if exist "%VCINST%" (
    "%VCINST%" /install /quiet /norestart
    del "%VCINST%" >nul 2>&1
    REM do lai
    "%PYEXE%" -c "import ddddocr; ddddocr.DdddOcr(show_ad=False)" >nul 2>&1
    if not errorlevel 1 (
        echo [OK] Da cai VC++ Redistributable - bo giai captcha da chay duoc!
    ) else (
        echo [!] Van chua chay duoc. Vui long cai tay 'Microsoft Visual C++ Redistributable x64'
        echo     tai: https://aka.ms/vs/17/release/vc_redist.x64.exe  roi mo lai phan mem.
        echo     ^(Van co the dung nut "Lay ma" de nhap captcha bang TAY.^)
    )
) else (
    echo [!] Khong tai duoc VC++ Redistributable ^(kiem tra mang^). Ban co the:
    echo     - Cai tay tai: https://aka.ms/vs/17/release/vc_redist.x64.exe
    echo     - Hoac dung nut "Lay ma" de nhap captcha bang TAY.
)
echo.
:OCROK

echo [*] Dang khoi dong phan mem...
echo [*] Trinh duyet se tu mo tai: http://127.0.0.1:8686
echo.
echo  ====^> DE TAT PHAN MEM: dong cua so nay ^<====
echo.
"%PYEXE%" server.py
REM Thoat code 0 = tu tat co chu dich (dong cua so phan mem -> server tu tat
REM theo) -> dong luon cua so nay, KHONG dung lai cho bam phim. Thoat code
REM khac 0 (loi/crash) -> van dung lai (pause) de nguoi dung doc duoc loi
REM truoc khi dong.
if errorlevel 1 (
    pause
)
REM "exit" (KHONG phai "exit /b") de DONG HAN cua so dong lenh/tab Windows
REM Terminal - de script chay het file ma khong co "exit" thi cmd.exe van
REM o lai man hinh nhap lenh (nhu truoc day van thay), du server da tu tat.

exit

REM ============================ HAM PHU ============================
:TRYPY
REM %~1 = lenh/duong dan python can thu. Chi nhan neu chay duoc VA phien ban tu 3.9 tro len - thu vien can wheel 3.9+.
"%~1" --version >nul 2>&1
if errorlevel 1 goto :eof
"%~1" -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>&1
if errorlevel 1 goto :eof
set "PYEXE=%~1"
goto :eof

:FINDPY
REM Quet cac thu muc cai dat Python thuong gap - ke ca khi Python KHONG nam trong PATH hoac lenh python bi Windows chan
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%~D\python.exe" call :TRYPY "%%~D\python.exe"
)
for /d %%D in ("%ProgramFiles%\Python3*") do (
    if exist "%%~D\python.exe" call :TRYPY "%%~D\python.exe"
)
for /d %%D in ("C:\Python3*") do (
    if exist "%%~D\python.exe" call :TRYPY "%%~D\python.exe"
)
goto :eof

:LAMMOI_UPDATE
set "RAWU=https://raw.githubusercontent.com/dothaihung92/ke-toan/claude/invoice-retrieval-software-jidehw/update.py"
if exist "update.py.tmp" del "update.py.tmp" >nul 2>&1
curl.exe -fsSL --max-time 30 -o "update.py.tmp" "%RAWU%" >nul 2>&1
if not exist "update.py.tmp" powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; try{ (New-Object Net.WebClient).DownloadFile('%RAWU%','update.py.tmp') }catch{ exit 1 }" >nul 2>&1
if not exist "update.py.tmp" goto :eof
REM chi nhan neu tai ve du lon (>2KB) - tranh ghi de bang trang loi
for %%A in ("update.py.tmp") do if %%~zA GTR 2000 move /y "update.py.tmp" "update.py" >nul 2>&1
if exist "update.py.tmp" del "update.py.tmp" >nul 2>&1
goto :eof

:CHECKSIZE
REM File tai ve nho hon 1MB = tai hong, trang loi -> xoa de thu cach khac
if not exist "%PYINST%" goto :eof
for %%A in ("%PYINST%") do if %%~zA LSS 1000000 del "%PYINST%" >nul 2>&1
goto :eof
