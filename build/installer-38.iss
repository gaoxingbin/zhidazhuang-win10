#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-38 installer
#endif
#define AppVersion "38.0"
[Setup]
AppId={{81858038-4858-4038-8038-202611080038}
AppName=只打庄81858-38
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-38
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-38
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer38
OutputBaseFilename=ZhiDaZhuang81858-B-38-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-38.exe
[Files]
Source: "{#BuildRoot}\dist38\ZhiDaZhuang81858-B-38\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-38"; Filename: "{app}\ZhiDaZhuang81858-B-38.exe"
Name: "{autoprograms}\只打庄81858-38"; Filename: "{app}\ZhiDaZhuang81858-B-38.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-38.exe"; Description: "启动只打庄81858-38"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.
