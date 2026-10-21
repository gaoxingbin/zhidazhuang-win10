#ifndef BuildRoot
  #error BuildRoot must identify a completed Windows PyInstaller build
#endif
#define AppVersion "0.522"
[Setup]
AppId={{DB67190E-8224-57A1-A64B-F8305D60D522}
AppName=只打庄300万口（0.522 上下黄金比例独立界面）
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ZhiDaZhuang16-Golden-TwoAxis-v0522\{#AppVersion}
UsePreviousAppDir=no
DefaultGroupName=只打庄300万口（0.522 上下黄金比例独立界面）
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename=ZhiDaZhuang-v0522-TwoAxis-Golden-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang16.exe
[Files]
Source: "{#BuildRoot}\dist\ZhiDaZhuang16\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄300万口（0.522 上下黄金比例）"; Filename: "{app}\ZhiDaZhuang16.exe"
Name: "{autoprograms}\只打庄300万口（0.522 上下黄金比例）"; Filename: "{app}\ZhiDaZhuang16.exe"
[Run]
Filename: "{app}\ZhiDaZhuang16.exe"; Description: "启动只打庄300万口"; Flags: postinstall nowait skipifsilent
; Distinct AppId, installation folder and shortcut names ensure it cannot replace
; original v0.522 or older program files, registry keys or shortcuts.
; v0.522 stores its own history in LocalAppData/ZhiDaZhuang16-Compact-v0522; no automatic reuse of v0.5.1 records.
; The installer never bundles or removes a user's database, backups, or Excel.

