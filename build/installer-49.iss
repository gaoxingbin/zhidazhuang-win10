#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-49 installer
#endif
#define AppVersion "49.0"
[Setup]
AppId={{81858049-4958-4949-8049-202611090049}
AppName=只打庄81858-49
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-49
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-49
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer49
OutputBaseFilename=ZhiDaZhuang81858-B-49-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-49.exe
[Files]
Source: "{#BuildRoot}\dist49\ZhiDaZhuang81858-B-49\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-49"; Filename: "{app}\ZhiDaZhuang81858-B-49.exe"
Name: "{autoprograms}\只打庄81858-49"; Filename: "{app}\ZhiDaZhuang81858-B-49.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-49.exe"; Description: "启动只打庄81858-49"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

