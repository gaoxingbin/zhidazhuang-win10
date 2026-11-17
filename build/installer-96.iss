#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-96 installer
#endif
#define AppVersion "96.0"
[Setup]
AppId={{81859696-9696-4096-9696-202611170096
AppName=只打庄81858-96
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-96
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-96
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer96
OutputBaseFilename=ZhiDaZhuang81858-B-96-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-96.exe
[Files]
Source: "{#BuildRoot}\dist96\ZhiDaZhuang81858-B-96\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-96"; Filename: "{app}\ZhiDaZhuang81858-B-96.exe"
Name: "{autoprograms}\只打庄81858-96"; Filename: "{app}\ZhiDaZhuang81858-B-96.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-96.exe"; Description: "启动只打庄81858-96"; Flags: postinstall nowait skipifsilent
