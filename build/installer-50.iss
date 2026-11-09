#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-50 installer
#endif
#define AppVersion "50.0"
[Setup]
AppId={{81858050-5058-5050-8050-202611090050}
AppName=只打庄81858-50
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-50
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-50
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer50
OutputBaseFilename=ZhiDaZhuang81858-B-50-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-50.exe
[Files]
Source: "{#BuildRoot}\dist50\ZhiDaZhuang81858-B-50\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-50"; Filename: "{app}\ZhiDaZhuang81858-B-50.exe"
Name: "{autoprograms}\只打庄81858-50"; Filename: "{app}\ZhiDaZhuang81858-B-50.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-50.exe"; Description: "启动只打庄81858-50"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

