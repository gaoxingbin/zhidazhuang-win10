#ifndef BuildRoot
  #error BuildRoot must identify a completed Windows PyInstaller build
#endif
#define AppVersion "0.522"
[Setup]
AppId={{C27E8185-4858-4300-9523-202610230201}
AppName=只打庄81858（日期分期流水）
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-v0522-LiuShuiDates\{#AppVersion}
UsePreviousAppDir=no
DefaultGroupName=只打庄81858 日期分期流水
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename=ZhiDaZhuang-81858-LiuShui-DatePeriods-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang16.exe
[Files]
Source: "{#BuildRoot}\dist\ZhiDaZhuang16\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858 日期分期流水"; Filename: "{app}\ZhiDaZhuang16.exe"
Name: "{autoprograms}\只打庄81858 日期分期流水"; Filename: "{app}\ZhiDaZhuang16.exe"
[Run]
Filename: "{app}\ZhiDaZhuang16.exe"; Description: "启动只打庄81858 日期分期流水"; Flags: postinstall nowait skipifsilent
; Distinct AppId, installation folder and shortcut names ensure it cannot replace
; original v0.522 or older program files, registry keys or shortcuts.
; This copy uses LocalAppData/ZhiDaZhuang16-Compact-v0522-LiuShuiDates; it will never access original 81858 records automatically.
; The installer never bundles or removes a user's database, backups, or Excel.


