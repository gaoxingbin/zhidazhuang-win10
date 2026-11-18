#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-105 installer
#endif
#define AppVersion "105.0"
[Setup]
AppId={{81858105-0105-4105-8105-202611170105
AppName=只打庄81858-105
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-105
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-105
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer105
OutputBaseFilename=ZhiDaZhuang81858-B-105-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-105.exe
[Files]
Source: "{#BuildRoot}\dist105\ZhiDaZhuang81858-B-105\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-105"; Filename: "{app}\ZhiDaZhuang81858-B-105.exe"
Name: "{autoprograms}\只打庄81858-105"; Filename: "{app}\ZhiDaZhuang81858-B-105.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-105.exe"; Description: "启动只打庄81858-105"; Flags: postinstall nowait skipifsilent
