#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-94 installer
#endif
#define AppVersion "94.0"
[Setup]
AppId={{81859494-9494-4094-9494-202611160094
AppName=只打庄81858-94
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-94
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-94
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer94
OutputBaseFilename=ZhiDaZhuang81858-B-94-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-94.exe
[Files]
Source: "{#BuildRoot}\dist94\ZhiDaZhuang81858-B-94\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-94"; Filename: "{app}\ZhiDaZhuang81858-B-94.exe"
Name: "{autoprograms}\只打庄81858-94"; Filename: "{app}\ZhiDaZhuang81858-B-94.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-94.exe"; Description: "启动只打庄81858-94"; Flags: postinstall nowait skipifsilent
