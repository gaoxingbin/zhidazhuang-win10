#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-40 installer
#endif
#define AppVersion "40.0"
[Setup]
AppId={{81858040-4858-4040-8040-202611080040}
AppName=只打庄81858-40
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-40
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-40
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer40
OutputBaseFilename=ZhiDaZhuang81858-B-40-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-40.exe
[Files]
Source: "{#BuildRoot}\dist40\ZhiDaZhuang81858-B-40\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-40"; Filename: "{app}\ZhiDaZhuang81858-B-40.exe"
Name: "{autoprograms}\只打庄81858-40"; Filename: "{app}\ZhiDaZhuang81858-B-40.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-40.exe"; Description: "启动只打庄81858-40"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.
