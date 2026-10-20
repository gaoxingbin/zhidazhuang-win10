#ifndef BuildRoot
  #error BuildRoot must identify a completed Windows PyInstaller build
#endif
#define AppVersion "0.5.0-dev"
[Setup]
AppId={{26955EEB-F656-4A46-B161-91FB1B6547D0}
AppName=只打庄300万口
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ZhiDaZhuang16\{#AppVersion}
UsePreviousAppDir=no
DefaultGroupName=只打庄300万口
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename=只打庄300万口-{#AppVersion}-候选版-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang16.exe
[Files]
Source: "{#BuildRoot}\dist\ZhiDaZhuang16\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄300万口"; Filename: "{app}\ZhiDaZhuang16.exe"
Name: "{autoprograms}\只打庄300万口"; Filename: "{app}\ZhiDaZhuang16.exe"
[Run]
Filename: "{app}\ZhiDaZhuang16.exe"; Description: "启动只打庄300万口"; Flags: postinstall nowait skipifsilent
; The installer never bundles or removes a user's database, backups, or Excel.
