#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-103 installer
#endif
#define AppVersion "103.0"
[Setup]
AppId={{81858103-0103-4103-8103-202611170103
AppName=只打庄81858-103
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-103
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-103
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer103
OutputBaseFilename=ZhiDaZhuang81858-B-103-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-103.exe
[Files]
Source: "{#BuildRoot}\dist103\ZhiDaZhuang81858-B-103\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-103"; Filename: "{app}\ZhiDaZhuang81858-B-103.exe"
Name: "{autoprograms}\只打庄81858-103"; Filename: "{app}\ZhiDaZhuang81858-B-103.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-103.exe"; Description: "启动只打庄81858-103"; Flags: postinstall nowait skipifsilent
