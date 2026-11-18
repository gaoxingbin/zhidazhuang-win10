#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-109 installer
#endif
#define AppVersion "109.0"
[Setup]
AppId={{81858109-0109-4109-8109-202611170109
AppName=只打庄81858-109
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-109
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-109
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer109
OutputBaseFilename=ZhiDaZhuang81858-B-109-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-109.exe
[Files]
Source: "{#BuildRoot}\dist109\ZhiDaZhuang81858-B-109\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-109"; Filename: "{app}\ZhiDaZhuang81858-B-109.exe"
Name: "{autoprograms}\只打庄81858-109"; Filename: "{app}\ZhiDaZhuang81858-B-109.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-109.exe"; Description: "启动只打庄81858-109"; Flags: postinstall nowait skipifsilent
