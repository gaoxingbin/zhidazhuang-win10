#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-42 installer
#endif
#define AppVersion "42.0"
[Setup]
AppId={{81858042-4858-4242-8042-202611090042}
AppName=只打庄81858-42
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-42
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-42
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer42
OutputBaseFilename=ZhiDaZhuang81858-B-42-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-42.exe
[Files]
Source: "{#BuildRoot}\dist42\ZhiDaZhuang81858-B-42\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-42"; Filename: "{app}\ZhiDaZhuang81858-B-42.exe"
Name: "{autoprograms}\只打庄81858-42"; Filename: "{app}\ZhiDaZhuang81858-B-42.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-42.exe"; Description: "启动只打庄81858-42"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.
