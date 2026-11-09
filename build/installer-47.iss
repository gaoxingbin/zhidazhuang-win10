#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-47 installer
#endif
#define AppVersion "47.0"
[Setup]
AppId={{81858047-4858-4747-8047-202611090047}
AppName=只打庄81858-47
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-47
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-47
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer47
OutputBaseFilename=ZhiDaZhuang81858-B-47-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-47.exe
[Files]
Source: "{#BuildRoot}\dist47\ZhiDaZhuang81858-B-47\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-47"; Filename: "{app}\ZhiDaZhuang81858-B-47.exe"
Name: "{autoprograms}\只打庄81858-47"; Filename: "{app}\ZhiDaZhuang81858-B-47.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-47.exe"; Description: "启动只打庄81858-47"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

