#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-167 installer
#endif
#define AppVersion "167.0"
[Setup]
AppId={{81858167-0167-4167-8167-202616780167
AppName=只打庄81858-167
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-167
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-167
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer167
OutputBaseFilename=ZhiDaZhuang81858-B-167-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-167.exe
[Files]
Source: "{#BuildRoot}\dist167\ZhiDaZhuang81858-B-167\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-167"; Filename: "{app}\ZhiDaZhuang81858-B-167.exe"
Name: "{autoprograms}\只打庄81858-167"; Filename: "{app}\ZhiDaZhuang81858-B-167.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-167.exe"; Description: "启动只打庄81858-167"; Flags: postinstall nowait skipifsilent
