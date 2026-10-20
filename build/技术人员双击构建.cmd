@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0.."
echo 本入口仅用于干净的Windows隔离构建机，不用于现有日常使用电脑。
set "ZDB_COMPILER=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ZDB_COMPILER%" (
  echo 缺少官方Inno Setup 6。请技术人员先配置构建环境。
  pause
  exit /b 2
)
py -3.12 build\windows_build.py --isolated-windows-vm --iscc "%ZDB_COMPILER%"
set "ZDB_RESULT=%ERRORLEVEL%"
echo 构建流程退出码：%ZDB_RESULT%。0也只表示候选流程通过，不表示正式验收。
pause
exit /b %ZDB_RESULT%
