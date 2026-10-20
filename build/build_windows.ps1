param([string]$Python="py",[string]$ISCC="ISCC.exe",[switch]$IsolatedWindowsVM)
$ErrorActionPreference="Stop"
$Arguments=@("-3.12",(Join-Path $PSScriptRoot "windows_build.py"),"--iscc",$ISCC)
if ($IsolatedWindowsVM) {$Arguments+="--isolated-windows-vm"}
& $Python @Arguments
exit $LASTEXITCODE
