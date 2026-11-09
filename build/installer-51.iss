#ifndef BuildRoot
  #error BuildRoot is required for the independent 81858-B-51 installer
#endif
#define AppVersion "51.0"
[Setup]
AppId={{81858051-5158-5151-8051-202611090051}
AppName=只打庄81858-51
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-51
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-51
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer51
OutputBaseFilename=ZhiDaZhuang81858-B-51-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-51.exe
[Files]
Source: "{#BuildRoot}\dist51\ZhiDaZhuang81858-B-51\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-51"; Filename: "{app}\ZhiDaZhuang81858-B-51.exe"
Name: "{autoprograms}\只打庄81858-51"; Filename: "{app}\ZhiDaZhuang81858-B-51.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-51.exe"; Description: "启动只打庄81858-51"; Flags: postinstall nowait skipifsilent
; Separate AppId, install folder, shortcuts and edition.PROFILE protect -37.
; No user database or backup is included, migrated or overwritten by this installer.

