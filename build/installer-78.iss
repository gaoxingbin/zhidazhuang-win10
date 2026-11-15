#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-78 installer
#endif
#define AppVersion "78.0"
[Setup]
AppId={{81858078-7878-4078-8078-202611150078
AppName=只打庄81858-78
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-78
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-78
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer78
OutputBaseFilename=ZhiDaZhuang81858-B-78-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-78.exe
[Files]
Source: "{#BuildRoot}\dist78\ZhiDaZhuang81858-B-78\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-78"; Filename: "{app}\ZhiDaZhuang81858-B-78.exe"
Name: "{autoprograms}\只打庄81858-78"; Filename: "{app}\ZhiDaZhuang81858-B-78.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-78.exe"; Description: "启动只打庄81858-78"; Flags: postinstall nowait skipifsilent
