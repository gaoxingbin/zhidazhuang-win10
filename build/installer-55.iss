#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-55 installer
#endif
#define AppVersion "55.0"
[Setup]
AppId={{81858055-5558-5555-8055-202611090055}
AppName=只打庄81858-55
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-55
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-55
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer55
OutputBaseFilename=ZhiDaZhuang81858-B-55-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-55.exe
[Files]
Source: "{#BuildRoot}\dist55\ZhiDaZhuang81858-B-55\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-55"; Filename: "{app}\ZhiDaZhuang81858-B-55.exe"
Name: "{autoprograms}\只打庄81858-55"; Filename: "{app}\ZhiDaZhuang81858-B-55.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-55.exe"; Description: "启动只打庄81858-55"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.


