#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-52 installer
#endif
#define AppVersion "52.0"
[Setup]
AppId={{81858052-5258-5252-8052-202611090052}
AppName=只打庄81858-52
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-52
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-52
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer52
OutputBaseFilename=ZhiDaZhuang81858-B-52-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-52.exe
[Files]
Source: "{#BuildRoot}\dist52\ZhiDaZhuang81858-B-52\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-52"; Filename: "{app}\ZhiDaZhuang81858-B-52.exe"
Name: "{autoprograms}\只打庄81858-52"; Filename: "{app}\ZhiDaZhuang81858-B-52.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-52.exe"; Description: "启动只打庄81858-52"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

