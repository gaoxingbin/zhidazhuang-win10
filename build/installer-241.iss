#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-241 installer
#endif
#define AppVersion "241.0"
[Setup]
AppId={{81858241-0241-4241-8241-202620080241
AppName=只打庄81858-241
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-241
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-241
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer241
OutputBaseFilename=ZhiDaZhuang81858-B-241-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-241.exe
[Files]
Source: "{#BuildRoot}\dist241\ZhiDaZhuang81858-B-241\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-241"; Filename: "{app}\ZhiDaZhuang81858-B-241.exe"
Name: "{autoprograms}\只打庄81858-241"; Filename: "{app}\ZhiDaZhuang81858-B-241.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-241.exe"; Description: "启动只打庄81858-241"; Flags: postinstall nowait skipifsilent
