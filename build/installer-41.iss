#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-41 installer
#endif
#define AppVersion "41.0"
[Setup]
AppId={{81858141-4858-4141-8041-202611090041}
AppName=只打闲81858-41
AppVersion={#AppVersion}
AppPublisher=只打闲81858
DefaultDirName={localappdata}\Programs\ZhiDaXian81858-P-41
UsePreviousAppDir=no
DefaultGroupName=只打闲81858-41
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer41
OutputBaseFilename=ZhiDaXian81858-P-41-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaXian81858-P-41.exe
[Files]
Source: "{#BuildRoot}\dist41\ZhiDaXian81858-P-41\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打闲81858-41"; Filename: "{app}\ZhiDaXian81858-P-41.exe"
Name: "{autoprograms}\只打闲81858-41"; Filename: "{app}\ZhiDaXian81858-P-41.exe"
[Run]
Filename: "{app}\ZhiDaXian81858-P-41.exe"; Description: "启动只打闲81858-41"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.
