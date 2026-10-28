#ifndef BuildRoot
  #error BuildRoot must identify a completed Windows PyInstaller build
#endif
#define AppVersion "0.522"
[Setup]
AppId={{51F3EB68-484A-47B2-BDEE-202610270901}
AppName=只打庄81858-预盈及其他修改版
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-ProfitOther-20261027\{#AppVersion}
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-预盈及其他修改版
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename=ZhiDaZhuang-81858-ProfitOther-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang16.exe
[Files]
Source: "{#BuildRoot}\dist\ZhiDaZhuang16\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-预盈及其他修改版"; Filename: "{app}\ZhiDaZhuang16.exe"
Name: "{autoprograms}\只打庄81858-预盈及其他修改版"; Filename: "{app}\ZhiDaZhuang16.exe"
[Run]
Filename: "{app}\ZhiDaZhuang16.exe"; Description: "启动只打庄81858-预盈及其他修改版"; Flags: postinstall nowait skipifsilent
; Distinct AppId, installation folder and shortcut names ensure it cannot replace
; original v0.522 or older program files, registry keys or shortcuts.
; This copy uses LocalAppData/ZhiDaZhuang16-Compact-v0522-LedgerToggle; it will never access original 81858 records automatically.
; The installer never bundles or removes a user's database, backups, or Excel.




