#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-98 installer
#endif
#define AppVersion "98.0"
[Setup]
AppId={{81859898-9898-4098-9898-202611170098
AppName=只打庄81858-98
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-98
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-98
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer98
OutputBaseFilename=ZhiDaZhuang81858-B-98-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-98.exe
[Files]
Source: "{#BuildRoot}\dist98\ZhiDaZhuang81858-B-98\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-98"; Filename: "{app}\ZhiDaZhuang81858-B-98.exe"
Name: "{autoprograms}\只打庄81858-98"; Filename: "{app}\ZhiDaZhuang81858-B-98.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-98.exe"; Description: "启动只打庄81858-98"; Flags: postinstall nowait skipifsilent
