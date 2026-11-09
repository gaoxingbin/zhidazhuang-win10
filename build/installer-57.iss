#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-57 installer
#endif
#define AppVersion "57.0"
[Setup]
AppId={{81858057-5758-5757-8057-202611090057}
AppName=只打庄81858-57
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-57
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-57
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer57
OutputBaseFilename=ZhiDaZhuang81858-B-57-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-57.exe
[Files]
Source: "{#BuildRoot}\dist57\ZhiDaZhuang81858-B-57\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-57"; Filename: "{app}\ZhiDaZhuang81858-B-57.exe"
Name: "{autoprograms}\只打庄81858-57"; Filename: "{app}\ZhiDaZhuang81858-B-57.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-57.exe"; Description: "启动只打庄81858-57"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.


