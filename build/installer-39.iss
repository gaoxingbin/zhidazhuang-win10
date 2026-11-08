#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-39 installer
#endif
#define AppVersion "39.0"
[Setup]
AppId={{81858039-4858-4039-8039-202611080039}
AppName=只打庄81858-39
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-39
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-39
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer39
OutputBaseFilename=ZhiDaZhuang81858-B-39-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-39.exe
[Files]
Source: "{#BuildRoot}\dist39\ZhiDaZhuang81858-B-39\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-39"; Filename: "{app}\ZhiDaZhuang81858-B-39.exe"
Name: "{autoprograms}\只打庄81858-39"; Filename: "{app}\ZhiDaZhuang81858-B-39.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-39.exe"; Description: "启动只打庄81858-39"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -38 and -37.
; No user database or backup is included, migrated or overwritten by this installer.
