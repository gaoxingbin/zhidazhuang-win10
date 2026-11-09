#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-53 installer
#endif
#define AppVersion "53.0"
[Setup]
AppId={{81858053-5358-5353-8053-202611090053}
AppName=只打庄81858-53
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-53
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-53
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer53
OutputBaseFilename=ZhiDaZhuang81858-B-53-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-53.exe
[Files]
Source: "{#BuildRoot}\dist53\ZhiDaZhuang81858-B-53\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-53"; Filename: "{app}\ZhiDaZhuang81858-B-53.exe"
Name: "{autoprograms}\只打庄81858-53"; Filename: "{app}\ZhiDaZhuang81858-B-53.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-53.exe"; Description: "启动只打庄81858-53"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

