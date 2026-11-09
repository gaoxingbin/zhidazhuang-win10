#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-43 installer
#endif
#define AppVersion "43.0"
[Setup]
AppId={{81858043-4858-4343-8043-202611090043}
AppName=只打庄81858-43
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-43
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-43
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer43
OutputBaseFilename=ZhiDaZhuang81858-B-43-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-43.exe
[Files]
Source: "{#BuildRoot}\dist43\ZhiDaZhuang81858-B-43\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-43"; Filename: "{app}\ZhiDaZhuang81858-B-43.exe"
Name: "{autoprograms}\只打庄81858-43"; Filename: "{app}\ZhiDaZhuang81858-B-43.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-43.exe"; Description: "启动只打庄81858-43"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.
