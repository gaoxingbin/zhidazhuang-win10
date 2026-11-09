#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-59 installer
#endif
#define AppVersion "59.0"
[Setup]
AppId={{81858059-5959-5959-8059-202611090059}
AppName=只打庄81858-59
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-59
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-59
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer59
OutputBaseFilename=ZhiDaZhuang81858-B-59-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-59.exe
[Files]
Source: "{#BuildRoot}\dist59\ZhiDaZhuang81858-B-59\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-59"; Filename: "{app}\ZhiDaZhuang81858-B-59.exe"
Name: "{autoprograms}\只打庄81858-59"; Filename: "{app}\ZhiDaZhuang81858-B-59.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-59.exe"; Description: "启动只打庄81858-59"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.


