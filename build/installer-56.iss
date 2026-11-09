#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-56 installer
#endif
#define AppVersion "56.0"
[Setup]
AppId={{81858056-5658-5656-8056-202611090056}
AppName=只打庄81858-56
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-56
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-56
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer56
OutputBaseFilename=ZhiDaZhuang81858-B-56-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-56.exe
[Files]
Source: "{#BuildRoot}\dist56\ZhiDaZhuang81858-B-56\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-56"; Filename: "{app}\ZhiDaZhuang81858-B-56.exe"
Name: "{autoprograms}\只打庄81858-56"; Filename: "{app}\ZhiDaZhuang81858-B-56.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-56.exe"; Description: "启动只打庄81858-56"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.


