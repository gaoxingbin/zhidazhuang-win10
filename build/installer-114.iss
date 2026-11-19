#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-114 installer
#endif
#define AppVersion "114.0"
[Setup]
AppId={{81858114-0114-4114-8114-202611480114
AppName=只打庄81858-114
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-114
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-114
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer114
OutputBaseFilename=ZhiDaZhuang81858-B-114-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-114.exe
[Files]
Source: "{#BuildRoot}\dist114\ZhiDaZhuang81858-B-114\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-114"; Filename: "{app}\ZhiDaZhuang81858-B-114.exe"
Name: "{autoprograms}\只打庄81858-114"; Filename: "{app}\ZhiDaZhuang81858-B-114.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-114.exe"; Description: "启动只打庄81858-114"; Flags: postinstall nowait skipifsilent
