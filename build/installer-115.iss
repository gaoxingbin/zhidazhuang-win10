#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-115 installer
#endif
#define AppVersion "115.0"
[Setup]
AppId={{81858115-0115-4115-8115-202611580115
AppName=只打庄81858-115
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-115
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-115
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer115
OutputBaseFilename=ZhiDaZhuang81858-B-115-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-115.exe
[Files]
Source: "{#BuildRoot}\dist115\ZhiDaZhuang81858-B-115\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-115"; Filename: "{app}\ZhiDaZhuang81858-B-115.exe"
Name: "{autoprograms}\只打庄81858-115"; Filename: "{app}\ZhiDaZhuang81858-B-115.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-115.exe"; Description: "启动只打庄81858-115"; Flags: postinstall nowait skipifsilent
