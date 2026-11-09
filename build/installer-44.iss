#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-44 installer
#endif
#define AppVersion "44.0"
[Setup]
AppId={{81858044-4858-4444-8044-202611090044}
AppName=只打庄81858-44
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-44
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-44
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer44
OutputBaseFilename=ZhiDaZhuang81858-B-44-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-44.exe
[Files]
Source: "{#BuildRoot}\dist44\ZhiDaZhuang81858-B-44\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-44"; Filename: "{app}\ZhiDaZhuang81858-B-44.exe"
Name: "{autoprograms}\只打庄81858-44"; Filename: "{app}\ZhiDaZhuang81858-B-44.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-44.exe"; Description: "启动只打庄81858-44"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

