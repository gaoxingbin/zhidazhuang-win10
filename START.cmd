@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
echo 正在检查启动环境，请不要关闭窗口。
py -3 -c "import sys,tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
  py -3 desktop_app.py
  goto finished
)
python -c "import sys,tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
  python desktop_app.py
  goto finished
)
echo 电脑缺少 Python 图形运行环境。
echo 请在接下来打开的官方安装器中点击 Install Now，安装完成后关闭安装器。
echo 安装完成后，再双击这个 START 文件即可。
powershell -NoProfile -Command "Start-Process 'https://www.python.org/downloads/windows/'"
pause
exit /b 1
:finished
if errorlevel 1 (
 echo 启动未成功。请把此窗口拍照发给我，不要删除原程序或记录。
 pause
)
endlocal
