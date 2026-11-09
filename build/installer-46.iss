#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-46 installer
#endif
#define AppVersion "46.0"
[Setup]
AppId={{81858046-4858-4646-8046-202611090046}
AppName=只打庄81858-46
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-46
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-46
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer46
OutputBaseFilename=ZhiDaZhuang81858-B-46-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-46.exe
[Files]
Source: "{#BuildRoot}\dist46\ZhiDaZhuang81858-B-46\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-46"; Filename: "{app}\ZhiDaZhuang81858-B-46.exe"
Name: "{autoprograms}\只打庄81858-46"; Filename: "{app}\ZhiDaZhuang81858-B-46.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-46.exe"; Description: "启动只打庄81858-46"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

