#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-58 installer
#endif
#define AppVersion "58.0"
[Setup]
AppId={{81858058-5858-5858-8058-202611090058}
AppName=只打庄81858-58
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-58
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-58
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer58
OutputBaseFilename=ZhiDaZhuang81858-B-58-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-58.exe
[Files]
Source: "{#BuildRoot}\dist58\ZhiDaZhuang81858-B-58\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-58"; Filename: "{app}\ZhiDaZhuang81858-B-58.exe"
Name: "{autoprograms}\只打庄81858-58"; Filename: "{app}\ZhiDaZhuang81858-B-58.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-58.exe"; Description: "启动只打庄81858-58"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.


