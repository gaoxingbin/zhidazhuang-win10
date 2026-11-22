#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-124 installer
#endif
#define AppVersion "124.0"
[Setup]
AppId={{81858124-0124-4124-8124-202612480124
AppName=只打庄81858-124
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-124
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-124
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer124
OutputBaseFilename=ZhiDaZhuang81858-B-124-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-124.exe
[Files]
Source: "{#BuildRoot}\dist124\ZhiDaZhuang81858-B-124\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-124"; Filename: "{app}\ZhiDaZhuang81858-B-124.exe"
Name: "{autoprograms}\只打庄81858-124"; Filename: "{app}\ZhiDaZhuang81858-B-124.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-124.exe"; Description: "启动只打庄81858-124"; Flags: postinstall nowait skipifsilent
