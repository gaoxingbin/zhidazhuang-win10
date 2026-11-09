#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-45 installer
#endif
#define AppVersion "45.0"
[Setup]
AppId={{81858045-4858-4545-8045-202611090045}
AppName=只打庄81858-45
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-45
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-45
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer45
OutputBaseFilename=ZhiDaZhuang81858-B-45-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-45.exe
[Files]
Source: "{#BuildRoot}\dist45\ZhiDaZhuang81858-B-45\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-45"; Filename: "{app}\ZhiDaZhuang81858-B-45.exe"
Name: "{autoprograms}\只打庄81858-45"; Filename: "{app}\ZhiDaZhuang81858-B-45.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-45.exe"; Description: "启动只打庄81858-45"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

