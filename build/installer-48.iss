#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-48 installer
#endif
#define AppVersion "48.0"
[Setup]
AppId={{81858048-4858-4848-8048-202611090048}
AppName=只打庄81858-48
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-48
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-48
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer48
OutputBaseFilename=ZhiDaZhuang81858-B-48-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-48.exe
[Files]
Source: "{#BuildRoot}\dist48\ZhiDaZhuang81858-B-48\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-48"; Filename: "{app}\ZhiDaZhuang81858-B-48.exe"
Name: "{autoprograms}\只打庄81858-48"; Filename: "{app}\ZhiDaZhuang81858-B-48.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-48.exe"; Description: "启动只打庄81858-48"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

