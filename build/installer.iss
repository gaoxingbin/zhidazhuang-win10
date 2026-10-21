#ifndef BuildRoot
  #error BuildRoot must identify a completed Windows PyInstaller build
#endif
#define AppVersion "0.522"
[Setup]
AppId={{EBBF9809-C5E0-4C80-9279-6AF597F68DB2}
AppName=只打庄300万口（紧凑独立版 v0.522）
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ZhiDaZhuang16-Compact-Independent-v0522\{#AppVersion}
UsePreviousAppDir=no
DefaultGroupName=只打庄300万口（紧凑独立版 v0.522）
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename=ZhiDaZhuang-v0522-Compact-Independent-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang16.exe
[Files]
Source: "{#BuildRoot}\dist\ZhiDaZhuang16\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄300万口（紧凑独立版 v0.522）"; Filename: "{app}\ZhiDaZhuang16.exe"
Name: "{autoprograms}\只打庄300万口（紧凑独立版 v0.522）"; Filename: "{app}\ZhiDaZhuang16.exe"
[Run]
Filename: "{app}\ZhiDaZhuang16.exe"; Description: "启动只打庄300万口"; Flags: postinstall nowait skipifsilent
; Distinct AppId, installation folder and shortcut names ensure it cannot replace
; v0.4.1 / v0.5.1 program files, registry keys or shortcuts.
; v0.522 stores its own history in LocalAppData/ZhiDaZhuang16-Compact-v0522; no automatic reuse of v0.5.1 records.
; The installer never bundles or removes a user's database, backups, or Excel.

