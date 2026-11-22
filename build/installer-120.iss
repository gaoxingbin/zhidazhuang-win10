#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-120 installer
#endif
#define AppVersion "120.0"
[Setup]
AppId={{81858120-0120-4120-8120-202612080120
AppName=只打庄81858-120
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-120
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-120
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer120
OutputBaseFilename=ZhiDaZhuang81858-B-120-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-120.exe
[Files]
Source: "{#BuildRoot}\dist120\ZhiDaZhuang81858-B-120\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-120"; Filename: "{app}\ZhiDaZhuang81858-B-120.exe"
Name: "{autoprograms}\只打庄81858-120"; Filename: "{app}\ZhiDaZhuang81858-B-120.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-120.exe"; Description: "启动只打庄81858-120"; Flags: postinstall nowait skipifsilent
