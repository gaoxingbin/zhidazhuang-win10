#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-122 installer
#endif
#define AppVersion "122.0"
[Setup]
AppId={{81858122-0122-4122-8122-202612280122
AppName=只打庄81858-122
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-122
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-122
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer122
OutputBaseFilename=ZhiDaZhuang81858-B-122-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-122.exe
[Files]
Source: "{#BuildRoot}\dist122\ZhiDaZhuang81858-B-122\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-122"; Filename: "{app}\ZhiDaZhuang81858-B-122.exe"
Name: "{autoprograms}\只打庄81858-122"; Filename: "{app}\ZhiDaZhuang81858-B-122.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-122.exe"; Description: "启动只打庄81858-122"; Flags: postinstall nowait skipifsilent
