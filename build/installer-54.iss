#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-54 installer
#endif
#define AppVersion "54.0"
[Setup]
AppId={{81858054-5458-5454-8054-202611090054}
AppName=只打庄81858-54
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-54
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-54
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer54
OutputBaseFilename=ZhiDaZhuang81858-B-54-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-54.exe
[Files]
Source: "{#BuildRoot}\dist54\ZhiDaZhuang81858-B-54\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-54"; Filename: "{app}\ZhiDaZhuang81858-B-54.exe"
Name: "{autoprograms}\只打庄81858-54"; Filename: "{app}\ZhiDaZhuang81858-B-54.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-54.exe"; Description: "启动只打庄81858-54"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.


