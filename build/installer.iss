#ifndef BuildRoot
  #error BuildRoot must identify a completed Windows PyInstaller build
#endif
#define AppVersion "0.5.1"
[Setup]
AppId={{96384C63-7194-4A2C-BE86-9B9F29270E15}
AppName=只打庄300万口（紧凑04独立版）
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ZhiDaZhuang16-Compact04-Isolated\{#AppVersion}
UsePreviousAppDir=no
DefaultGroupName=只打庄300万口（紧凑04独立版）
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename=ZhiDaZhuang-v051-Compact04-Isolated-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang16.exe
[Files]
Source: "{#BuildRoot}\dist\ZhiDaZhuang16\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄300万口（紧凑04独立版）"; Filename: "{app}\ZhiDaZhuang16.exe"
Name: "{autoprograms}\只打庄300万口（紧凑04独立版）"; Filename: "{app}\ZhiDaZhuang16.exe"
[Run]
Filename: "{app}\ZhiDaZhuang16.exe"; Description: "启动只打庄300万口"; Flags: postinstall nowait skipifsilent
; Distinct AppId, installation folder and shortcut names ensure it cannot replace
; v0.4.1 / v0.5.1 program files, registry keys or shortcuts.
; The new edition uses a separate AppData/ZhiDaZhuang16-Compact04-Isolated record folder.
; Original 0.5.1 program and data remain untouched by this setup.
; The installer never bundles or removes a user's database, backups, or Excel.

